# Hook Contract: pre-release

Purpose: prevent accidental or under-validated release.

## Required Inputs

- User release authorization.
- Release scope and target environment.
- Build or package command output.
- Privacy and secret audit notes.
- Smoke test or manual verification path.
- Rollback or recovery plan.
- Quality Gate result for release readiness.

## Block Release When

- User has not explicitly authorized release.
- Build/package verification is missing or failing.
- Secret, token, or private data exposure is unresolved.
- Smoke test is missing without an accepted alternative.
- Rollback path is missing.
- Quality Gate result is `block`.

## Routing

- Build or functionality failures route to `dev-builder` or `bug-fixer`.
- Release audit and packaging route to `release-builder`.
- Missing mechanical evidence routes to `quality-gates`.
- Process defects route to `evolution-manager`.
