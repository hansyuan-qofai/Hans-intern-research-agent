# portco-profiler: Example Output

> To be populated after first run.

## Expected Output Shape

```json
{
  "company_name": "Daxko",
  "paragraph": "Daxko is a SaaS-based member management and integrated payment processing platform serving health and wellness organizations including YMCAs, JCCs, enterprise health clubs, boutique fitness studios, and campus recreation facilities. Founded in 1998 and grown to serve more than 25 million members across 19,000 facilities in 55 countries, the company offers a comprehensive suite of technology tools tailored to member-based organizations. GI Partners made an initial investment through Fund IV in September 2016 as sole investor, then recapitalized the business in October 2021 through Fund VI in a co-lead role alongside new investors, reflecting continued conviction in the platform's growth trajectory. Since the recapitalization, Daxko has pursued an acquisition-led growth strategy to expand its product suite and addressable market within the health and wellness vertical.",
  "sources_used": [
    {
      "type": "portfolio_file",
      "identifier": "Daxko.md"
    },
    {
      "type": "press_release",
      "identifier": "Daxko Receives Investment to Accelerate Innovation and Growth.md"
    }
  ],
  "tier_reached": 1
}
```

**Notes:**
- No inline `[Public Document]` or `[High]` labels appear here — those are added by `source-typer` and `confidence-scorer` downstream.
- `tier_reached: 1` means a pre-downloaded portfolio file was found and used as the primary source.
- Press releases are Tier 2 supplements, always checked regardless of Tier 1 result.
