# Plan format (every expert uses this structure)

Write the plan in the user's language; keep technical terms, equations, code and references in English.

```
# <Plan name> — <topic id and title>
Status: executed | proposed | uncertain   (one overall label, then per-item labels where mixed)

## 1. Goal
One or two sentences: what this plan makes possible for the study.

## 2. Inputs
What it relies on: upstream plans (by file), data, assumptions. Name each assumption.

## 3. Steps
Numbered, concrete, in execution order. For each step: what is done, how, with what tool,
and the output it produces. Include decision points ("if X fails, do Y").

## 4. Outputs
Files, tables, figures, numbers this plan hands to the next plan.

## 5. Done when
Observable criteria that tell a reader this plan is complete.

## 6. Risks and checks
What can go wrong, how it would show up, how it is guarded against.

## 7. Needs from other experts
Exact requests to other plans (e.g. "statistics: confirm minimum sample for X").

## 8. References used
Keys from refs.json only. No reference that has not been verified.
```

Rules: no claim without a source or an executed result; mark everything not executed as "proposed"; keep each step specific enough that someone else could carry it out without asking.
