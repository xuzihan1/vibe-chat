# ARCHITECTURE.md Format

Use only sections that carry current architectural information, but keep the required headings so downstream tools can find the core contract. Write concrete project facts; do not retain instructional placeholders in the final document.

```markdown
# Architecture: {Project name}

Status: Draft | Confirmed
Based on: Product-Spec.md {version or date}
Last updated: {date}

## Architecture goal and scope

State the system outcome, the current release boundary, and what architecture is intentionally not being designed.

## Context and constraints

| ID | Type | Constraint | Source | Architectural consequence |
|---|---|---|---|---|
| CON-001 | Product / Runtime / Security / Cost | Concrete constraint | Requirement or evidence | Resulting limit |

Separate observed facts, confirmed decisions, assumptions, and open risks.

## System context

List users, this system, external systems, devices, trust zones, and the interactions between them. A Mermaid context diagram may supplement but not replace the text.

## Module map

| ID | Module | Responsibility | Owns | Interface IDs | Depends on | Runtime |
|---|---|---|---|---|---|---|
| MOD-001 | Canonical name | One responsibility | Data or capability | IF-001 | MOD-002 | Runtime name |

Explain why each seam exists. Do not list folders or thin pass-through layers as Modules.

## Dependency rules

State allowed dependency directions, forbidden dependencies, cross-context communication rules, and how cycles are prevented.

## Data ownership

| Data | Source of Truth | Writers | Readers | Copies / projections | Lifecycle and sensitivity |
|---|---|---|---|---|---|
| Canonical data name | MOD-001 / external owner | Named writers | Named readers | Rebuild and invalidation rule | Retention, deletion, privacy |

Call out consistency, transaction, migration, backup, export, and deletion rules only when applicable.

## Critical flows

### FLOW-001 — {Observable outcome}

- Trigger and actor:
- Preconditions:
- Steps and Interface IDs:
- State changes:
- Idempotency, ordering, and concurrency:
- Failure, retry, compensation, or degradation:
- Observable evidence:
- Requirement IDs:

## Interfaces and contracts

### IF-001 — {Provider to consumer capability}

- Provider / consumers:
- Purpose and trigger:
- Input / output:
- Preconditions and invariants:
- Error semantics:
- Validation and trust boundary:
- Idempotency, ordering, and concurrency:
- Performance or capacity contract:
- Compatibility, migration, and deprecation:
- Adapter strategy and test surface:

## Runtime and deployment boundaries

Describe processes, devices, networks, deployment units, configuration ownership, scaling, startup/shutdown, and failure isolation when they materially affect the design.

## Trust, security, and privacy

Identify trust zones, authentication, authorization, least privilege, secrets, untrusted inputs, sensitive data movement, audit needs, retention, deletion, and safe failure behavior.

## Observability and operations

Map critical outcomes and failure modes to logs, metrics, traces, audit events, alerts, runbooks, recovery, and rollback evidence. Omit operational detail that does not affect current architecture.

## Architecture decisions

| Decision | Status | Requirement / constraint | Chosen direction | Alternatives | Consequences | ADR |
|---|---|---|---|---|---|---|
| DEC-001 | Proposed / Confirmed | Source IDs | Direction | Meaningfully different options | Costs and benefits | Link or Not required |

Create an ADR only when the decision is hard to reverse, surprising without context, and the result of a real trade-off.

## Risks and validation

| Risk / assumption | Impact | Evidence now | Minimum validation slice | Pass / fail signal | Owner | Fallback |
|---|---|---|---|---|---|---|
| RISK-001 | Concrete impact | Current evidence | Bounded test | Observable signal | Owner | Direction if false |

## Change impact

For iterations, list changed requirements and affected Module, Interface, flow, data, deployment, migration, test, and ADR areas. Distinguish current state from target state.

## Requirement traceability

| Requirement ID | Module IDs | Flow IDs | Interface / constraint / validation | Coverage note |
|---|---|---|---|---|
| FR-001 | MOD-001 | FLOW-001 | IF-001 | Observable result covered |
```

## ADR contract

Default location: `docs/adr/NNNN-slug.md`. Follow an existing project convention when one exists. Number by scanning the highest current sequence and incrementing it.

Default concise form:

```markdown
# {Short decision title}

{One to three sentences stating the context, chosen direction, and why it wins under the confirmed constraints.}
```

Add status, considered options, or consequences only when they preserve information a future maintainer would otherwise lose. Never delete an accepted historical ADR; supersede it with a new record.

## Status rules

- `Draft`: high-impact decisions or validation remain open. Label each one with impact, owner, and next evidence.
- `Confirmed`: no unresolved item can change Phase ordering, data ownership, public contracts, runtime shape, or the risk strategy.
- Never use unfinished marker tokens, bracketed fill-ins, or vague promises about later error handling.
