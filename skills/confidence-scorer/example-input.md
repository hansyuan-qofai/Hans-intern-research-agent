# confidence-scorer: Example Input

> To be populated after first run.

## Example — Firm Profile Snippet (post source-typer)

```json
{
  "prose": "GI Partners is a private alternatives investment firm [Public Document] founded in 2001 [Public Document] by Rick Magnuson [Public Document], headquartered in San Francisco [Public Document] with additional offices in New York, Dallas, Chicago, Greenwich, Scottsdale, and London [Public Document]. The firm has raised more than $49 billion in aggregate capital from institutional investors worldwide [Public Document]. GI Partners takes a control-oriented approach to its PE investments [Public Inference], prioritizing companies where operational value creation is the primary return driver [Public Inference]. The firm is believed to maintain a focused portfolio of 15 to 20 active PE investments at a time [Private Inference].",
  "sources_used": [
    {
      "identifier": "GI Partners Website.md",
      "source_category": "official"
    },
    {
      "identifier": "GI Partners Wikipedia Entry.md",
      "source_category": "third_party"
    }
  ]
}
```

**What the scorer must determine:**
- "founded in 2001" → `[Public Document]` from official source, factual → `[High]`
- "raised more than $49 billion" → `[Public Document]` from official source, but self-reported aggregate figure → `[Medium]` (fails High criterion 3: self-reported unaudited aggregate)
- "control-oriented approach" → `[Public Inference]` from official source → `[Medium]`
- "believed to maintain 15 to 20 active PE investments" → `[Private Inference]` → `[Low]`
