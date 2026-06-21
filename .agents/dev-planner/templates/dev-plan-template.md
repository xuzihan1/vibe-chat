# DEV-PLAN Template

Use this template when generating or updating `DEV-PLAN.md`. Keep the final plan specific to the project; remove guidance text and bracketed example text before saving the output.

```markdown
# Development Plan - [Project Name]

> This file tracks development phases, current status, and remaining work.
> A new dev-builder session should read this file before starting implementation.

## Plan Status

- Current phase: Phase [N]
- Completed phases: [list completed phases or "None"]
- Blockers: [specific blocker or "None"]

## Phase 1: [Phase Name]

**Goal**
- [Outcome this phase must achieve]

**User-visible result**
- [What a user, operator, reviewer, or downstream agent can observe after completion]

**Scope**
- [Concrete delivery item]
- [Concrete delivery item]

**Dependencies**
- [Required previous phase, decision, document, service, or "None"]

**Key areas/files**
- `[path-or-system-area]` - [why it matters]
- `[path-or-system-area]` - [why it matters]

**Acceptance evidence**
- [Build, test, run, screenshot, log, API response, or review evidence required]

**Non-goals**
- [What should not be implemented in this phase]

**Status**
- Not started

---

## Phase 2: [Phase Name]

**Goal**
- [Outcome this phase must achieve]

**User-visible result**
- [Observable result]

**Scope**
- [Concrete delivery item]

**Dependencies**
- Phase 1

**Key areas/files**
- `[path-or-system-area]` - [why it matters]

**Acceptance evidence**
- [Verification evidence]

**Non-goals**
- [Out of scope]

**Status**
- Not started

---

## Requirements Coverage

| Requirement | Covered by Phase | Evidence expected |
|-------------|------------------|-------------------|
| [Requirement] | Phase [N] | [Acceptance evidence] |

## Risk Checks

| Risk | Validate by | Phase | Evidence |
|------|-------------|-------|----------|
| [Risk] | [Smallest useful validation] | Phase [N] | [Expected evidence] |

## Technical Stack

| Layer | Technology | Version / source status | Reason |
|-------|------------|-------------------------|--------|
| [Layer] | [Technology] | [Verified version or "project-defined"] | [Reason] |

## Data Model

| Entity / table / store | First introduced | Purpose |
|------------------------|------------------|---------|
| `[name]` | Phase [N] | [Purpose] |

## Execution Rules

- dev-builder implements one Phase at a time unless the user explicitly changes scope.
- Before implementation, dev-builder reads the current code and updates assumptions from fresh evidence.
- A Phase is complete only when its acceptance evidence has been produced from final code.
- If implementation reveals a planning error, dev-builder records the issue and asks dev-planner to update only affected unfinished phases.
- Completed phases are not rewritten unless the user explicitly approves migration or rework.
```

## Writing Rules

- Replace every bracketed example value before saving `DEV-PLAN.md`.
- Prefer key system areas over invented file paths when no code exists yet.
- Use concrete paths only when they are supported by existing code, framework conventions, or an explicit architecture decision.
- Keep each Phase independently reviewable and runnable.
- Do not include tasks that cannot be observed, tested, or reviewed at the end of the Phase.
