#!/usr/bin/env python3
"""
Standalone confidence-scorer script.

Reads a markdown file of numbered claims. Each claim carries an inline
[Source: <identifier> — "<quote>"] citation and a source type tag
([Public Document], [Public Inference], or [Private Inference]).

Calls the Anthropic API once with the confidence rubric as the system prompt.
Returns the same document with every [Source: ...] citation replaced by the
appropriate confidence band tag: [High], [Medium], or [Low].

Usage:
    python scripts/score_claims.py evals/50-chosen-evals.md
    python scripts/score_claims.py evals/50-chosen-evals.md --out evals/50-scored.md
"""

import argparse
import sys
from pathlib import Path

import anthropic

try:
    from dotenv import load_dotenv
    load_dotenv(Path(__file__).parent.parent / ".env")
except ImportError:
    pass

REPO_ROOT   = Path(__file__).parent.parent
PROMPTS_DIR = REPO_ROOT / "prompts"
MODEL       = "claude-sonnet-4-6"
MAX_TOKENS  = 8192


# ---------------------------------------------------------------------------
# System prompt — built from the confidence rubric contract document
# ---------------------------------------------------------------------------

SYSTEM_PROMPT_TEMPLATE = """\
You are a confidence-scoring analyst applying the confidence rubric below to a list \
of research claims. Your sole task is to assign a confidence band to every claim.

{confidence_rubric}

---

# Source Rubric (for reference)

{source_rubric}

---

# Your Task

You will receive a numbered list of claims. Each claim is followed by:
  1. An inline source citation:  [Source: <identifier> — "<quote>"]
     OR an interpreted citation: [Source: <identifier> — interpreted from: "<quote>"]
     OR no source:               [Source: none — agent inference ...]
     OR a source-typer note:     [source-typer: unattributed claim ...]
  2. A source type tag: [Public Document], [Public Inference], or [Private Inference]

For each claim, apply the confidence rubric using this decision process:

→ [High] if ALL of the following are true:
   - Source type is [Public Document]
   - The identifier is an official source (the firm's own website/press releases,
     or the company's own website/press releases — NOT Wikipedia or third-party media)
   - The claim is factual and objective (not speculative, forward-looking,
     or a self-reported unaudited aggregate figure)
   - No conflict with another source exists in this document

→ [Medium] if ANY of the following are true:
   - [Public Document] from an official source, but the claim is speculative,
     forward-looking, or a self-reported aggregate (e.g. total AUM, fund size)
   - [Public Document] from a third-party source (e.g. Wikipedia, news outlet)
     corroborated by 3+ independent sources
   - [Public Inference] from an official source
   - A direct attributed quote from an official representative that is
     forward-looking or subjective in nature
   - Two official sources conflict on this claim (cap at Medium; note conflict)

→ [Low] if none of the above apply, including:
   - [Private Inference] — always Low
   - [Source: none — agent inference ...] — always Low
   - [source-typer: unattributed ...] — always Low
   - [Public Document] from a single third-party source with no official corroboration
   - Any speculative/subjective characterization not from an official source

Source identifiers that count as OFFICIAL for GI Partners:
  - "GI Partners Website.md"
  - Any file ending in .md whose name begins with a GI Partners portfolio company
    name (e.g. "Daxko.md", "Access.md", "Atlas_Technical_Consultants.md")
  - Press release files (any .md file with a press release title)

Source identifiers that count as THIRD-PARTY:
  - "GI Partners Wikipedia Entry.md"
  - Any news outlet URL or media file

# Output Format

Return the SAME numbered list, with every [Source: ...] citation REPLACED by the
confidence band you assigned. Keep everything else — the claim text and the
source type tag — exactly as given.

Input format per claim:
  N. <claim text> [Source: <id> — "<quote>"] [Source Type Tag]

Output format per claim:
  N. <claim text> [Source Type Tag] [Confidence Band]

For claims with no citation or an unattributed note, output:
  N. <claim text> [Private Inference] [Low]

Do not add explanations, preamble, or a summary. Return only the numbered list.
"""


def load_rubric(filename: str) -> str:
    p = PROMPTS_DIR / filename
    if not p.exists():
        raise FileNotFoundError(f"Rubric not found: {p}")
    return p.read_text(encoding="utf-8")


def score_document(input_path: Path) -> str:
    client = anthropic.Anthropic()

    claims_text = input_path.read_text(encoding="utf-8")
    confidence_rubric = load_rubric("confidence-rubric.md")
    source_rubric     = load_rubric("source-rubric.md")

    system = SYSTEM_PROMPT_TEMPLATE.format(
        confidence_rubric=confidence_rubric,
        source_rubric=source_rubric,
    )

    user = f"""\
Here is the list of claims to score. Replace each [Source: ...] citation with \
the correct confidence band ([High], [Medium], or [Low]) per the rubric.

{claims_text}
"""

    print(f"Sending {input_path.name} to {MODEL}...")
    message = client.messages.create(
        model=MODEL,
        max_tokens=MAX_TOKENS,
        system=system,
        messages=[{"role": "user", "content": user}],
    )
    return message.content[0].text


def main() -> None:
    parser = argparse.ArgumentParser(description="Score claims with confidence bands via Claude API")
    parser.add_argument("input", help="Path to markdown file of numbered claims")
    parser.add_argument(
        "--out",
        help="Output path (default: evals/<input-stem>-scored.md)",
    )
    args = parser.parse_args()

    input_path = Path(args.input)
    if not input_path.exists():
        print(f"Error: input file not found: {input_path}")
        sys.exit(1)

    if args.out:
        output_path = Path(args.out)
    else:
        output_path = input_path.parent / f"{input_path.stem}-scored.md"

    scored = score_document(input_path)

    output_path.write_text(scored, encoding="utf-8")
    print(f"Scored output written → {output_path}")


if __name__ == "__main__":
    main()
