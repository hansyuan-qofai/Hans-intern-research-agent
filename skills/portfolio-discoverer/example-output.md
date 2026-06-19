# portfolio-discoverer: Example Output

> To be populated with actual output after first run.

## Expected Output Shape

```json
[
  {
    "company_name": "Daxko",
    "status": "Current",
    "investment_date": "September 2016 to October 2021 (Fund IV); October 2021 (Fund VI)",
    "source": "Daxko.md"
  },
  {
    "company_name": "Rose BioSolutions",
    "status": "Current",
    "investment_date": "May 2026",
    "source": "Rose_Biosolutions.md"
  },
  {
    "company_name": "Flexential",
    "status": "Current",
    "investment_date": null,
    "source": "Flexential.md"
  }
]
```

**Notes:**
- `investment_date` is `null` when not present in the source file — the skill does not infer it.
- `source` is the filename in folder mode, or the scraped URL in url mode.
- Status values are taken verbatim from the source (e.g. "Current", "Exited") — not normalized.
