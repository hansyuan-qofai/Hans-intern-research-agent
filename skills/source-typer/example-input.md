# source-typer: Example Input

> To be populated after first run.

## Example — Firm Profile Snippet (post firm-profiler)

```json
{
  "prose": "GI Partners is a private alternatives investment firm [Source: GI Partners Website.md — \"GI Partners is a private alternatives investment firm with offices in San Francisco, New York, Dallas, Chicago, Greenwich, Scottsdale, and London.\"] founded in 2001 [Source: GI Partners Website.md — \"Since our founding in 2001\"] by Rick Magnuson [Source: GI Partners Wikipedia Entry.md — \"GI Partners was founded in 2001 by Rick Magnuson\"]. The firm has raised more than $49 billion in aggregate capital [Source: GI Partners Website.md — \"The firm has raised more than $49 billion in capital from leading institutional investors around the world\"]. GI Partners takes a control-oriented approach to its PE investments [Source: GI Partners Website.md — interpreted from: \"our investment activities span sole investor, co-lead, and co-investor roles\"]. The firm is believed to maintain a focused portfolio of 15 to 20 active PE investments at a time [Source: none — agent inference]."
}
```

**What source-typer must determine for each claim:**
- "private alternatives investment firm" → direct quote, no interpretation → `[Public Document]`
- "founded in 2001" → direct quote, no interpretation → `[Public Document]`
- "by Rick Magnuson" → direct quote from Wikipedia → `[Public Document]`
- "$49 billion in aggregate capital" → direct quote, no interpretation → `[Public Document]`
- "control-oriented approach" → `interpreted from:` prefix → `[Public Inference]`
- "15 to 20 active PE investments" → `[Source: none — agent inference]` → `[Private Inference]`
