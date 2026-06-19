# private-data-approximator: Example Output

> To be populated after first run.

## Expected Output Shape

```json
{
  "company_name": "Daxko",
  "estimates_prose": "Daxko's financial profile is not publicly disclosed; the following estimates are derived from comparable public companies and should be treated as rough approximations only.\n\nRevenue: Mindbody, a vertical SaaS platform for fitness and wellness businesses acquired by Vista Equity Partners in 2019, reported approximately $150M in ARR at acquisition serving a similar fitness facility customer base. Daxko's reported 19,000 facility customers and 25 million end-members suggests a comparable or modestly larger customer footprint. On that basis, Daxko's annual revenue is estimated at $150M–$300M [Private Inference] [Low] (comp: Mindbody, ~$150M ARR at ~15,000 locations at acquisition).\n\nEBITDA Margin: Vertical SaaS companies in the member management space with integrated payments typically operate at EBITDA margins of 20%–35% at scale, based on public comparables including EZFacility parent Jonas Software (Constellation Software subsidiary) and publicly disclosed transaction multiples for similar software businesses. Daxko's EBITDA is estimated at $30M–$100M [Private Inference] [Low] (comp: Jonas Software vertical SaaS margin profile; Mindbody disclosed margin at acquisition).\n\nCustomer Count: The 19,000 facility figure is stated directly in source materials and is not estimated here.",
  "comps_used": [
    {
      "comp_name": "Mindbody",
      "comp_type": "acquired_private",
      "source_url": "https://www.businesswire.com/news/home/20190101005000/en/Vista-Equity-Partners-Completes-Acquisition-of-Mindbody",
      "metrics_borrowed": ["ARR", "customer_count"]
    },
    {
      "comp_name": "Jonas Software (Constellation Software)",
      "comp_type": "public_equity",
      "source_url": "https://www.csisoftware.com/",
      "metrics_borrowed": ["EBITDA_margin"]
    }
  ],
  "metrics_not_estimated": ["operating_cash_flow", "headcount", "net_revenue_retention"],
  "anchor_signals_used": [
    "19,000 facility customers",
    "25 million end-members",
    "founded 1998",
    "SaaS + integrated payments",
    "health and wellness vertical",
    "PE recapitalization 2021"
  ]
}
```

**Key labeling notes:**
- Every inferred figure carries `[Private Inference]` `[Low]` inline in the prose.
- Each estimate cites the specific comp and the comp's known metric in parentheses.
- The customer count (19,000 facilities) is passed through without re-estimation because it is directly sourced.
- URLs in `comps_used` will be real fetched URLs after a live run.
