# 0010 — The internal repository's CI runs on the bench runner only

**Date:** 2026-12-11 · **Status:** accepted · **Proposed by:** human (Actions minutes), agent (the change) · **Supersedes:** 0004; narrows 0006

## Context
The internal repository is private, so every GitHub-hosted job there uses the account's Actions minutes. After 0004 and 0006, two jobs did: `hygiene.yml` on every push to `main` (about 9 s, billed as a whole minute), and `ci.yml`'s `pull-request` job on any internal pull request. Every other job already ran on the project's own runner, which uses no minutes. The owner's concern is Actions minutes, not how long a check waits on the bench.

## Decision
In the internal repository, `hygiene.yml` and both events of `ci.yml` (push and pull request) run on `[self-hosted, testbench]`. In the public copy nothing changes: hosted runners, which are free for public repositories and keep fork code off the bench PC.

- `hygiene.yml` picks its runner by repository. On the bench it skips `actions/setup-python` (the container's own `python3`) and runs the Makefile's `scrub-check` recipe directly, because the bench container has no `make`.
- `ci.yml`'s `check` job runs for pull requests too in the internal repository; its `pull-request` job runs only outside it.
- The internal repository is private and can't be forked by outsiders. The runner's job-started hook still refuses any job whose code comes from another repository.

## Alternatives considered
- Keep hygiene hosted (0004): independent of the bench runner, but about a minute per push. The owner chose minutes over speed.
- Add `make` to the dev container image: one recipe instead of two, but another image rebuild and container recreation. Possible later; the duplicated line names its source.

## Consequences
- The internal repository uses no Actions minutes.
- Hygiene waits behind a running suite (one job at a time on the bench runner), and doesn't run while the bench PC is off. Hygiene has no `concurrency` group, so it can't cancel a queued `bench` job. CI pull requests use the `bench` group, so one can cancel a pending suite.
- `hygiene.yml` differs from the repo kit's copy (Ext745/project-template); the kit is unchanged.
- First run on the bench: Hygiene 48911412818 at 3ef5ffc (2026-12-12), runner `workbench-7090`: gitleaks 357 commits, no leaks; scrub check and self-test passed.
