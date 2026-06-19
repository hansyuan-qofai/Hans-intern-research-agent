# portco-profiler: Example Input

> To be populated after first run.

## Example — Single Company Invocation

```json
{
  "company_name": "Daxko"
}
```

The skill will:
1. Look for `sources/portfolio_companies/Daxko.md` → found, read it (Tier 1)
2. Scan `sources/official_press_releases /` for files containing "daxko" → collect matches (Tier 2)
3. Skip web search entirely because Tier 1 was satisfied

---

## Example — Company With No Pre-Downloaded File

```json
{
  "company_name": "Hypothetical Co"
}
```

The skill will:
1. Look for `sources/portfolio_companies/Hypothetical_Co.md` → not found
2. Scan press releases for "hypothetical" → no matches
3. Fall back to web search for `"Hypothetical Co GI Partners portfolio"` (Tier 3)
