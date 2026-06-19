# Skill: dossier-assembler

## Purpose

Assembles all outputs from upstream skills into a single client-facing dossier. Takes the firm profile, portfolio company paragraphs, and financial estimates sections as fully labeled prose, then stitches them into a coherent, readable markdown document. All reference material — the sources list and flagged claims index — is placed at the end so it does not interrupt the main report body.

This skill does not generate new content, re-label claims, or modify any prose it receives. It only structures and formats.

---

## Trigger Condition

Fired by the orchestrator as the final step of the dossier run, after all `confidence-scorer` passes have completed for all sections. Runs once per dossier.

---

## Input Contract

```json
{
  "firm_name": "string — required.",
  "firm_profile": "string — required. Fully labeled prose from the firm-profiler → source-typer → confidence-scorer pipeline.",
  "portco_sections": [
    {
      "company_name": "string",
      "paragraph": "string — fully labeled prose from portco-profiler → source-typer → confidence-scorer",
      "sources_used": [
        {
          "identifier": "string — filename or URL",
          "source_category": "string — 'official' or 'third_party'"
        }
      ]
    }
  ],
  "financial_estimates": [
    {
      "company_name": "string",
      "estimates_prose": "string — fully labeled prose from private-data-approximator → source-typer → confidence-scorer",
      "comps_used": [
        {
          "comp_name": "string",
          "comp_type": "string",
          "source_url": "string",
          "metrics_borrowed": ["string"]
        }
      ]
    }
  ],
  "low_confidence_claims": [
    {
      "section": "string — e.g. 'Firm Profile', 'Daxko', 'Daxko Financial Estimates'",
      "claim": "string — verbatim sentence carrying [Low] tag"
    }
  ],
  "sources_used": [
    {
      "identifier": "string — filename or URL",
      "source_category": "string — 'official' or 'third_party'",
      "sections_supported": ["string — section names where this source was used"]
    }
  ]
}
```

---

## Output Structure

The assembler produces a single markdown file with the following top-level structure. Sections appear in this order:

```
# <Firm Name> — Research Dossier

_Preamble: generation date, model used, scope note._

---

## Part I: Firm Profile

<firm_profile prose>

---

## Part II: Portfolio Companies

### <Company Name>

<portco paragraph>

#### Financial Estimates
<financial estimates prose, if available for this company>

[repeated for each company, ordered alphabetically by company name]

---

## Appendix A: Sources

<master sources list>

---

## Appendix B: Flagged Claims

<master low-confidence claims index>
```

---

## Assembly Rules

**Main body:**
- Part I contains the firm profile prose verbatim, without modification.
- Part II contains one subsection per portfolio company, ordered alphabetically by `company_name`.
- Each company subsection contains its portco paragraph. If a financial estimates entry exists for that company, it follows immediately under an `#### Financial Estimates` subheader.
- If no financial estimates exist for a company, the subheader is omitted entirely — do not include a placeholder.

**Appendix A — Sources:**
- One unified master list covering all sources used across the entire dossier.
- Each entry: source identifier, category (Official / Third-Party), and the section(s) it supported.
- Sources are grouped: Official Sources first, then Third-Party Sources.
- Comp sources from `financial_estimates[].comps_used` are listed under a sub-group: "Comparable Company Sources."

**Appendix B — Flagged Claims:**
- All `[Low]` confidence claims compiled from every `confidence-scorer` run across the dossier.
- Grouped by section (Firm Profile first, then each portco alphabetically).
- Each entry is the verbatim claim sentence with its `[Private Inference] [Low]` or `[Public Inference] [Low]` tags intact.
- Opens with a brief reader note: _"The following claims did not meet the threshold for Medium or High confidence. They are included for completeness but should not be treated as established fact."_

---

## Worked Example

> To be populated after first run.

See `example-input.md` and `example-output.md` in this folder.

---

## Error Behavior

| Condition | Behavior |
|---|---|
| `firm_profile` is missing or empty | Return error: `"dossier-assembler: firm_profile is required"` |
| `portco_sections` is empty | Include Part II header with note: `_No portfolio company sections provided._` |
| A `portco_section` has no matching `financial_estimates` entry | Omit the Financial Estimates subheader for that company; no placeholder |
| `low_confidence_claims` is empty | Include Appendix B with note: `_No Low Confidence claims flagged in this dossier._` |
| `sources_used` is empty | Include Appendix A with note: `_No sources recorded._` |
