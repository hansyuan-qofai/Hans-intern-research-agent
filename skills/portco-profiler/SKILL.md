# Skill: portco-profiler

## Purpose

Profiles a single portfolio company for inclusion in a PE firm dossier. Given only a company name, the skill locates its own sources, reads them, and produces one flowing paragraph covering the company's business, investment details, and notable recent developments.

This skill is designed to be called in parallel by the orchestrator — one invocation per portfolio company.

Confidence labeling and source type classification are **not** performed here. Raw prose is returned without inline labels. Downstream skills (`confidence-scorer`, `source-typer`) apply those labels before the paragraph is assembled into the dossier.

---

## Trigger Condition

Fired by the orchestrator once per portfolio company, after `portfolio-discoverer` returns the full inventory. Multiple invocations run in parallel. Each invocation handles exactly one company.

---

## Input Contract

```json
{
  "company_name": "string — required. The name of the portfolio company to profile."
}
```

That is the entire input. The skill is responsible for finding its own sources.

---

## Source Discovery Logic

The skill searches for sources in the following order. It stops as soon as it finds usable material at a given tier and does not proceed to lower tiers.

**Tier 1 — Pre-downloaded portfolio company file**
Look for a markdown file in `sources/portfolio_companies/` whose filename (normalized: lowercase, underscores → spaces) matches the company name. If found, read it. This is the primary source.

**Tier 2 — Matched press releases**
Scan `sources/official_press_releases /` for `.md` files whose filenames contain one or more meaningful tokens from the company name (tokens defined as: lowercase, 4+ characters, excluding common stop words). All matches are included as supplementary sources alongside the Tier 1 file.

**Tier 3 — Web search (fallback only)**
If no Tier 1 file is found, attempt a web search for `"[company_name] [firm_name] portfolio"` and fetch the top result. Used only when pre-downloaded sources are absent. The source URL is recorded for downstream labeling.

**Stop rule:** If a Tier 1 file is found, Tier 3 is never attempted — even if the Tier 1 file is sparse. Tier 2 press releases are always checked regardless of Tier 1 result.

---

## Output Contract

The skill returns a plain prose paragraph (150–250 words). The paragraph covers, in a single flowing narrative:
- What the company does (core business, customers, market)
- GI's investment details (date, role, fund where available, status)
- Notable recent developments found in sources (acquisitions, partnerships, growth milestones, leadership changes)

```json
{
  "company_name": "string",
  "paragraph": "string — 150–250 word prose paragraph, no inline labels",
  "sources_used": [
    {
      "type": "string — 'portfolio_file', 'press_release', or 'web'",
      "identifier": "string — filename or URL"
    }
  ],
  "tier_reached": "integer — 1, 2, or 3"
}
```

**Citation rules (non-negotiable):**
- Every load-bearing claim carries an inline source citation immediately after it:
  `[Source: <identifier> — "<exact or near-exact quote from that source>"]`
- `<identifier>` is the filename (portfolio file or press release) or URL (web fallback).
- If the claim is an interpretation rather than a direct restatement, use:
  `[Source: <identifier> — interpreted from: "<quote>"]`
- If a claim has no retrievable source, annotate it: `[Source: none — agent inference]`
- Do NOT apply `[Public Document]`, `[Public Inference]`, `[Private Inference]`, `[High]`, `[Medium]`, or `[Low]` tags. Those are applied by downstream skills.
- Do not invent facts not present in sources. If a field is not in any source, omit it.
- If no sources are found at any tier, return an error rather than a paragraph drawn from training data.

---

## Worked Example

> To be populated after first run against GI Partners portfolio companies.

See `example-input.md` and `example-output.md` in this folder.

---

## Error Behavior

| Condition | Behavior |
|---|---|
| No sources found at any tier | Return error: `"portco-profiler: no sources found for company_name — <name>"` |
| Tier 1 file found but empty | Log warning, fall through to Tier 2 only; do not attempt Tier 3 |
| Web fetch fails (Tier 3) | Return error: `"portco-profiler: web fallback failed for — <name>"` |
| Paragraph cannot be produced from sources | Return error with `"portco-profiler: insufficient source material for — <name>"` |
