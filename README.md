# GI Partners Research Agent

An AI-powered research agent that produces structured, sourced dossiers on private equity firms using the Anthropic Claude API. Built for GI Partners as an initial proof of concept, the agent reads pre-downloaded source documents, runs a multi-stage labeling pipeline, and outputs a client-facing markdown dossier with inline confidence and source-type annotations.

---

## What It Does

Given a PE firm name, the agent:

1. **Profiles the firm** — strategy, investment thesis, team, AUM
2. **Discovers the portfolio** — names, investment dates, current/exited status
3. **Profiles each portfolio company** — one paragraph per company with sourced claims
4. **Estimates undisclosed financials** — uses public comps to approximate revenue and headcount where not disclosed
5. **Labels every claim** with two inline tags:
   - **Source type**: `[Public Document]` / `[Public Inference]` / `[Private Inference]`
   - **Confidence band**: `[High]` / `[Medium]` / `[Low]`
6. **Assembles a final dossier** with all sections and a low-confidence claims appendix
7. **Runs an audit pass** — checks readability, source integrity, and business completeness

Output: `dossiers/v4-orchestrated.md` and `audits/v4-orchestrated_audit.md`

---

## Project Structure

```
.
├── scripts/
│   ├── run_research.py          # Main orchestrator — run this to produce a dossier
│   ├── extract_pre_scorer.py    # Variant that stops after source-typing (for evals)
│   └── score_claims.py          # Standalone confidence scorer for eval/testing
│
├── skills/                      # Reusable skill definitions (system prompts + examples)
│   ├── firm-profiler/
│   ├── portfolio-discoverer/
│   ├── portco-profiler/
│   ├── private-data-approximator/
│   ├── source-typer/
│   ├── confidence-scorer/
│   ├── dossier-assembler/
│   └── audit-pass/
│
├── prompts/                     # Contract documents loaded into every agent
│   ├── research-agent.md        # Persona, output schema, refusal behavior
│   ├── source-rubric.md         # Public Document / Public Inference / Private Inference
│   └── confidence-rubric.md     # High / Medium / Low band definitions
│
├── sources/                     # Pre-downloaded source material
│   ├── GI Partners Website.md
│   ├── GI Partners Wikipedia Entry.md
│   ├── portfolio_companies/     # One .md file per portfolio company
│   └── official_press_releases/ # Press releases (dirname has trailing space — intentional)
│
├── dossiers/                    # Final output dossiers
├── audits/                      # Audit pass reports
├── runs/                        # Run logs and checkpoints (one subfolder per run)
├── evals/                       # Confidence-scorer evaluation data
└── .env                         # API key (gitignored — never commit)
```

---

## Setup

**Requirements**: Python 3.10+

```bash
pip install anthropic python-dotenv
```

Create a `.env` file at the project root:

```
ANTHROPIC_API_KEY=sk-ant-...
```

---

## How to Run

### Produce a full dossier

```bash
python scripts/run_research.py 'GI Partners'
```

This runs the full pipeline and writes:
- `dossiers/v4-orchestrated.md` — the final client-facing dossier
- `audits/v4-orchestrated_audit.md` — the self-reflection audit report
- `runs/<timestamp>/run.log` — per-subagent timing and status log
- `runs/<timestamp>/manifest.json` — run metadata

### Resume a crashed run

Checkpoints are written atomically after each stage. If the run crashes mid-way:

```bash
python scripts/run_research.py 'GI Partners' --resume runs/20250101_120000
```

### Other flags

```bash
--with-estimates    # Include private-data-approximator stage (on by default)
--clear-cache       # Ignore existing checkpoints and start fresh
```

---

## How It Works

### Pipeline

The orchestrator runs stages in dependency order, with parallelism where possible:

```
Stage 1 (parallel):   firm-profiler  ||  portfolio-discoverer
Stage 2 (parallel):   portco-profiler × N companies
Stage 3 (parallel):   private-data-approximator × N companies
Stage 4 (parallel):   source-typer → confidence-scorer × all sections
Stage 5 (sequential): dossier-assembler
Stage 6 (sequential): audit-pass
```

Parallelism is implemented with `concurrent.futures.ThreadPoolExecutor` (up to 5 workers).

### Three-Stage Labeling Pipeline

Every prose section passes through three agents before reaching the dossier:

1. **Prose generators** (firm-profiler, portco-profiler, private-data-approximator) emit citations alongside every claim:
   ```
   [Source: Flexential.md — "leading hybrid IT infrastructure provider..."]
   ```

2. **source-typer** reads each citation, determines whether the source is an official document, a public inference, or a private inference, and injects a source type tag — keeping the citation intact:
   ```
   [Source: Flexential.md — "..."] [Public Document]
   ```

3. **confidence-scorer** reads the source type tag and source category, assigns a confidence band, then strips the citation entirely — producing clean client-facing output:
   ```
   [Public Document] [High]
   ```

This design ensures the confidence-scorer has the provenance it needs to apply the rubric correctly, while the final dossier contains no raw citations.

### Skills

Each skill lives under `skills/<name>/SKILL.md` and defines:
- **Trigger condition** — when the orchestrator invokes it
- **Input contract** — what data it receives
- **Output contract** — what it must return
- **Worked examples** — few-shot demonstrations

The orchestrator builds each subagent's system prompt by combining the three contract documents (`prompts/`) with the relevant `SKILL.md`.

### Checkpointing

After each stage, results are written to `runs/<timestamp>/checkpoints/<key>.json` via atomic `.tmp` → rename to prevent corruption under parallel writes. On resume, completed checkpoints are loaded from disk and skipped.

---

## Confidence and Source Labels

| Tag | Meaning |
|-----|---------|
| `[Public Document]` | Directly quoted from an official or third-party published source |
| `[Public Inference]` | Interpreted or inferred from a public source |
| `[Private Inference]` | Agent estimate with no public source backing |
| `[High]` | Official source, factual, objective, no conflicts |
| `[Medium]` | Official but speculative, or third-party corroborated, or attributed quote |
| `[Low]` | Private inference, agent estimate, single third-party, or unverifiable |

---

## Evaluation

`scripts/score_claims.py` is a standalone confidence scorer for testing the rubric:

```bash
python scripts/score_claims.py evals/50-chosen-evals.md
```

It takes a markdown file of numbered claims (each with an inline citation and source type tag) and returns the same list with citations replaced by confidence bands. Used to compare human predictions against the API's scoring — results in `evals/`.
