# Evolution Runtime Contract

Evolution captures real failures and user corrections, then turns them into proposals. It is separate from memory and does not modify formal rules without user confirmation.

## Directories

- `signals/`: raw evidence records.
- `proposals/`: deduplicated recommendations awaiting user confirmation.
- `accepted/`: accepted governance changes or notes about where the change was applied.

## Signal Format

Use one Markdown file per signal:

```markdown
# Evolution Signal: <short title>

Date: <YYYY-MM-DD>
Source: user | review | bug-fix | release | gate | other
Component: <suspected owner>

## Context
<what was happening>

## Actual Behavior
<what the system did>

## Expected Behavior
<what should happen next time>

## Evidence
- <file, command, quote, report, or concrete observation>

## Status
raw
```

## Proposal Format

Use one Markdown file per proposal:

```markdown
# Evolution Proposal: <short title>

Status: proposed
Target: skill | hook | quality-gates | document-contracts | main-controller | other

## Signal Evidence
- <signal file or evidence>

## Recommendation
<add, modify, replace, merge, delete, or transfer>

## Validation
<how to know the change worked>

## Rollback
<how to revert if harmful>

## User Decision
pending
```

## Rules

- Do not create proposals from ordinary one-off preferences without failure evidence.
- Do not apply proposals until the user confirms them.
- If evidence is weak, keep the item as a raw signal.
- If proposals conflict, show the conflict and ask for a decision.
