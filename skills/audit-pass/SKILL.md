# Skill: audit-pass

## Purpose

Performs a structured self-critique of the completed dossier across three facets — readability, source integrity, and business/research completeness — ordered from most mechanical to most substantive. The dossier is treated as finalized; `audit-pass` does not rewrite it. The only direct edits permitted are corrections of obvious grammar errors or data entry mistakes (e.g. a transposed number, a mistyped company name). Everything else is reported as a finding for a human reviewer.

The output is an audit report saved to `audits/`, not appended to the dossier itself.

---

## Trigger Condition

Fired by the orchestrator after `dossier-assembler` produces the final dossier file. Runs once per dossier. Takes the completed dossier as its primary input.

---

## Input Contract

```json
{
  "dossier_path": "string — required. Path to the assembled dossier markdown file.",
  "sources_manifest": [
    {
      "identifier": "string — filename or URL",
      "source_category": "string — 'official' or 'third_party'",
      "sections_supported": ["string"]
    }
  ]
}
```

**Notes:**
- `sources_manifest` is passed so the audit can cross-check whether confidence labels are consistent with source categories without re-fetching the original documents.
- The skill reads the dossier file from disk. It does not receive the dossier prose as a string.

---

## Audit Facets

The audit proceeds through three facets in sequence, from most mechanical to most substantive. Each facet produces its own findings section in the report.

---

### Facet 1 — Readability

**What it checks:**
- Grammar errors and awkward phrasing in the prose
- Sentences where inline tags (`[Public Document] [High]`, etc.) interrupt the flow so severely that the investment memo message is obscured
- Sections where tag density is so high that the document reads as a label list rather than a memo
- Missing or misformatted markdown structure (broken headers, malformed tables, orphaned appendix entries)
- Consistency of tone — sections that shift into promotional language, hedging, or first-person voice

**What it may fix directly:**
- Obvious grammar errors (subject-verb disagreement, typos, duplicated words)
- Obvious data entry mistakes (transposed digits in a figure that is clearly stated correctly elsewhere in the same document)

**What it reports but does not fix:**
- Phrasing that should be rewritten for clarity
- Structural suggestions (e.g. "the Daxko financial estimates paragraph would read better if split from the portco paragraph")
- Tag density issues — noting which sections are affected and why

---

### Facet 2 — Source Integrity

**What it checks:**
- Claims labeled `[High]` that originate from a source marked `third_party` in the manifest — `[High]` requires an official source
- Claims labeled `[Public Document]` that read like characterizations or interpretations — these should be `[Public Inference]`
- Claims labeled `[Medium]` backed by only one source where the rubric requires three independent sources for that confidence level
- Any claim with no inline label at all (label slippage from the pipeline)
- `[Private Inference]` claims that appear to have a retrievable source that was not cited — the audit flags these as potential missed attributions
- Self-reported aggregate figures (e.g. AUM, fund size) labeled `[High]` — these should be `[Medium]` per the rubric
- Forward-looking or speculative claims from official sources labeled `[High]` rather than `[Medium]`

**What it reports:**
- Each finding states: the claim verbatim, the current label, the suspected correct label, and the rubric rule being violated.
- The audit does not re-label claims. It reports discrepancies for human review.

---

### Facet 3 — Business & Research Completeness

**What it checks:**

*Coverage gaps:*
- Required firm profile sections missing or marked `_No sourced information available_` — are these genuinely ungettable, or did the pipeline likely miss a source?
- Portfolio companies present in the sources but absent from Part II
- Portfolio companies with no financial estimates section — noted as a gap, not an error

*Analytical quality:*
- Claims that are present but underspecified — e.g. "GI Partners focuses on technology and services" with no further detail when sources likely contain more
- Financial estimates that lack a named comp or cite a comp with no stated rationale for comparability
- Investment details (fund, role, date) missing for any portfolio company when those fields exist in the source file

*Remaining open questions:*
- Key questions a PE operating partner would ask that the dossier does not answer and for which no source was available — e.g. fund return history, carry structure, LP concentration, management fee terms
- Portfolio companies flagged as current but with investment dates suggesting a typical hold period may have passed — noted as a question, not a finding

**What it reports:**
- Coverage gaps with a severity rating: Critical (required section missing), Notable (useful but not required), Minor (nice-to-have)
- Analytical quality issues with specific location in the dossier (section and paragraph)
- Open questions as a bulleted list, each framed as a research prompt a human analyst could pursue

---

## Output Contract

The skill writes a markdown audit report to `audits/<dossier_filename>_audit.md` and returns the path.

**Report structure:**

```
# Audit Report — <Firm Name> Dossier
_Audited: <dossier filename> | Date: <run date> | Auditor: audit-pass skill_

---

## Summary

<2–3 sentence overall assessment: what is the dossier's overall quality, what are the most important findings>

---

## Facet 1: Readability

### Direct Fixes Applied
<list of grammar/data corrections made, each with: original text → corrected text, location>

### Findings for Human Review
<list of readability issues, each with location and recommendation>

---

## Facet 2: Source Integrity

### Findings
<list of labeling discrepancies, each with: claim verbatim | current label | suspected correct label | rubric rule violated>

---

## Facet 3: Business & Research Completeness

### Coverage Gaps
<list with severity: Critical / Notable / Minor>

### Analytical Quality Issues
<list with dossier location>

### Open Questions for Further Research
<bulleted list of research prompts>

---

## Audit Verdict

Pass / Pass with Findings / Fail

<one sentence rationale>
```

**Verdict definitions:**
- **Pass** — No Facet 2 violations; no Critical gaps in Facet 3; readability issues are minor
- **Pass with Findings** — Minor Facet 2 discrepancies or Notable/Minor gaps in Facet 3; no structural failures
- **Fail** — One or more Critical Facet 2 violations (e.g. `[High]` on a third-party source) or Critical Facet 3 gaps (required section entirely missing)

---

## Worked Example

> To be populated after first run.

See `example-input.md` and `example-output.md` in this folder.

---

## Error Behavior

| Condition | Behavior |
|---|---|
| `dossier_path` not found | Return error: `"audit-pass: dossier file not found — <path>"` |
| `sources_manifest` is empty | Facet 2 proceeds with reduced scope; note in report: "source manifest not provided — official/third-party distinction could not be verified" |
| Dossier has no labeled claims at all | Verdict: Fail — `"audit-pass: no inline labels found in dossier"` |
