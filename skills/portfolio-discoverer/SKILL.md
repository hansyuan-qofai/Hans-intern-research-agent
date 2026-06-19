# Skill: portfolio-discoverer

## Purpose

Produces an inventory of portfolio companies for a given PE firm. The inventory is a flat list of company names, statuses, and investment dates — nothing more. The orchestrator uses this list to decide which companies to hand off to `portco-profiler`.

This skill does not profile companies, fetch press releases, or map supplementary sources. It only answers: "what portfolio companies exist, and what is their basic investment metadata?"

---

## Trigger Condition

Fired by the orchestrator after `firm-profiler` completes, before any `portco-profiler` calls. Runs once per dossier. The orchestrator provides exactly one of two input modes (not both).

---

## Input Contract

```json
{
  "firm_name": "string — required. Name of the PE firm.",
  "mode": "string — required. Either 'folder' or 'url'.",
  "folder_path": "string — required if mode is 'folder'. Path to the directory containing pre-downloaded portfolio company markdown files.",
  "url_hint": "string — required if mode is 'url'. URL of the PE firm's portfolio page to scrape."
}
```

**Mode rules:**
- `folder` mode takes precedence: if `folder_path` is provided and readable, the skill reads from disk and does not fetch any URLs — even if `url_hint` is also present.
- `url` mode: the skill fetches the provided URL and parses portfolio company names, statuses, and investment dates from the page content.
- If neither a valid `folder_path` nor a valid `url_hint` is provided, the skill returns an error.

---

## Output Contract

The skill returns a structured list. Each entry represents one portfolio company:

```json
[
  {
    "company_name": "string",
    "status": "string — e.g. 'Current' or 'Exited'",
    "investment_date": "string — as found in source; may be a range or partial date",
    "source": "string — either the filename (folder mode) or the URL (url mode)"
  }
]
```

**Rules:**
- All companies are returned regardless of status. The orchestrator filters.
- Fields not found in the source are set to `null`, not omitted.
- No confidence labels are applied at this stage — this skill returns raw inventory, not claims.
- No prose is generated. Output is structured data only.

---

## Worked Example

> A full worked example will be added after the skill is first run against GI Partners source files.

See `example-input.md` and `example-output.md` in this folder (to be populated on first run).

---

## Error Behavior

| Condition | Behavior |
|---|---|
| `mode` is `'folder'` but `folder_path` is missing or unreadable | Return error: `"portfolio-discoverer: folder_path not found or unreadable"` |
| `mode` is `'url'` but fetch fails | Return error: `"portfolio-discoverer: failed to fetch url_hint — <url>"` |
| Folder exists but contains no `.md` files | Return empty list `[]` with a warning: `"portfolio-discoverer: no markdown files found in folder_path"` |
| A company file is unreadable | Skip that file; log: `"portfolio-discoverer: skipped unreadable file — <filename>"` |
| Investment date or status not found in a file | Set field to `null`; do not infer or guess |
