# portfolio-discoverer: Example Input

> To be populated with a real example after first run.

## Example A — Folder Mode (pre-downloaded files)

```json
{
  "firm_name": "GI Partners",
  "mode": "folder",
  "folder_path": "sources/portfolio_companies"
}
```

The skill reads every `.md` file in `sources/portfolio_companies/`, extracts company name, status, and investment date from each, and returns the inventory. No network requests are made.

---

## Example B — URL Mode (live scrape)

```json
{
  "firm_name": "GI Partners",
  "mode": "url",
  "url_hint": "https://www.gipartners.com/portfolio"
}
```

The skill fetches the portfolio page, parses the list of companies and their metadata, and returns the inventory. Used when no pre-downloaded files exist.
