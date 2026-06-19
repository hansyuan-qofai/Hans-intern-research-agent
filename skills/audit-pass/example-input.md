# audit-pass: Example Input

> To be populated after first run.

## Example

```json
{
  "dossier_path": "dossiers/v2-claude-code.md",
  "sources_manifest": [
    { "identifier": "GI Partners Website.md", "source_category": "official", "sections_supported": ["Firm Profile"] },
    { "identifier": "GI Partners Wikipedia Entry.md", "source_category": "third_party", "sections_supported": ["Firm Profile"] },
    { "identifier": "Daxko.md", "source_category": "official", "sections_supported": ["Daxko"] },
    { "identifier": "Rose_Biosolutions.md", "source_category": "official", "sections_supported": ["Rose BioSolutions"] }
  ]
}
```

**What the audit will check:**

*Facet 1 (Readability):*
- Are any paragraphs so tag-dense they read as a label list rather than an investment memo?
- Are there grammar errors introduced by the pipeline (e.g. awkward sentence breaks around citation removals)?

*Facet 2 (Source Integrity):*
- Does any claim from `GI Partners Wikipedia Entry.md` (third-party) carry a `[High]` label? It should not — Wikipedia is not an official source.
- Are self-reported figures like "$49 billion in aggregate capital" labeled `[High]`? They should be `[Medium]`.

*Facet 3 (Business & Research Completeness):*
- Are fund vintages and sizes covered, or only AUM?
- Is carry structure or fee terms mentioned anywhere? Almost certainly not — these are open questions.
- Are all 23 portfolio companies present in Part II?
