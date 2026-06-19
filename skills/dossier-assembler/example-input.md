# dossier-assembler: Example Input

> To be populated after first run.

## Abbreviated Example (two companies shown)

```json
{
  "firm_name": "GI Partners",
  "firm_profile": "## Firm Overview\n\nGI Partners is a private alternatives investment firm [Public Document] [High] founded in 2001 [Public Document] [High] by Rick Magnuson [Public Document] [High], headquartered in San Francisco [Public Document] [High]...",
  "portco_sections": [
    {
      "company_name": "Daxko",
      "paragraph": "Daxko is a SaaS-based member management and integrated payment processing platform [Public Document] [High] serving health and wellness organizations including YMCAs, JCCs, and enterprise health clubs [Public Document] [High]. Founded in 1998 [Public Document] [High], the company serves more than 25 million members across 19,000 facilities in 55 countries [Public Document] [High]. GI Partners made an initial investment through Fund IV in September 2016 as sole investor [Public Document] [High], then recapitalized the business in October 2021 through Fund VI in a co-lead role [Public Document] [High].",
      "sources_used": [
        { "identifier": "Daxko.md", "source_category": "official" },
        { "identifier": "Daxko Receives Investment to Accelerate Innovation and Growth.md", "source_category": "official" }
      ]
    },
    {
      "company_name": "Rose BioSolutions",
      "paragraph": "Rose BioSolutions is the leading provider of advanced manufacturing capabilities across the cell and gene therapy space [Public Inference] [Medium]...",
      "sources_used": [
        { "identifier": "Rose_Biosolutions.md", "source_category": "official" },
        { "identifier": "GI Partners Completes Acquisition of the CDMO and Cell Solutions Businesses from Charles River Laboratories and forms Rose BioSolutions.md", "source_category": "official" }
      ]
    }
  ],
  "financial_estimates": [
    {
      "company_name": "Daxko",
      "estimates_prose": "Daxko's financial profile is not publicly disclosed. Based on comparable public companies, annual revenue is estimated at $150M–$300M [Private Inference] [Low] (comp: Mindbody, ~$150M ARR at acquisition)...",
      "comps_used": [
        {
          "comp_name": "Mindbody",
          "comp_type": "acquired_private",
          "source_url": "https://www.businesswire.com/...",
          "metrics_borrowed": ["ARR", "customer_count"]
        }
      ]
    }
  ],
  "low_confidence_claims": [
    {
      "section": "Firm Profile",
      "claim": "The firm is believed to maintain a focused portfolio of 15 to 20 active PE investments at a time [Private Inference] [Low]."
    },
    {
      "section": "Daxko Financial Estimates",
      "claim": "Annual revenue is estimated at $150M–$300M [Private Inference] [Low] (comp: Mindbody, ~$150M ARR at acquisition)."
    }
  ],
  "sources_used": [
    { "identifier": "GI Partners Website.md", "source_category": "official", "sections_supported": ["Firm Profile"] },
    { "identifier": "GI Partners Wikipedia Entry.md", "source_category": "third_party", "sections_supported": ["Firm Profile"] },
    { "identifier": "Daxko.md", "source_category": "official", "sections_supported": ["Daxko"] },
    { "identifier": "Rose_Biosolutions.md", "source_category": "official", "sections_supported": ["Rose BioSolutions"] }
  ]
}
```
