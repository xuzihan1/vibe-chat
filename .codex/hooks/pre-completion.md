# Hook Contract: pre-completion

Purpose: prevent unsupported "done" claims.

## Required Inputs

- Current Goal or equivalent user request.
- Final changed state.
- Fresh validation evidence for the final changed state.
- Independent Review Report when controlled files changed.
- Quality Gate result for completion.

## Block Completion When

- No current Goal or equivalent completion boundary exists.
- Acceptance criteria are not mapped to evidence.
- Validation evidence predates the final change.
- Review is missing after controlled changes.
- Review verdict is `FAIL` or `BLOCKED`.
- Quality Gate result is `block`.
- Unverified items are described as completed.

## Allowed Completion

Completion can be reported only when evidence, review, and gate state support the claim, or when remaining blockers are explicitly reported as blockers.
