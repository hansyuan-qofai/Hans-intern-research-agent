#!/usr/bin/env python3
"""
PE firm research agent — parallel orchestrated subagent pipeline.

Stage layout:
  1  firm-profiler  ||  portfolio-discoverer         (parallel)
  2  portco-profiler × N                             (parallel fan-out)
  3  private-data-approximator × N                   (parallel fan-out)
  4  [source-typer → confidence-scorer] × all sections  (parallel fan-out)
  5  dossier-assembler                               (sequential)
  6  audit-pass                                      (sequential)

Run artifacts:  runs/[timestamp]/run.log + manifest.json + checkpoints/
Dossier output: dossiers/v4-orchestrated.md
Audit output:   audits/v4-orchestrated_audit.md

Usage:
    python scripts/run_research.py 'GI Partners'
    python scripts/run_research.py 'GI Partners' --resume runs/20260619_142301
"""

import argparse
import json
import re
import sys
import threading
import time
from concurrent.futures import ThreadPoolExecutor, as_completed, Future
from datetime import datetime, date
from pathlib import Path

import anthropic

try:
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).parent.parent / ".env")
except ImportError:
    pass

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
REPO_ROOT    = Path(__file__).parent.parent
PROMPTS_DIR  = REPO_ROOT / "prompts"
SKILLS_DIR   = REPO_ROOT / "skills"
SOURCES_DIR  = REPO_ROOT / "sources"
PRESS_DIR    = SOURCES_DIR / "official_press_releases "   # trailing space is real
PORTCO_DIR   = SOURCES_DIR / "portfolio_companies"
DOSSIERS_DIR = REPO_ROOT / "dossiers"
AUDITS_DIR   = REPO_ROOT / "audits"
RUNS_DIR     = REPO_ROOT / "runs"

MODEL            = "claude-sonnet-4-6"
MAX_TOKENS       = 8192
MAX_RETRIES      = 4
RETRY_BASE_DELAY = 5    # seconds; doubles each attempt
MAX_WORKERS      = 5    # max concurrent Claude API calls


# ---------------------------------------------------------------------------
# Run logger
# ---------------------------------------------------------------------------

class RunLogger:
    """Thread-safe logger that writes to runs/[timestamp]/run.log."""

    def __init__(self, run_dir: Path) -> None:
        self.run_dir = run_dir
        run_dir.mkdir(parents=True, exist_ok=True)
        self._log_path      = run_dir / "run.log"
        self._manifest_path = run_dir / "manifest.json"
        self._manifest: dict = {"run_dir": str(run_dir), "subagents": []}
        self._lock = threading.Lock()
        self._save_manifest()

    def log(self, message: str) -> None:
        ts   = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        line = f"[{ts}] {message}"
        print(line)
        with self._lock:
            with self._log_path.open("a", encoding="utf-8") as f:
                f.write(line + "\n")

    def record(self, name: str, stage: int, status: str,
               duration_s: float | None = None, note: str = "") -> None:
        entry = {
            "name":       name,
            "stage":      stage,
            "status":     status,
            "duration_s": round(duration_s, 2) if duration_s is not None else None,
            "note":       note,
            "timestamp":  datetime.now().isoformat(),
        }
        with self._lock:
            self._manifest["subagents"].append(entry)
            self._save_manifest()

    def _save_manifest(self) -> None:
        self._manifest_path.write_text(
            json.dumps(self._manifest, indent=2, ensure_ascii=False),
            encoding="utf-8",
        )


# ---------------------------------------------------------------------------
# Checkpoint helpers  (stored inside run_dir/checkpoints/)
# ---------------------------------------------------------------------------

def _ck_path(run_dir: Path, key: str) -> Path:
    d = run_dir / "checkpoints"
    d.mkdir(exist_ok=True)
    # Keep word chars and hyphens only; replace everything else with _
    safe = re.sub(r"[^\w\-]", "_", key)
    return d / f"{safe}.json"

def load_ck(run_dir: Path, key: str) -> dict | None:
    p = _ck_path(run_dir, key)
    if not p.exists():
        return None
    try:
        return json.loads(p.read_text(encoding="utf-8"))
    except (json.JSONDecodeError, OSError):
        return None   # treat corrupted checkpoint as missing

def save_ck(run_dir: Path, key: str, data: dict) -> None:
    # Write atomically: write to a temp file then rename so concurrent
    # reads never see a partial write.
    target = _ck_path(run_dir, key)
    tmp    = target.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")
    tmp.replace(target)


# ---------------------------------------------------------------------------
# File / source loading
# ---------------------------------------------------------------------------

def read(path: Path) -> str:
    return path.read_text(encoding="utf-8")

def load_contracts() -> str:
    parts = []
    for name in ("research-agent.md", "source-rubric.md", "confidence-rubric.md"):
        p = PROMPTS_DIR / name
        if not p.exists():
            raise FileNotFoundError(f"Contract document not found: {p}")
        parts.append(f"# {name}\n\n{read(p)}")
    return "\n\n---\n\n".join(parts)

def load_skill(skill_name: str) -> str:
    p = SKILLS_DIR / skill_name / "SKILL.md"
    if not p.exists():
        raise FileNotFoundError(f"SKILL.md not found for skill: {skill_name}")
    return f"# Skill: {skill_name}\n\n{read(p)}"

def make_system(contracts: str, skill_name: str) -> str:
    skill_doc = load_skill(skill_name)
    return (
        f"{contracts}\n\n---\n\n"
        f"# Active Skill\n\n"
        f"You are operating as the **{skill_name}** skill. "
        f"Follow its input/output contract exactly.\n\n"
        f"{skill_doc}"
    )

def load_firm_sources() -> tuple[str, list[dict]]:
    manifest, blobs = [], []
    for name, cat in (
        ("GI Partners Website.md",        "official"),
        ("GI Partners Wikipedia Entry.md", "third_party"),
    ):
        p = SOURCES_DIR / name
        if p.exists():
            blobs.append(f"## SOURCE FILE: {name}\n\n{read(p)}")
            manifest.append({"identifier": name, "source_category": cat})
    return "\n\n---\n\n".join(blobs), manifest

def find_press_releases(company_name: str) -> list[Path]:
    if not PRESS_DIR.exists():
        return []
    stop   = {"and", "the", "for", "with", "from"}
    tokens = [
        t.lower() for t in re.split(r"[\s_\-]+", company_name)
        if len(t) >= 4 and t.lower() not in stop
    ]
    return [
        f for f in sorted(PRESS_DIR.glob("*.md"))
        if any(tok in f.name.lower() for tok in tokens)
    ]

def load_portco_sources(company_file: Path) -> tuple[str, list[dict]]:
    company_name = company_file.stem.replace("_", " ")
    manifest = [{"identifier": company_file.name, "source_category": "official"}]
    blobs    = [f"## SOURCE FILE: {company_file.name}\n\n{read(company_file)}"]
    for pr in find_press_releases(company_name):
        blobs.append(f"## SOURCE FILE: {pr.name}\n\n{read(pr)}")
        manifest.append({"identifier": pr.name, "source_category": "official"})
    return "\n\n---\n\n".join(blobs), manifest


# ---------------------------------------------------------------------------
# Claude API call with retry
# ---------------------------------------------------------------------------

def call_claude(client: anthropic.Anthropic, system: str, user: str) -> str:
    delay = RETRY_BASE_DELAY
    for attempt in range(1, MAX_RETRIES + 1):
        try:
            msg = client.messages.create(
                model=MODEL,
                max_tokens=MAX_TOKENS,
                system=system,
                messages=[{"role": "user", "content": user}],
            )
            return msg.content[0].text
        except (anthropic.APIConnectionError, anthropic.APIStatusError) as exc:
            if attempt == MAX_RETRIES:
                raise
            print(f"      [retry {attempt}/{MAX_RETRIES}] {type(exc).__name__}. "
                  f"Waiting {delay}s...")
            time.sleep(delay)
            delay *= 2


# ---------------------------------------------------------------------------
# Skill-level prompt strings
# ---------------------------------------------------------------------------

FIRM_PROFILER_PROMPT = """\
## Task
Produce the Firm Profile section for GI Partners using ONLY the source documents below.
Follow the firm-profiler skill contract exactly:
- Cover all required sections (Firm Overview, Investment Strategies, Fund History & AUM, \
Leadership & Key Personnel, Investment Philosophy, Notable Recent Transactions, Sources Used).
- Every load-bearing claim must be followed immediately by an inline source citation:
  [Source: <filename> — "<exact or near-exact quote>"]
  OR for interpretations:
  [Source: <filename> — interpreted from: "<quote>"]
  OR for agent inferences:
  [Source: none — agent inference]
- Do NOT apply [Public Document], [Public Inference], [High], [Medium], or [Low] tags.
- Do not draw on training data to fill gaps.

## Source Documents
{sources}
"""

PORTCO_PROFILER_PROMPT = """\
## Task
Produce a single cohesive paragraph (150–250 words) profiling **{company_name}** \
as a GI Partners portfolio company.
Follow the portco-profiler skill contract exactly:
- Cover: core business, GI investment details (date, role, fund, status), notable recent developments.
- Every load-bearing claim must carry an inline source citation:
  [Source: <filename> — "<exact or near-exact quote>"]
  OR [Source: <filename> — interpreted from: "<quote>"]
  OR [Source: none — agent inference]
- Do NOT apply source type or confidence band tags.
- Omit any fact not present in the sources.

## Source Documents
{sources}
"""

APPROXIMATOR_PROMPT = """\
## Task
Estimate undisclosed financial metrics for **{company_name}** using public comparables.
Follow the private-data-approximator skill contract exactly:
- Extract anchor signals (customer count, founding year, sector, scale indicators) \
from the paragraph below.
- Find public comparables and reason from their disclosed metrics.
- Express every estimate as a range, not a point estimate.
- Annotate every inferred figure:
  [Source: none — agent inference from comp: <comp_name>, <metric>: <comp_value>]
- Do NOT apply source type or confidence band tags.
- If no credible comp exists for a metric, state that explicitly.

## Portfolio Company Paragraph
{paragraph}
"""

SOURCE_TYPER_PROMPT = """\
## Task
Apply source type classifications to the prose below.
Follow the source-typer skill contract exactly:
- For each [Source: ...] citation, inject the appropriate tag immediately after it:
  [Public Document]  — citation has a direct quote (no "interpreted from:" prefix)
  [Public Inference] — citation uses "interpreted from:" prefix
  [Private Inference]— citation is [Source: none — ...]
  [Private Inference]— claim has no citation at all
- Keep citation text intact. Do not strip citations.
- Do not add confidence band tags.

## Prose to Classify
{prose}
"""

CONFIDENCE_SCORER_PROMPT = """\
## Task
Apply confidence band tags to the prose below, then strip all inline citations.
Follow the confidence-scorer skill contract exactly:
- For each claim, read its source type tag and [Source: ...] citation.
- Inject the confidence band immediately after the source type tag.
- DELETE every [Source: ...] citation — output must be client-facing prose.
- Return a JSON object with exactly two keys:
  "annotated_prose": the cleaned prose string
  "low_confidence_claims": array of verbatim sentences that received [Low]

Scoring rules (summary — full rules in confidence-rubric.md):
- [Public Document] from official source, factual & objective, no conflict → [High]
- [Public Document] from official source, self-reported aggregate or forward-looking → [Medium]
- [Public Inference] from official source → [Medium]
- [Public Document] from third-party (e.g. Wikipedia), single source → [Low]
- [Private Inference] → always [Low]
- Any source conflict → cap at [Medium], note in prose

## Sources Manifest (official vs. third-party)
{manifest}

## Prose to Score
{prose}
"""

ASSEMBLER_PROMPT = """\
## Task
Assemble the sections below into a single client-facing dossier for **{firm_name}**.
Follow the dossier-assembler skill contract exactly:
- Structure: preamble → Part I (Firm Profile) → Part II (Portfolio Companies, alphabetical) \
→ Appendix A (Sources) → Appendix B (Flagged Claims).
- Each portco subsection: paragraph first, then "#### Financial Estimates" if estimates exist.
- Appendix A: Official Sources / Third-Party Sources / Comparable Company Sources.
- Appendix B: all [Low] claims grouped by section, with the standard caution note.
- Do not generate new content. Assemble only.

## Generation Metadata
- Date: {today}
- Model: {model}
- Run directory: {run_dir}

## Firm Profile
{firm_profile}

## Portfolio Company Sections
{portco_sections}

## Financial Estimates Sections
{estimates_sections}

## Sources Used (full manifest)
{sources_manifest}

## Low Confidence Claims (all sections)
{low_confidence_claims}
"""

AUDIT_PROMPT = """\
## Task
Audit the dossier below across three facets: Readability, Source Integrity, \
and Business & Research Completeness.
Follow the audit-pass skill contract exactly.
Return only the audit report.

## Sources Manifest
{manifest}

## Dossier
{dossier}
"""


# ---------------------------------------------------------------------------
# Output parser for confidence-scorer
# ---------------------------------------------------------------------------

def parse_scorer_output(raw: str) -> tuple[str, list[str]]:
    """Return (annotated_prose, low_confidence_claims) from scorer output."""
    try:
        cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", raw.strip(), flags=re.MULTILINE)
        result  = json.loads(cleaned)
        return result.get("annotated_prose", raw), result.get("low_confidence_claims", [])
    except (json.JSONDecodeError, AttributeError):
        low = [l.strip() for l in raw.splitlines() if "[Low]" in l and l.strip()]
        return raw, low


# ---------------------------------------------------------------------------
# Subagent functions  (each is an isolated Claude call chain)
# ---------------------------------------------------------------------------

def subagent_firm_profiler(
    client: anthropic.Anthropic,
    contracts: str,
    logger: RunLogger,
    run_dir: Path,
) -> dict:
    """Stage 1A — firm-profiler: emits cited firm-profile prose."""
    key    = "firm_profiler_cited"
    cached = load_ck(run_dir, key)
    if cached:
        logger.log("SKIP  firm-profiler (checkpoint)")
        logger.record("firm-profiler", 1, "skipped")
        return cached

    t0 = time.time()
    logger.log("START firm-profiler")
    logger.record("firm-profiler", 1, "running")

    sources_text, manifest = load_firm_sources()
    cited = call_claude(
        client,
        make_system(contracts, "firm-profiler"),
        FIRM_PROFILER_PROMPT.format(sources=sources_text),
    )

    result = {"cited": cited, "manifest": manifest}
    save_ck(run_dir, key, result)
    logger.log(f"DONE  firm-profiler ({time.time()-t0:.1f}s)")
    logger.record("firm-profiler", 1, "done", time.time() - t0)
    return result


def subagent_portfolio_discoverer(
    logger: RunLogger,
) -> list[Path]:
    """Stage 1B — portfolio-discoverer: reads the portfolio folder (no API call)."""
    t0 = time.time()
    logger.log("START portfolio-discoverer")
    logger.record("portfolio-discoverer", 1, "running")
    company_files = sorted(PORTCO_DIR.glob("*.md"))
    logger.log(
        f"DONE  portfolio-discoverer ({time.time()-t0:.2f}s) — "
        f"{len(company_files)} companies"
    )
    logger.record("portfolio-discoverer", 1, "done", time.time() - t0,
                  note=f"{len(company_files)} companies")
    return company_files


def subagent_portco_profiler(
    client: anthropic.Anthropic,
    contracts: str,
    company_file: Path,
    logger: RunLogger,
    run_dir: Path,
) -> dict:
    """Stage 2 — portco-profiler: emits cited paragraph for one company."""
    company_name = company_file.stem.replace("_", " ")
    key          = f"portco_cited_{company_file.stem}"
    cached       = load_ck(run_dir, key)
    if cached:
        logger.log(f"SKIP  portco-profiler[{company_name}] (checkpoint)")
        logger.record(f"portco-profiler[{company_name}]", 2, "skipped")
        return cached

    t0 = time.time()
    logger.log(f"START portco-profiler[{company_name}]")
    logger.record(f"portco-profiler[{company_name}]", 2, "running")

    sources_text, manifest = load_portco_sources(company_file)
    cited = call_claude(
        client,
        make_system(contracts, "portco-profiler"),
        PORTCO_PROFILER_PROMPT.format(company_name=company_name, sources=sources_text),
    )

    result = {"cited": cited, "manifest": manifest, "company_name": company_name}
    save_ck(run_dir, key, result)
    logger.log(f"DONE  portco-profiler[{company_name}] ({time.time()-t0:.1f}s)")
    logger.record(f"portco-profiler[{company_name}]", 2, "done", time.time() - t0)
    return result


def subagent_approximator(
    client: anthropic.Anthropic,
    contracts: str,
    company_name: str,
    portco_cited: str,
    logger: RunLogger,
    run_dir: Path,
) -> dict:
    """Stage 3 — private-data-approximator: emits cited financial estimates."""
    safe   = re.sub(r"[^\w]", "_", company_name)
    key    = f"approx_cited_{safe}"
    cached = load_ck(run_dir, key)
    if cached:
        logger.log(f"SKIP  approximator[{company_name}] (checkpoint)")
        logger.record(f"approximator[{company_name}]", 3, "skipped")
        return cached

    t0 = time.time()
    logger.log(f"START approximator[{company_name}]")
    logger.record(f"approximator[{company_name}]", 3, "running")

    cited = call_claude(
        client,
        make_system(contracts, "private-data-approximator"),
        APPROXIMATOR_PROMPT.format(company_name=company_name, paragraph=portco_cited),
    )

    result = {"cited": cited, "company_name": company_name}
    save_ck(run_dir, key, result)
    logger.log(f"DONE  approximator[{company_name}] ({time.time()-t0:.1f}s)")
    logger.record(f"approximator[{company_name}]", 3, "done", time.time() - t0)
    return result


def subagent_label_pipeline(
    client: anthropic.Anthropic,
    contracts: str,
    section_name: str,
    cited_prose: str,
    manifest: list[dict],
    stage: int,
    logger: RunLogger,
    run_dir: Path,
) -> dict:
    """
    Stage 4 — source-typer → confidence-scorer for one section.
    Returns {"prose": str, "low_claims": list[str]}.
    """
    safe   = re.sub(r"[^\w]", "_", section_name)
    key    = f"labeled_{safe}"
    cached = load_ck(run_dir, key)
    if cached:
        logger.log(f"SKIP  labeling[{section_name}] (checkpoint)")
        logger.record(f"labeling[{section_name}]", stage, "skipped")
        return cached

    t0 = time.time()
    logger.log(f"START source-typer[{section_name}]")
    typed = call_claude(
        client,
        make_system(contracts, "source-typer"),
        SOURCE_TYPER_PROMPT.format(prose=cited_prose),
    )
    logger.log(f"DONE  source-typer[{section_name}] ({time.time()-t0:.1f}s)")

    t1 = time.time()
    logger.log(f"START confidence-scorer[{section_name}]")
    raw = call_claude(
        client,
        make_system(contracts, "confidence-scorer"),
        CONFIDENCE_SCORER_PROMPT.format(
            prose=typed,
            manifest=json.dumps(manifest, indent=2),
        ),
    )
    final_prose, low_claims = parse_scorer_output(raw)
    logger.log(f"DONE  confidence-scorer[{section_name}] ({time.time()-t1:.1f}s)")

    result = {"prose": final_prose, "low_claims": low_claims}
    save_ck(run_dir, key, result)
    logger.record(f"labeling[{section_name}]", stage, "done", time.time() - t0)
    return result


# ---------------------------------------------------------------------------
# Orchestrator
# ---------------------------------------------------------------------------

def orchestrate(
    client: anthropic.Anthropic,
    contracts: str,
    firm_name: str,
    run_dir: Path,
    logger: RunLogger,
) -> None:
    DOSSIERS_DIR.mkdir(exist_ok=True)
    AUDITS_DIR.mkdir(exist_ok=True)

    all_manifest:   list[dict] = []
    all_low_claims: list[dict] = []

    # ── Stage 1: firm-profiler || portfolio-discoverer ────────────────────
    logger.log("═══ Stage 1: firm-profiler || portfolio-discoverer ═══")
    with ThreadPoolExecutor(max_workers=2) as pool:
        f_firm = pool.submit(
            subagent_firm_profiler, client, contracts, logger, run_dir
        )
        f_disc = pool.submit(
            subagent_portfolio_discoverer, logger
        )
        firm_profiler_result = f_firm.result()
        company_files        = f_disc.result()

    all_manifest.extend(
        {**m, "sections_supported": ["Firm Profile"]}
        for m in firm_profiler_result["manifest"]
    )
    logger.log(f"Stage 1 complete — {len(company_files)} portfolio companies discovered.")

    # ── Stage 2: portco-profiler × N ─────────────────────────────────────
    logger.log(f"═══ Stage 2: portco-profiler × {len(company_files)} ═══")
    portco_cited_results: dict[str, dict] = {}

    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as pool:
        futures: dict[Future, Path] = {
            pool.submit(
                subagent_portco_profiler, client, contracts, cf, logger, run_dir
            ): cf
            for cf in company_files
        }
        for fut in as_completed(futures):
            cf = futures[fut]
            try:
                result = fut.result()
            except Exception as exc:
                logger.log(f"ERROR portco-profiler[{cf.stem}]: {type(exc).__name__}: {exc}")
                raise
            portco_cited_results[result["company_name"]] = result
            for m in result["manifest"]:
                entry = {**m, "sections_supported": [result["company_name"]]}
                if entry not in all_manifest:
                    all_manifest.append(entry)

    logger.log("Stage 2 complete.")

    # ── Stage 3: private-data-approximator × N ───────────────────────────
    logger.log(f"═══ Stage 3: private-data-approximator × {len(company_files)} ═══")
    approx_cited_results: dict[str, dict] = {}

    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as pool:
        futures = {
            pool.submit(
                subagent_approximator,
                client, contracts,
                name,
                portco_cited_results[name]["cited"],
                logger, run_dir,
            ): name
            for name in portco_cited_results
        }
        for fut in as_completed(futures):
            name = futures[fut]
            try:
                result = fut.result()
            except Exception as exc:
                logger.log(f"ERROR approximator[{name}]: {type(exc).__name__}: {exc}")
                raise
            approx_cited_results[result["company_name"]] = result

    logger.log("Stage 3 complete.")

    # ── Stage 4: source-typer → confidence-scorer × all sections ─────────
    # Sections: firm profile + N portco paragraphs + N financial estimates
    total_sections = 1 + len(portco_cited_results) + len(approx_cited_results)
    logger.log(f"═══ Stage 4: labeling pipeline × {total_sections} sections ═══")

    label_jobs: list[tuple[str, str, list[dict], int]] = []

    # Firm profile
    label_jobs.append((
        "Firm Profile",
        firm_profiler_result["cited"],
        firm_profiler_result["manifest"],
        4,
    ))
    # Portco paragraphs
    for name, r in portco_cited_results.items():
        label_jobs.append((name, r["cited"], r["manifest"], 4))
    # Financial estimates
    for name, r in approx_cited_results.items():
        label_jobs.append((
            f"{name} (estimates)",
            r["cited"],
            portco_cited_results[name]["manifest"],
            4,
        ))

    labeled_results: dict[str, dict] = {}

    with ThreadPoolExecutor(max_workers=MAX_WORKERS) as pool:
        futures = {
            pool.submit(
                subagent_label_pipeline,
                client, contracts,
                section_name, cited, manifest, stage,
                logger, run_dir,
            ): section_name
            for section_name, cited, manifest, stage in label_jobs
        }
        for fut in as_completed(futures):
            name = futures[fut]
            try:
                result = fut.result()
            except Exception as exc:
                logger.log(f"ERROR labeling[{name}]: {type(exc).__name__}: {exc}")
                raise
            labeled_results[name] = result

    # Collect low-confidence claims from all labeled sections
    for section_name, result in labeled_results.items():
        for claim in result["low_claims"]:
            all_low_claims.append({"section": section_name, "claim": claim})

    logger.log("Stage 4 complete.")

    # ── Stage 5: dossier-assembler ────────────────────────────────────────
    logger.log("═══ Stage 5: dossier-assembler ═══")

    firm_profile = labeled_results.get("Firm Profile", {}).get("prose", "")

    portco_sections_block = "\n\n".join(
        f"### {name}\n\n{labeled_results[name]['prose']}"
        for name in sorted(portco_cited_results.keys())
        if name in labeled_results
    )

    estimates_block = "\n\n".join(
        f"### {name} (Financial Estimates)\n\n{labeled_results[f'{name} (estimates)']['prose']}"
        for name in sorted(approx_cited_results.keys())
        if f"{name} (estimates)" in labeled_results
    ) or "_No financial estimates generated._"

    lc_block = (
        "\n".join(f"- [{e['section']}] {e['claim']}" for e in all_low_claims)
        if all_low_claims else "_None._"
    )

    t5 = time.time()
    logger.record("dossier-assembler", 5, "running")
    dossier = call_claude(
        client,
        make_system(contracts, "dossier-assembler"),
        ASSEMBLER_PROMPT.format(
            firm_name=firm_name,
            today=date.today().isoformat(),
            model=MODEL,
            run_dir=str(run_dir),
            firm_profile=firm_profile,
            portco_sections=portco_sections_block,
            estimates_sections=estimates_block,
            sources_manifest=json.dumps(all_manifest, indent=2),
            low_confidence_claims=lc_block,
        ),
    )

    dossier_path = DOSSIERS_DIR / "v4-orchestrated.md"
    dossier_path.write_text(dossier, encoding="utf-8")
    logger.log(f"DONE  dossier-assembler ({time.time()-t5:.1f}s) → {dossier_path}")
    logger.record("dossier-assembler", 5, "done", time.time() - t5,
                  note=str(dossier_path))

    # ── Stage 6: audit-pass ───────────────────────────────────────────────
    logger.log("═══ Stage 6: audit-pass ═══")
    t6 = time.time()
    logger.record("audit-pass", 6, "running")

    audit = call_claude(
        client,
        make_system(contracts, "audit-pass"),
        AUDIT_PROMPT.format(
            dossier=dossier,
            manifest=json.dumps(all_manifest, indent=2),
        ),
    )

    audit_path = AUDITS_DIR / "v4-orchestrated_audit.md"
    audit_path.write_text(audit, encoding="utf-8")
    logger.log(f"DONE  audit-pass ({time.time()-t6:.1f}s) → {audit_path}")
    logger.record("audit-pass", 6, "done", time.time() - t6, note=str(audit_path))

    logger.log("═══ Run complete ═══")
    logger.log(f"  Dossier → {dossier_path}")
    logger.log(f"  Audit   → {audit_path}")
    logger.log(f"  Run log → {run_dir / 'run.log'}")


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

def main() -> None:
    parser = argparse.ArgumentParser(description="GI Partners orchestrated dossier pipeline")
    parser.add_argument("firm_name", help="Name of the PE firm (e.g. 'GI Partners')")
    parser.add_argument(
        "--resume",
        metavar="RUN_DIR",
        help="Resume from an existing run directory (e.g. runs/20260619_142301)",
    )
    args = parser.parse_args()

    firm_name = args.firm_name
    if firm_name.strip().lower() != "gi partners":
        print(f"Warning: configured for 'GI Partners', got '{firm_name}'. Proceeding.")

    for d in (SOURCES_DIR, PORTCO_DIR):
        if not d.exists():
            print(f"Error: required directory not found: {d}")
            sys.exit(1)

    # Resolve run directory
    if args.resume:
        run_dir = Path(args.resume)
        if not run_dir.exists():
            print(f"Error: resume directory not found: {run_dir}")
            sys.exit(1)
        print(f"Resuming from: {run_dir}")
    else:
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        run_dir   = RUNS_DIR / timestamp
        print(f"New run: {run_dir}")

    logger   = RunLogger(run_dir)
    client   = anthropic.Anthropic()
    contracts = load_contracts()

    logger.log(f"Run started — firm: {firm_name} | model: {MODEL}")
    logger.log(f"Run directory: {run_dir}")

    try:
        orchestrate(client, contracts, firm_name, run_dir, logger)
    except Exception as exc:
        logger.log(f"ERROR: {type(exc).__name__}: {exc}")
        raise


if __name__ == "__main__":
    main()
