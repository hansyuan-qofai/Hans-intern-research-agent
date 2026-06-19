# Skill: source-typer

## Purpose

Applies the source rubric to prose that has been annotated with inline source citations by upstream skills (`firm-profiler`, `portco-profiler`, `private-data-approximator`). For each load-bearing claim, reads the attached citation and classifies it as `[Public Document]`, `[Public Inference]`, or `[Private Inference]`, injecting that tag inline.

This skill does not generate prose, rewrite claims, or assign confidence bands. It only reads citations and applies source type classifications.

---

## Trigger Condition

Fired by the orchestrator after a prose-generating skill (`firm-profiler`, `portco-profiler`, or `private-data-approximator`) produces citation-annotated output. Runs once per prose section. Must run before `confidence-scorer`.

---

## Input Contract

```json
{
  "prose": "string — required. Prose from a prose-generating skill, with every load-bearing claim followed by an inline citation in the format: [Source: <identifier> — \"<quote>\"] or [Source: <identifier> — interpreted from: \"<quote>\"] or [Source: none — agent inference ...]"
}
```

No source documents are passed in. The skill works entirely from the citations embedded in the prose — those citations carry the provenance context needed for classification.

---

## Classification Rules (from source-rubric.md)

For each claim and its citation, the skill asks: **"Can I point to a specific document that was retrieved that states this?"**

**→ `[Public Document]`** when:
- The citation references a specific named source (`[Source: <identifier> — "<quote>"]`)
- The quote shows the source stating the claim as a direct fact
- No interpretation by the prose-generating skill was required to arrive at the claim
- Citation does NOT use the `interpreted from:` prefix

**→ `[Public Inference]`** when:
- The citation references a specific named source (`[Source: <identifier> — interpreted from: "<quote>"]`)
- The claim goes beyond what the source states as bare fact — it involves characterization, judgment, or reasonable inference from what the source implies
- This includes speculative statements made by the source itself (e.g. "well-positioned to..."), which are inferences even if sourced

**→ `[Private Inference]`** when:
- The citation is `[Source: none — agent inference ...]`
- No specific retrieved source exists for the claim
- When in doubt between `[Public Inference]` and `[Private Inference]`, default to `[Private Inference]`

---

## Output Contract

The skill returns the input prose with a source type tag injected immediately after each citation. The citation and tag appear together as a unit:

**Input (from prose-generating skill):**
```
GI Partners was founded in 2001 [Source: GI Partners Website.md — "Since our founding in 2001"].
GI Partners takes a control-oriented approach [Source: GI Partners Website.md — interpreted from: "sole investor, co-lead, and co-investor roles"].
The firm maintains roughly 15 active investments [Source: none — agent inference].
```

**Output (source-typer annotated):**
```
GI Partners was founded in 2001 [Source: GI Partners Website.md — "Since our founding in 2001"] [Public Document].
GI Partners takes a control-oriented approach [Source: GI Partners Website.md — interpreted from: "sole investor, co-lead, and co-investor roles"] [Public Inference].
The firm maintains roughly 15 active investments [Source: none — agent inference] [Private Inference].
```

```json
{
  "annotated_prose": "string — prose with source type tags injected after each citation"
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
| Claim has no citation at all | Classify as `[Private Inference]`; log warning: `"source-typer: unattributed claim found — defaulting to [Private Inference]"` |
| Citation format is malformed | Classify as `[Private Inference]`; log warning with the malformed citation |
| Citation uses `interpreted from:` prefix | Always classify as `[Public Inference]`, never `[Public Document]` |
| Citation is `[Source: none — ...]` | Always classify as `[Private Inference]`, never any other type |
