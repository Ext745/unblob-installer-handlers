# Decision Records

One short file per significant decision: `NNNN-short-title.md`, numbered in order. Copy `0000-template.md`.

Write one when:
- the project changes direction
- an unconventional approach is chosen over the obvious one
- an option is rejected that someone (or some agent) might later try to "fix" back

Decisions aren't deleted. If one is reversed, write a new record that supersedes it.

| # | Title | Status | Date |
|---|---|---|---|
| [0001](0001-plugin-not-standalone-tool.md) | Ship as an unblob plugin, not a standalone tool | accepted | 2026-10-24 |
| [0002](0002-no-code-from-uniextract2.md) | No code translated from UniExtract2 | accepted | 2026-10-24 |
| [0003](0003-upstream-after-shipment.md) | Upstream work comes after shipment | accepted | 2026-10-30 |
| [0004](0004-hosted-hygiene-ci.md) | Hosted CI for hygiene checks only | superseded by 0010 | 2026-11-06 |
| [0005](0005-record-significant-decisions.md) | Record significant decisions in `docs/decisions/` | accepted | 2026-11-06 |
| [0006](0006-pull-requests-hosted.md) | Pull requests run on a GitHub-hosted runner | accepted, narrowed by 0010 | 2026-11-25 |
| [0007](0007-public-copy.md) | A public copy with its own history; the internal repository stays private | accepted | 2026-11-25 |
| [0008](0008-unblob-floor-and-tested-version.md) | unblob 26.6.4 or later, one tested version, newest tried weekly | accepted | 2026-11-25 |
| [0009](0009-upstream-review-1689-and-closed-prs.md) | The #1689 review in the plugin's InstallShield handler; UF2 and MCUboot plugin-only | accepted | 2026-12-11 |
| [0010](0010-bench-runner-for-internal-ci.md) | The internal repository's CI runs on the bench runner only | accepted | 2026-12-11 |
| [0011](0011-python-3-11-and-unblob-26-11-26.md) | Python 3.11 to 3.14, tested with unblob 26.11.26 | accepted | 2026-12-18 |
