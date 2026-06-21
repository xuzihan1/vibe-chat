# Hook Contract: post-change

Purpose: ensure controlled changes get fresh validation and review.

## Controlled Changes

This hook applies after changes to:

- source code
- tests
- build, package, CI, or runtime configuration
- Product Spec, Design Brief, Architecture, DEV-PLAN, Goals, Review Reports, Gate config, or Skill files

## Required Checks

- Identify changed controlled files.
- Identify the current Goal or phase.
- Identify validation commands that cover the changed surface.
- Require a fresh `independent-reviewer` report before completion if implementation, config, or controlled documents changed.

## Gate Interaction

Create or update a quality-gates event under `.codex/gates/results/` when a completion, commit, or release claim is made.

## Output

If review or validation is missing, block completion and route to `dev-builder`, `bug-fixer`, `independent-reviewer`, or `quality-gates` as appropriate.
