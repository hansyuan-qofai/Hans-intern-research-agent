# audit-pass: Example Output

> To be populated after first run.

## Expected Report Shape

```markdown
# Audit Report — GI Partners Dossier
_Audited: dossiers/v2-claude-code.md | Date: 2026-06-19 | Auditor: audit-pass skill_

---

## Summary

The dossier is structurally complete and covers all 23 portfolio companies. Readability is generally strong, though tag density in the Firm Profile section occasionally interrupts the memo register. Two source integrity issues were identified: one `[High]` label on a Wikipedia-sourced claim and one self-reported AUM figure that should be `[Medium]`. The most significant research gap is the absence of any fund-level financial performance data, which is expected given available sources but should be flagged for further research.

---

## Facet 1: Readability

### Direct Fixes Applied

- **Firm Profile, paragraph 2:** "...in 2001 by by Rick Magnuson..." → "...in 2001 by Rick Magnuson..." (duplicated word)

### Findings for Human Review

- **Firm Profile, paragraph 3:** Four consecutive claims each carry inline tags, producing a sentence that reads as a label inventory. Consider asking firm-profiler to consolidate adjacent same-source claims under a single end-of-sentence tag in future runs.
- **Daxko, Financial Estimates:** The comp citation parenthetical "(comp: Mindbody, ~$150M ARR at acquisition)" reads naturally in isolation but feels abrupt mid-paragraph. A rewrite grouping all comp rationale at the end of the section would improve flow.

---

## Facet 2: Source Integrity

### Findings

| Claim | Current Label | Suspected Correct Label | Rubric Rule Violated |
|---|---|---|---|
| "GI Partners was founded in 2001 by Rick Magnuson" (sourced to Wikipedia Entry) | `[Public Document] [High]` | `[Public Document] [Medium]` | High requires official source; Wikipedia is third-party. Single third-party source does not meet Medium criterion 1 (requires 3 independent sources) — should be `[Low]` unless corroborated. |
| "The firm has raised more than $49 billion in aggregate capital" | `[Public Document] [High]` | `[Public Document] [Medium]` | High criterion 3 excludes self-reported unaudited aggregate figures. |

---

## Facet 3: Business & Research Completeness

### Coverage Gaps

| Gap | Severity | Notes |
|---|---|---|
| Fund vintages and individual fund sizes not covered | Notable | Sources mention aggregate AUM but no per-fund breakdown. |
| Management fee and carry structure absent | Notable | No public source available; expected gap. |
| LP concentration and investor base not covered | Minor | Occasionally disclosed in press releases; worth checking. |
| Exit history and realized returns not covered | Critical | Key metric for PE firm assessment; no source retrieved. Flag for further research. |

### Analytical Quality Issues

- **Daxko Financial Estimates:** The Mindbody comp is reasonable but dated (2019 acquisition). A more recent comp or a note on the vintage of the comp data would strengthen the estimate.
- **Firm Profile — Investment Philosophy:** The section accurately reflects GI's stated approach but does not attempt to characterize the approach relative to peers. This is appropriate given source constraints but limits the memo's usefulness.

### Open Questions for Further Research

- What are GI Partners' realized returns on exited investments (e.g., DQ Communications, Rise Broadband)?
- What is the typical hold period across Fund IV and Fund VI investments?
- Are there any LP concentration concerns (e.g., CalPERS is a named investor — what share of committed capital does it represent)?
- Which portfolio companies are approaching the end of a typical 5–7 year hold and may be approaching exit?
- Has GI Partners raised or announced Fund VII?

---

## Audit Verdict

**Pass with Findings**

Two source integrity discrepancies identified (neither structural); one Critical coverage gap (exit/return history) expected given available sources. Dossier is suitable for internal review with the flagged items noted.
```
