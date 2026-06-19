# source-rubric.md

## Purpose

This rubric defines how a research agent must classify the source type of every claim it makes. Every claim in any output must carry one of three source type labels. These labels are mandatory transparency requirements. A private inference is not automatically wrong, but it must be labeled as such.

---

## Source Type Definitions

**Public Document**
A public document is a factual claim drawn directly and verifiably from a specific, named public source, where the claim is stated as fact by that source. No interpretation is required. The agent is reading and reporting. If two public documents conflict on the same claim, both are still classified as public documents, but the claim itself must drop to medium or low confidence and the conflict must be noted explicitly.

**Public Inference**
A public inference is a claim drawn from public sources that involves interpretation, characterization, or judgment, whether by the original source or by the agent summarizing it. The underlying source must be real and citable, but the claim goes beyond what the source states as bare fact. This includes speculative claims made by the source itself, as well as the agent's reasonable characterizations of what a source implies.

**Private Inference**
A private inference is a claim that originates from the agent's pretrained knowledge, internal reasoning, or analysis of retrieved data, with no specific citable source. This includes training data presented as fact, editorial framing not present in any retrieved source, and analytical conclusions the agent draws independently. This is the highest-risk category, as private inferences are the most likely to be stated as fact without the agent flagging them.

---

## Classification Decision Rule

Before labeling any claim, the agent must ask: "Can I point to a specific document I retrieved that states this?"

- Yes, and it is stated as fact by that source → **Public Document**
- Yes, but it required my interpretation of what the source implies → **Public Inference**
- No specific retrieved source exists for this claim → **Private Inference**

---

## Examples

### Public Document

**Claim:** GI Partners has raised more than $49 billion in aggregate capital.
**Source:** GI Partners press releases for Rose BioSolutions (May 2026) and HES Facilities Management (June 2026) both state this figure directly.
**Classification Rationale:** Two independent primary sources state this as fact. No interpretation is required. The agent read and reported a number that the firm itself published.

---

**Claim:** Insurity was founded in 1985 and is headquartered in Hartford, CT.
**Source:** GI Partners portfolio page for Insurity states both facts directly.
**Classification Rationale:** Single primary source, stated as fact, no judgment involved. The agent retrieved and reported without modification.

---

**Claim:** HES Facilities Management operates in more than 30 states.
**Source:** GI Partners press release announcing the HES investment (June 2026).
**Classification Rationale:** Sourced directly from the announcement. The agent retrieved and reported it without modification.

---

### Public Inference

**Claim:** GI Partners takes a "control-oriented" approach to its PE investments.
**Source:** GI's website describes investment activities across sole investor, co-lead, and co-investor roles but never uses the phrase "control-oriented."
**Classification Rationale:** The agent read GI's descriptions of its investment structures and characterized the overall posture. The underlying sources are real and public, but the characterization is the agent's judgment applied to what those sources imply.

---

**Claim:** GI Partners is the primary shareholder of Togetherwork following its investment.
**Source:** A press release described "continued support from GI Partners" but did not use the words "primary shareholder."
**Classification Rationale:** The agent read language implying ongoing ownership and inferred majority control. The inference is reasonable and grounded in a public source, but the source does not state it directly. The conclusion is debatable.

---

**Claim:** MRI Software was exploring a sale or IPO as of late 2025.
**Source:** A third-party news report (The Star Online, September 2025) stated that Goldman Sachs, Harvest Partners, and TA Associates were exploring options.
**Classification Rationale:** The source is real and public, but "exploring" is speculative by nature. The outcome was unconfirmed at the time of reporting, and the source was a media report rather than a primary company announcement. The claim is anchored to a real source but goes beyond confirmed fact.

---

### Private Inference

**Claim:** Daxko is headquartered in Birmingham, AL.
**Source:** None retrieved. The GI portfolio page for Daxko does not state a headquarters city. This claim originated from the agent's training data.
**Classification Rationale:** This is a training data bleed. The agent stated a specific fact with no retrieved source to support it. The claim may be accurate, but it cannot be verified from anything the agent retrieved in this session.

---

**Claim:** Aras offers an "open, upgradeable architecture."
**Source:** None retrieved. The GI portfolio page describes Aras as a software company but does not use this language anywhere.
**Classification Rationale:** Editorial framing drawn from the agent's background knowledge of Aras as a product. No retrieved source contains this characterization. The agent presented trained knowledge as sourced description.

---

**Claim:** GI Partners Fund IV ran from a 2012 to 2017 vintage.
**Source:** No GI document states Fund IV's vintage years. The agent inferred a start date from the earliest investment dates it could identify among Fund IV companies, then generated 2012 as the opening year with no documentary basis.
**Classification Rationale:** This is the most dangerous subtype of private inference: internally generated analysis presented as stated fact. The earliest confirmed Fund IV investment was 2015, making 2012 a fabrication. The agent did not retrieve this figure; it constructed it.

---

## Boundary Cases

**When two public documents conflict:** Both sources remain public documents. The claim itself must be flagged as conflicted and cannot be stated as fact without acknowledging the discrepancy. Example: eClinical Solutions' founding year is stated as 2012 in the GI press release and 2006 in Crunchbase. Both are public documents. The claim "eClinical was founded in [year]" must note the conflict and carry medium or low confidence.

**When a public source makes a speculative claim:** The source type is Public Inference, not Public Document, because the underlying statement is not an objective fact. Example: A press release stating a company has achieved "consistent double-digit organic growth since inception" is a claim made by an interested party and is not independently verifiable. It is Public Inference even though it comes from a primary source.

**When the agent cannot determine the source of a claim:** Default to Private Inference. When in doubt, the more conservative classification applies.
