# Skill: private-data-approximator

## Purpose

Estimates undisclosed financial metrics for a single portfolio company by identifying publicly traded or recently acquired comparable companies and reasoning from their known metrics. The baseline targets are revenue and EBITDA, but the skill extends to any financial or operational metric (operating margin, customer count, ARR, headcount, etc.) for which anchor data exists in the source material and a credible public comp can be found.

Every estimate produced by this skill is speculative by definition. All inferred figures cite both the comparable company used as the basis and the specific metric borrowed from it. No estimate is presented as established fact. Source type and confidence band tags are applied by downstream skills (`source-typer`, `confidence-scorer`).

---

## Trigger Condition

Fired by the orchestrator after `portco-profiler` produces a paragraph for a given company. Runs once per portfolio company. Intended to be called in parallel across all companies, matching the parallelism pattern of `portco-profiler`.

---

## Input Contract

```json
{
  "company_name": "string — required.",
  "portco_paragraph": "string — required. The prose paragraph produced by portco-profiler for this company.",
  "known_metrics": {
    "description": "optional object of any explicitly sourced metrics already known. Keys are metric names (e.g. 'customer_count', 'founded_year', 'employee_count'). Values are strings taken verbatim from sources.",
    "example": {
      "customer_count": "19,000 facilities across 55 countries",
      "founded_year": "1998"
    }
  }
}
```

**Notes:**
- `portco_paragraph` is the primary context. The skill reads it to extract any anchor data points (scale signals, customer counts, founding dates, geography, sector) before searching for comps.
- `known_metrics` is optional and additive — it gives the orchestrator a way to pass in structured anchor data that may be harder to parse from prose.
- The skill does not receive a list of comps. It finds them itself.

---

## Estimation Workflow

The skill follows this sequence:

**Step 1 — Extract anchor signals**
Parse `portco_paragraph` and `known_metrics` for any quantitative or categorical signals that constrain company size: customer count, facility count, employee count, founding year, geographic footprint, disclosed deal size, stated growth rates, named verticals.

**Step 2 — Identify comp search dimensions**
From the anchor signals, derive a comp search profile: sector, approximate age, approximate scale tier (e.g. "mid-market SaaS, ~$50–200M ARR range, founded late 1990s"). This profile drives the web search.

**Step 3 — Find public comparables**
Search the web for publicly traded companies or recently acquired private companies in the same sector and approximate scale tier. Prefer:
- Companies with disclosed revenue and EBITDA (or margin) figures
- Companies of similar age and customer base size
- Recent comparable M&A transactions with disclosed deal metrics (EV/Revenue, EV/EBITDA multiples)

Require at least one named, citable comp before producing any estimate. If no credible comp is found, return a gap notice rather than an uncited estimate.

**Step 4 — Estimate metrics**
For each estimable metric, reason explicitly from the comp: state the comp's known figure, state the reasoning connecting it to the portfolio company, and produce a range (not a point estimate). Annotate every inferred figure with:
`[Source: none — agent inference from comp: <comp_name>, <comp_metric>: <comp_value>]`

**Step 5 — Surface explicitly disclosed metrics**
Any metric already stated in the source material (from `portco_paragraph` or `known_metrics`) is reported as-is with its appropriate source type and confidence label — not re-estimated.

---

## Output Contract

The skill returns a prose section (not a single paragraph — this section may span several short paragraphs organized by metric). Each inferred figure must:
1. Cite the comparable company by name with a brief description of why it is comparable
2. State the comp's known metric value and the reasoning applied
3. Express the estimate as a range, not a point
4. Carry `[Private Inference]` `[Low]` inline

Explicitly sourced metrics carry their own appropriate labels (assigned by `source-typer` and `confidence-scorer` downstream; this skill passes them through unlabeled from the input paragraph).

```json
{
  "company_name": "string",
  "estimates_prose": "string — multi-paragraph prose section with inline [Private Inference] [Low] labels on all inferred figures",
  "comps_used": [
    {
      "comp_name": "string",
      "comp_type": "string — 'public_equity' or 'acquired_private'",
      "source_url": "string — URL where the comp's metrics were found",
      "metrics_borrowed": ["string — list of metric names used from this comp"]
    }
  ],
  "metrics_not_estimated": ["string — list of metrics for which no credible comp was found"],
  "anchor_signals_used": ["string — list of anchor signals extracted from portco_paragraph"]
}
```

---

## Worked Example

> To be populated after first run.

See `example-input.md` and `example-output.md` in this folder.

---

## Error Behavior

| Condition | Behavior |
|---|---|
| No anchor signals extractable from paragraph | Return error: `"private-data-approximator: insufficient anchor signals for — <name>"` |
| No credible comp found for any metric | Return gap notice: `"private-data-approximator: no comparable found — all financial metrics ungated for <name>"` |
| Web search fails entirely | Return error: `"private-data-approximator: web search unavailable"` |
| Metric is explicitly disclosed in source | Pass through as-is; do not re-estimate |
