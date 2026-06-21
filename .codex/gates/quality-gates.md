# Quality Gates Runtime Contract

Quality Gates make deterministic `allow`, `warn`, or `block` decisions. They do not replace semantic review.

## Gate Set

- `change-requires-review`: controlled code, config, or document changes require a fresh independent review before completion.
- `commit-validation`: commit attempts require the project's declared minimum validation or accepted alternative evidence.
- `goal-completion`: completion requires mapped Goal evidence, current validation, review status, and unresolved-risk disclosure.
- `release-readiness`: release requires user authorization, build/package evidence, privacy/secret audit, smoke test, and rollback notes.
- `evolution-signal`: user corrections, repeated failures, and process defects should be recorded as raw signals.
- `session-evolution-check`: session start should surface pending signals and proposals.
- `skill-prompt-guideline`: new or updated skills must be checked against `all_buiding_plan_5.0/prompt.txt` or its active successor.

## Result Format

Gate results should be stored under `.codex/gates/results/` using this shape:

```markdown
# Gate Result: <event>

Decision: allow | warn | block

## Checks
- <gate> -> <decision> -> <evidence>

## Blocking Reasons
- <failed item, source evidence, unblock condition>

## Next Action
- <component or user action>
```

## Rules

- Same inputs should produce the same decision.
- A failed Review or Release Gate cannot be bypassed by changing wording in the final answer.
- Missing gate infrastructure should be reported as infrastructure blocking or warning, not as success.
- Gates do not modify code, product requirements, reviews, releases, or evolution proposals.
