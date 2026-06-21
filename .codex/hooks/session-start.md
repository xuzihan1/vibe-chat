# Hook Contract: session-start

Purpose: orient a new session before routing work.

## Required Checks

- Inspect whether these project fact documents exist:
  - `Product-Spec.md`
  - `Design-Brief.md`
  - `ARCHITECTURE.md`
  - `DEV-PLAN.md`
- Inspect pending governance queues:
  - `.codex/evolution/signals/`
  - `.codex/evolution/proposals/`
- Classify the user's current request as one of:
  - product specification
  - design brief
  - design making
  - architecture
  - development planning
  - goal creation
  - implementation
  - bug fixing
  - independent review
  - release
  - skill building
  - evolution governance

## Routing

- Pending evolution proposals should be surfaced before unrelated long-running work.
- Missing or unstable product facts route to `product-spec-builder`.
- Missing or unstable visual direction routes to `design-brief-builder`.
- Missing phase order or acceptance evidence routes to `dev-planner`.
- Missing executable goal boundaries route to `goal-creator`.

## Output

Give a short routing statement and proceed with the smallest relevant component.
