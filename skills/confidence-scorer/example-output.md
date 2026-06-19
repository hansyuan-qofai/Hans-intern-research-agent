# confidence-scorer: Example Output

> To be populated after first run.

## Expected Output Shape

```json
{
  "annotated_prose": "GI Partners is a private alternatives investment firm [Public Document] [High] founded in 2001 [Public Document] [High] by Rick Magnuson [Public Document] [High], headquartered in San Francisco [Public Document] [High] with additional offices in New York, Dallas, Chicago, Greenwich, Scottsdale, and London [Public Document] [High]. The firm has raised more than $49 billion in aggregate capital from institutional investors worldwide [Public Document] [Medium]. GI Partners takes a control-oriented approach to its PE investments [Public Inference] [Medium], prioritizing companies where operational value creation is the primary return driver [Public Inference] [Medium]. The firm is believed to maintain a focused portfolio of 15 to 20 active PE investments at a time [Private Inference] [Low].",
  "// note": "All [Source: ...] citations have been stripped. This is the client-facing prose.",
  "low_confidence_claims": [
    "The firm is believed to maintain a focused portfolio of 15 to 20 active PE investments at a time [Private Inference] [Low]."
  ]
}
```

**Scoring rationale for each claim:**
- "private alternatives investment firm" → official source, factual → `[High]`
- "founded in 2001" → official source, factual, uncontested → `[High]`
- "by Rick Magnuson" → official source, factual → `[High]`
- "headquartered in San Francisco" → official source, factual → `[High]`
- "offices in New York, Dallas..." → official source, factual → `[High]`
- "$49 billion in aggregate capital" → official source but self-reported unaudited aggregate → `[Medium]`
- "control-oriented approach" → `[Public Inference]` from official source → `[Medium]`
- "operational value creation is the primary return driver" → `[Public Inference]` from official source → `[Medium]`
- "15 to 20 active PE investments" → `[Private Inference]` → `[Low]`
