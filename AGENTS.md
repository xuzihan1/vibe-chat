# all_buiding_plan 5.0 Runtime Rules

This project uses the all_buiding_plan 5.0 workflow. The source package lives in `all_buiding_plan_5.0/`; the active project-local runtime mirrors live in `.agents/`, `.codex/skills/`, and `.codex/agents/`.

## Primary Flow

Route product work through this document-driven chain:

1. `product-spec-builder` creates or updates `Product-Spec.md` and `Product-Spec-CHANGELOG.md`.
2. `design-brief-builder` creates or updates `Design-Brief.md` after Product Spec is stable.
3. `design-maker` creates high-fidelity design assets and `Design-Coverage.md` when UI design is needed.
4. `architecture-builder` creates or updates `ARCHITECTURE.md` and ADRs when system boundaries affect execution.
5. `dev-planner` creates or updates `DEV-PLAN.md` with independently verifiable phases.
6. `goal-creator` turns the next task or phase into an executable Goal under `.codex/goals/`.
7. `dev-builder` implements the current Goal or phase.
8. `independent-reviewer` produces a clean-context Review Report under `.codex/reviews/`.
9. `quality-gates` decides whether completion, commit, release, or stop events are allowed, warned, or blocked.
10. `release-builder` handles build, audit, packaging, release, and rollback when explicitly in release scope.
11. `evolution-manager` turns real failures and user corrections into proposals under `.codex/evolution/proposals/`.

## Routing Rules

- If product intent, users, scope, workflows, permissions, AI autonomy, failure states, or acceptance criteria are unclear, use `product-spec-builder`.
- If visual direction, information density, design system, layout language, state treatment, or anti-patterns are unclear, use `design-brief-builder`.
- If module ownership, data flow, external integrations, runtime boundaries, or irreversible technical choices are unclear, use `architecture-builder`.
- If phase ordering, dependencies, user-visible slices, or validation evidence are unclear, use `dev-planner`.
- If execution scope, completion criteria, evidence, autonomy, or stop rules are unclear, use `goal-creator`.
- If implementation is requested and a Goal or equivalent boundary exists, use `dev-builder`.
- If implementation claims completion, use `independent-reviewer` and `quality-gates` before declaring the Goal complete.
- If failures repeat or a user correction exposes a reusable process gap, capture an evolution signal and route it to `evolution-manager`.

## Document Ownership

- Product Spec owns product behavior, users, scope, permissions, AI autonomy, and acceptance criteria.
- Design Brief owns visual direction, interaction feel, reference and anti-reference choices, and design constraints.
- Design assets own concrete screens, tokens, components, and state coverage.
- Architecture owns system boundaries, data ownership, interfaces, runtime trust boundaries, and ADRs.
- DEV-PLAN owns phase order, dependencies, scope per phase, and required acceptance evidence.
- Goal owns one execution loop: target outcome, scope, non-goals, acceptance criteria, evidence, autonomy, and stop rules.
- Review Report owns PASS, FAIL, or BLOCKED judgment.
- Gate Result owns deterministic allow, warn, or block decisions.
- Evolution Signal owns raw evidence of a real failure or correction; proposals remain inactive until the user confirms them.

## Runtime Directories

- `.agents/<component>/`: project-local skill source for each 5.0 component.
- `.codex/skills/<component>/`: compatibility mirror of project-local skills.
- `.codex/agents/<component>.yaml`: UI/default invocation metadata copied from each component.
- `.codex/hooks/`: documented hook contracts for session start, post-change, pre-completion, and pre-release checks.
- `.codex/goals/`: generated Goal files.
- `.codex/reviews/`: independent review reports.
- `.codex/gates/`: gate configuration and gate result records.
- `.codex/evolution/signals/`: raw feedback or failure signals.
- `.codex/evolution/proposals/`: evolution proposals awaiting user confirmation.
- `.codex/evolution/accepted/`: accepted governance changes or application notes.

## Completion Gates

Do not declare a development Goal complete unless:

- The final state satisfies the Goal or the blocker is explicitly reported.
- Fresh validation evidence covers the final changed state.
- A new independent review exists when code, config, or controlled documents changed.
- Quality gates allow completion or clearly record a warning/blocking reason.

Do not treat old test output, implementer claims, or chat memory as sufficient evidence.

## Boundaries

- Reviewer does not implement fixes.
- Quality Gates do not perform semantic review or secretly bypass failed Review or Release checks.
- Evolution Manager does not modify formal rules, skills, hooks, or document contracts without user confirmation.
- Goal Creator does not invent product requirements; it references the current facts and records missing facts as assumptions or blockers.
- Dev Builder does not silently change product scope, architecture boundaries, release state, or external side effects.

## Session Start Check

At the start of a session or major task, inspect the minimum relevant project state:

- Whether `Product-Spec.md`, `Design-Brief.md`, `ARCHITECTURE.md`, and `DEV-PLAN.md` exist.
- Whether `.codex/evolution/signals/` or `.codex/evolution/proposals/` contains pending items.
- Whether the current request is planning, implementation, review, release, bug fix, skill creation, or evolution governance.

Use the smallest route that can produce a verifiable next artifact.
