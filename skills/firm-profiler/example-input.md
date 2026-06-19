# firm-profiler: Example Input

> This file will be populated with a real input example after the skill is first run against GI Partners source files.

## Expected Input Shape

```json
{
  "firm_name": "GI Partners",
  "source_paths": [
    "sources/GI Partners Website.md",
    "sources/GI Partners Wikipedia Entry.md"
  ],
  "url_hints": []
}
```

**Notes:**
- `url_hints` is empty here — the skill defaults to the two pre-downloaded markdown files.
- Both paths are relative to the repo root.
- A run with URL hints would add entries like `"https://www.gipartners.com/about"` to `url_hints`.
