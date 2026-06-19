# Skill: firm-profiler

## Purpose

Generates the firm-level profile section of a PE firm dossier. Covers founding history, offices, investment strategies, fund history, AUM, leadership, investment philosophy, and notable recent transactions. Operates strictly in source-first mode: it does not draw on training data to fill gaps.

---

## Trigger Condition

This skill fires **once, at the start of a new dossier run**, when the orchestrator explicitly invokes it. It does not re-run mid-dossier and does not self-trigger. The orchestrator is responsible for calling it before any portfolio-level skills run.

---

## Input Contract

The orchestrator passes a single input object with the following fields:

```json
{
  "firm_name": "string — required. The full legal or common name of the PE firm.",
  "source_paths": ["string — required (at least one). Absolute or repo-relative paths to pre-downloaded markdown source files for the firm."],
  "url_hints": ["string — optional. Public URLs the skill should fetch and treat as additional sources. If omitted or empty, the skill uses only source_paths."]
}
```

**Rules:**
- `source_paths` must contain at least one valid path. If all paths are missing or unreadable, the skill returns an error rather than an empty profile.
- `url_hints` are additive. Content fetched from them is appended to the source pool and labeled with the URL as the source identifier.
- The skill does not infer or discover additional sources on its own. It uses exactly the sources it is given.

---

## Output Contract

The skill returns a single markdown string: the **Firm Profile** section, ready for direct insertion into the dossier.

**Required sections in the output:**

1. **Firm Overview** — founding year, headquarters, office locations, founders
2. **Investment Strategies** — asset classes and focus areas
3. **Fund History & AUM** — known fund vintages, sizes, and aggregate capital raised
4. **Leadership & Key Personnel** — named partners and senior staff found in sources
5. **Investment Philosophy** — sourcing approach, sector theses, operational value-add
6. **Notable Recent Transactions** — deals appearing in sources (with dates where available)
7. **Sources Used** — every document or URL consumed, with the specific claims each supported

**Citation rules (non-negotiable):**
- Every load-bearing claim carries an inline source citation immediately after it, in this format:
  `[Source: <identifier> — "<exact or near-exact quote from that source>"]`
- `<identifier>` is the filename (for pre-downloaded files) or the full URL (for fetched pages).
- The quote must be the specific passage in the source that supports the claim. If the claim is an interpretation or characterization rather than a direct restatement, the quote is the passage being interpreted, and the citation begins with `[Source: <identifier> — interpreted from: "<quote>"]`.
- If a claim has no retrievable source, it is annotated `[Source: none — agent inference]`.
- Do NOT apply `[Public Document]`, `[Public Inference]`, `[Private Inference]`, `[High]`, `[Medium]`, or `[Low]` tags. Those are applied by downstream skills (`source-typer` and `confidence-scorer`).
- Conflicting sources must be surfaced explicitly — state both citations side by side and note the discrepancy in prose.

**If a required section has no sourced content:**
The section header is included with the note: `_No sourced information available for this section._`

---

## Worked Example

> A full worked example will be added after the skill is run against GI Partners source files. The example will include a sample input object, the subset of source text passed to the model, and the resulting firm profile output with inline labels.

See `example-input.md` and `example-output.md` in this folder (to be populated on first run).

---

## Error Behavior

| Condition | Behavior |
|---|---|
| All `source_paths` missing or unreadable | Return error: `"firm-profiler: no readable source files found"` |
| URL fetch fails | Log the failed URL, continue with remaining sources; note the gap in the output |
| No content found for a required section | Include section header with `_No sourced information available._` |
| Claim cannot be assigned a source type | Omit the claim entirely; do not include it in output |
