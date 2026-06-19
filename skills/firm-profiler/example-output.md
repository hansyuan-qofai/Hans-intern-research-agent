# firm-profiler: Example Output

> This file will be populated with the actual model output after the skill is first run against GI Partners source files.

## Expected Output Shape

The skill returns a markdown string structured as follows:

```
## Firm Overview
[prose with inline [Public Document] [High] labels per claim]

## Investment Strategies
[prose with inline labels]

## Fund History & AUM
[prose with inline labels]

## Leadership & Key Personnel
[prose with inline labels]

## Investment Philosophy
[prose with inline labels]

## Notable Recent Transactions
[prose with inline labels]

## Sources Used
- GI Partners Website.md — supported claims: founding year, office locations, AUM figure, investment strategies
- GI Partners Wikipedia Entry.md — supported claims: ...

## Flagged Claims
- "[Low confidence claim text here]" [Private Inference] [Low]
```
