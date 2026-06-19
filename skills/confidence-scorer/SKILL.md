# Skill: confidence-scorer

## Purpose

Applies the confidence rubric to prose that has already been annotated by `source-typer`. Reads each claim's source type tag (`[Public Document]`, `[Public Inference]`, or `[Private Inference]`) and its inline source citation, determines the correct confidence band per the rubric, injects `[High]`, `[Medium]`, or `[Low]` after the source type tag, and then **strips all inline source citations** from the prose.

This skill is the final step of the labeling pipeline. Its output is client-facing prose: clean, readable, with only the two inline tags (`[source type]` `[confidence band]`) remaining per claim. No raw citations appear in the output.

---

## Trigger Condition

Fired by the orchestrator after `source-typer` has annotated a prose section. Runs once per section (firm profile, each portco paragraph, each financial estimates section). Must not run before `source-typer`.

---

## Input Contract

```json
{
  "prose": "string — required. Prose already annotated by source-typer. Every load-bearing claim carries both a source type tag ([Public Document], [Public Inference], or [Private Inference]) and its resolved source citation ([Source: <identifier> — \"<quote>\"]).",
  "sources_used": [
    {
      "identifier": "string — filename or URL",
      "source_category": "string — 'official' (firm or company's own website/press releases) or 'third_party'"
    }
  ]
}
```

**Notes:**
- `sources_used` tells the scorer which sources are official vs. third-party, required to distinguish `[High]` from `[Medium]`. Without it, `[High]` cannot be assigned.
- The scorer reads the source type tag (`source-typer` output) and the source citation (provenance from prose-generating skills) together to determine the correct band.
- Claims annotated `[Source: none — agent inference ...]` are always `[Low]` regardless of source type tag.

---

## Scoring Rules (from confidence-rubric.md)

The scorer applies these rules in order:

**→ `[High]`** if all of the following are true:
- Source type tag is `[Public Document]`
- Source is official (firm's own website or press releases, or company's own website or press releases)
- Claim is factual and objective (not speculative, forward-looking, or self-reported aggregate)
- No conflicting official source exists for this claim

**→ `[Medium]`** if any of the following are true:
- Claim is `[Public Document]` but source is third-party (not official), corroborated by at least 3 independent sources
- Claim is `[Public Inference]` from an official source (interpretation of official language)
- Claim is `[Public Document]` but two official sources conflict on it (conflict must also be disclosed in prose)
- Claim is a direct attributed quote from an official representative but is forward-looking or subjective

**→ `[Low]`** if none of the above apply, including:
- Any `[Private Inference]` claim
- Any claim appearing in only 1–2 third-party sources with no official corroboration
- Any speculative or subjective characterization not from an official source

**Conflict rule:** When two sources disagree on a claim, the confidence band is capped at `[Medium]` regardless of source type, and the conflict must be noted in the prose before the tag.

---

## Output Contract

The skill returns the input prose with two transformations applied:
1. `[High]`, `[Medium]`, or `[Low]` injected immediately after each source type tag
2. All `[Source: ...]` citations stripped from the prose

**Before (source-typer output):**
```
GI Partners was founded in 2001 [Source: GI Partners Website.md — "Since our founding in 2001"] [Public Document] and is headquartered in San Francisco [Source: GI Partners Website.md — "...with offices in San Francisco..."] [Public Document]. The firm maintains roughly 15 active investments [Source: none — agent inference] [Private Inference].
```

**After (confidence-scorer output):**
```
GI Partners was founded in 2001 [Public Document] [High] and is headquartered in San Francisco [Public Document] [High]. The firm maintains roughly 15 active investments [Private Inference] [Low].
```

```json
{
  "annotated_prose": "string — client-facing prose with [source type] [confidence band] tags only; all [Source: ...] citations removed",
  "low_confidence_claims": ["string — verbatim sentence of every claim that received [Low], for the Flagged Claims section"]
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
| Prose contains claims with no source type tag | Log warning per untagged claim; do not assign a confidence band; leave claim untagged |
| `sources_used` is empty or missing | All claims default to `[Medium]` or `[Low]`; `[High]` cannot be assigned without source category confirmation |
| Conflicting claims detected | Cap both at `[Medium]`, insert conflict notice inline before both tags |
