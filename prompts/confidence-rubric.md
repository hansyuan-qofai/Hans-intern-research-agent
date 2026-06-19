# confidence-rubric.md

## Purpose

This rubric defines how a research agent must assign a confidence band to every claim it produces. Every claim in any output must carry one of three confidence labels: High, Medium, or Low. These labels communicate the evidentiary basis for each claim and must be applied before output is delivered. A claim must never be presented as established fact if its confidence band is Medium or Low.

---

## Confidence Band Definitions

### High Confidence

A claim qualifies as High Confidence if it satisfies all of the following criteria:

1. The claim originates from an official source. An official source is defined as the primary source for that category of information. For firm-level facts, the official source is the firm's own website and press releases. For portfolio company-level facts, the official source is that company's own website and press releases.
2. OR the claim comes from a direct, attributed quote from an officer or official representative of the entity in question.
3. AND the claim is factual and objective in nature. Speculative, forward-looking, or self-reported unaudited aggregate figures do not qualify as High Confidence, even if sourced from an official source.
4. AND no other official source conflicts with the claim. Where two official sources disagree, the claim is capped at Medium Confidence and the conflict must be disclosed.

---

### Medium Confidence

A claim qualifies as Medium Confidence if it satisfies any of the following criteria:

1. The claim is factual and objective in nature but does not meet the High Confidence bar. It qualifies as Medium Confidence if it is corroborated by at least 3 independent sources of origin (not 3 sources republishing the same upstream claim) that are reputable third-party outlets.
2. The claim is not factual or objective in nature (it involves interpretation, characterization, or judgment) but originates from an official source.
3. The claim is factual and objective in nature but two official sources conflict on it. It is assigned Medium Confidence regardless of the number of corroborating sources, and the conflict must be disclosed explicitly in the output.

---

### Low Confidence

A claim qualifies as Low Confidence if it does not satisfy the criteria for High or Medium Confidence. Specific cases that always produce a Low Confidence rating include:

1. The claim is unverifiable by any official source.
2. The claim appears in only 1 to 2 reputable third-party sources and no official source corroborates it.
3. The claim involves speculation or subjective judgment that does not originate from an official source, including characterizations produced by the agent itself from training data or internal reasoning.

Any claim that does not satisfy the criteria for High or Medium Confidence is assigned Low Confidence by default. Low Confidence claims must be labeled as such in the output and must not be presented as established fact.

---

## Examples

### High Confidence

**Claim:** GI Partners is a San Francisco-based private investment firm founded in 2001 by Rick Magnuson.
**Source:** GI Partners website, firm overview page.
**Classification Rationale:** Objective founding facts stated directly on the firm's official website. Satisfies criterion 1 (official source) and criterion 3 (factual and objective). No conflicting source retrieved.

---

**Claim:** GI Partners typically maintains a focused portfolio of 15 to 20 active PE investments at a time, enabling deep management partnership and board-level engagement.
**Source:** Corroborated by at least 3 independent reputable sources.
**Classification Rationale:** Factual and objective in nature, corroborated across multiple independent sources with no conflicts identified. Satisfies criteria 1 and 3.

---

**Claim:** GI Partners completed the acquisition of Charles River Laboratories' CDMO and Cell Solutions businesses in May 2026, forming Rose BioSolutions.
**Source:** GI Partners press release announcing the transaction (May 2026).
**Classification Rationale:** Stated directly in the official primary announcement for the transaction. Factual, objective, and uncontested. Satisfies criteria 1 and 3.

---

### Medium Confidence

**Claim:** Rose Bio fills a gap in the market for a truly end-to-end partner where every step, from starting materials to finished therapy, is part of a single, comprehensive offering.
**Source:** GI Partners press release for Rose BioSolutions.
**Classification Rationale:** Sourced from an official press release but contains subjective market characterization. Satisfies High Confidence criterion 2 (official source language) but fails criterion 3 because the claim is not factual and objective in nature. Classified as Medium Confidence under criterion 2 of that band.

---

**Claim:** Rose Bio is well positioned to deliver comprehensive solutions with the reliability, quality, and scale our customers need to move programs forward and bring therapies to patients.
**Source:** Direct quote from the COO of Rose BioSolutions in a GI Partners press release.
**Classification Rationale:** Direct attributed quote from an official representative of the entity, satisfying High Confidence criterion 2. However, the claim contains self-reported, forward-looking, and subjective judgment, failing High Confidence criterion 3. Classified as Medium Confidence under criterion 2 of that band.

---

**Claim:** GI Partners takes a control-oriented approach to its PE investments.
**Source:** GI Partners website, across multiple investment description pages.
**Classification Rationale:** GI's website describes investment structures across sole investor, co-lead, and co-investor roles but never uses the phrase "control-oriented." The characterization is the agent's interpretation of language across official pages. Subjective framing derived from an official source. Satisfies Medium Confidence criterion 2.

---

### Low Confidence

**Claim:** Daxko is headquartered in Birmingham, AL.
**Source:** None retrieved. Originated from the agent's training data.
**Classification Rationale:** No official or third-party source retrieved during the session states this fact. The agent presented trained background knowledge as a sourced claim. Unverifiable against any official source. Satisfies Low Confidence criterion 1 and criterion 3.

---

**Claim:** GI Partners Fund IV ran from a 2012 to 2017 vintage.
**Source:** None retrieved. Constructed by the agent from investment date inferences.
**Classification Rationale:** No GI document states Fund IV's vintage years. The agent generated 2012 as an opening year through internal reasoning with no retrieved source. The earliest confirmed Fund IV investment was 2015, making 2012 a fabrication. Satisfies Low Confidence criterion 3: a private inference presented as stated fact.

---

**Claim:** Aras offers an "open, upgradeable architecture."
**Source:** None retrieved. The GI portfolio page for Aras does not use this language.
**Classification Rationale:** Editorial framing drawn entirely from the agent's background knowledge of Aras as a product. No official or third-party source retrieved during the session contains this characterization. Satisfies Low Confidence criterion 3: subjective characterization produced by the agent from training data with no official corroboration.

---

## Boundary Cases

*To be added.*
