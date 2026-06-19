# source-typer: Example Output

> To be populated after first run.

## Expected Output Shape

```json
{
  "annotated_prose": "GI Partners is a private alternatives investment firm [Source: GI Partners Website.md — \"GI Partners is a private alternatives investment firm with offices in San Francisco, New York, Dallas, Chicago, Greenwich, Scottsdale, and London.\"] [Public Document] founded in 2001 [Source: GI Partners Website.md — \"Since our founding in 2001\"] [Public Document] by Rick Magnuson [Source: GI Partners Wikipedia Entry.md — \"GI Partners was founded in 2001 by Rick Magnuson\"] [Public Document]. The firm has raised more than $49 billion in aggregate capital [Source: GI Partners Website.md — \"The firm has raised more than $49 billion in capital from leading institutional investors around the world\"] [Public Document]. GI Partners takes a control-oriented approach to its PE investments [Source: GI Partners Website.md — interpreted from: \"our investment activities span sole investor, co-lead, and co-investor roles\"] [Public Inference]. The firm is believed to maintain a focused portfolio of 15 to 20 active PE investments at a time [Source: none — agent inference] [Private Inference]."
}
```

**Notes:**
- Each citation keeps its full text intact — the source type tag is appended after it, not substituted for it.
- The citation and source type tag travel together as a unit into `confidence-scorer`.
- `confidence-scorer` reads both the source type tag and the `source_category` of each identifier (official vs. third-party) to determine the confidence band.
