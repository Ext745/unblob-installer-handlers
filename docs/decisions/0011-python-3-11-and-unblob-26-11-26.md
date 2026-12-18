# 0011 — Python 3.11 to 3.14, tested with unblob 26.11.26

**Date:** 2026-12-18 · **Status:** accepted · **Proposed by:** agent, chosen by human

## Context
The weekly `unblob latest` runs were green on unblob 26.11.26 (run 49442307186: pyright clean, unit and integration 368 passed), which is decision 0008's signal to move the tested version. Two things decision 0008 did not foresee:

- unblob 26.11.26 requires Python 3.11 or later. FSD C-02 promised CPython 3.10 to 3.14, and TC-CON-02 proves the lower bound in a 3.10 venv installed with `-c constraints.txt`. With 26.11.26 pinned, that venv can't be built. The weekly job skips TC-CON-02, so its green run did not show this.
- unblob's ruff configuration changed (`target-version` py310 to py311; `ignore-init-module-imports` dropped; an `extend-exclude` for unblob's own generated stubs). FSD C-05 copies unblob's configuration, and TC-CON-05 compares ours against a verbatim copy.

## Decision
- **C-02 becomes CPython 3.11 through 3.14** (FSD 0.30.0). Python 3.10 reached end of life in October 2026, and unblob has dropped it. `requires-python` is `>=3.11`.
- **The tested version moves to 26.11.26**: `constraints.txt`, both `unblob==` pins in `.devcontainer/Dockerfile`, the CHANGELOG. The floor stays `unblob>=26.6.4` (C-01).
- **TC-CON-02's lower half runs on CPython 3.11.17** (python-build-standalone 20261009, sha256 from that release's `SHA256SUMS`), with an offline wheelhouse at `/opt/wheels-py311`. The `python-3.10` capability becomes `python-3.11`.
- **C-05's lint copy follows the tested version**: `tests/data/unblob-26.11.26-lint.toml` replaces the 26.6.4 copy, and `pyproject.toml` takes `target-version = "py311"`. TC-CON-05's allowed differences lose `ignore-init-module-imports`, which unblob dropped too.
- **FR-PKG-01, FR-PKG-03 and FR-COM-06** now name "the tested unblob" instead of 26.6.4, so the next bump needs no edit to them.
- `constraints.txt`'s comment now lists the two checks a bump needs besides green weekly runs: C-02 against the new release's `requires-python`, and C-05's lint copy against its pyproject.

## Alternatives considered
- **Keep 3.10 and test two unblob versions** (26.6.4 under 3.10, 26.11.26 elsewhere). Rejected: it breaks decision 0008's "one tested version", for an interpreter past end of life.
- **Don't bump.** Rejected: users already run the plugin beside 26.11.26, and the tested version would fall further behind with each unblob release.

## Consequences
- v0.2.2 and earlier still declare `>=3.10` and were tested with 26.6.4. README and the user manual say so.
- The dev container image must be rebuilt before `full.yml` can pass: TC-CON-02 needs `/opt/python3.11` and its wheelhouse, and TC-CON-01 needs the tools venv on 26.11.26.
- Tests and `.devcontainer/` changed, so the next TC-CON-12 addendum covers them. No change to `src/`; behaviour on hostile input is unchanged.
- Not tested on hardware.
