# Status

> `docs/Functionality/`, `docs/Method/`, `testing/` and `PLAN.md` are kept in the project's internal repository and are not in the public one. References to them here, and FSD section and requirement IDs, point there.

**Updated:** 2026-12-18 · **Maturity:** `experimental` · **Visibility:** internal repo private; public copy `Ext745/unblob-installer-handlers` public since 2026-11-25

## Summary
v0.2.2 is released (2026-12-11, tag on 3f24af8; the `installshield` change from the #1689 review), with sixteen handlers: eight for MCU firmware containers and eight for Windows installers. All 226 planned tests are recorded as passing: full suite 48907916494 at 657baa0 (460 passed, nothing skipped or xfailed), including TC-PE-05/06 (handler order with unblob PR #1255, merged 2026-12-11) and TC-CON-07. Release dry run 48902986711 at 657baa0: 17 journey steps passed on the 0.2.2 wheel. Ready-for-shipment checked by the agent, not independently. Release run 48918826439: verify 17 journey passed on the wheel, then release; copied to the public copy (Latest).

## Verified on real hardware
A host-side plugin, so "real" here means real files on the project's runner. See `TESTING.md`.
- Bench check on v0.2.2 after reinstalling it on the bench PC (2026-12-11): one real file per handler through the installed `unblob` command, 17/17 exit 0 with the chunk from the intended handler; the InstallShield set 51/51 MD5 (`PLAN.md`).
- v0.2.0 release run 45529483286: journey 17 passed on the released wheel.
- Bench check on v0.2.1 after reinstalling it on the bench PC (2026-11-25): one real file per handler through the installed `unblob` command, all exit 0 with the chunk from the intended handler; the InstallShield set 51/51 MD5 (`PLAN.md`).
- Bench check on v0.2.0 after reinstalling it on the bench PC: one real file per new format through the installed `unblob` command, all exit 0 with the chunk from the intended handler (`PLAN.md`).
- Boards prove where the firmware test files came from: RP2040, ESP32-S3 and classic ESP32 on 2026-10-24.

## Implemented, not hardware-tested
- Since v0.2.2 (2026-12-18, decision 0011, FSD 0.30.0): tested unblob 26.6.4 → 26.11.26 and Python 3.10 dropped (C-02 is 3.11–3.14). No `src/` change. Waiting on the `full.yml` run for recorded evidence; the test and `.devcontainer/` changes go into the next TC-CON-12 addendum (human signs). Not bench-checked: the bench PC still runs v0.2.2.

## Known broken / limitations
- The internal releases' sdists, v0.1.0 to v0.2.0, contain the internal records and the two board MACs. They stay internal; the public copy's releases carry only the wheels. Never attach them anywhere public.
- The internal repo runs no hosted CI jobs: Hygiene, CI and pull-request checks all run on the bench runner, so they wait behind a running suite and don't run while the bench PC is off (decision 0010). The public copy runs hosted jobs (free there).
- Upstream PRs are optional (FSD 0.27.0): a handler is offered to unblob only if there is public interest after the repo is public.

## Open questions
- None. (The unblob pin was loosened on 2026-11-25, decision 0008.)

## Next steps
0. **In flight (2026-12-18):** full suite 50361715020 at 9cba9d9 (started 18:33 UTC). If green: record statuses with `plan_status.py --commit 9cba9d9` from its `junit-9cba9d9` artifact, commit, push internal `main`, then `make publish` (human asked for all of it). If red: record nothing, push nothing, report the failures. TC-CON-12 addendum X (9353164, sign-off blank) waits for the human's signature; record TC-CON-12 in the plan only at the next release (human's choice).
1. Watch the weekly `unblob latest` runs. Before the next bump, check C-02 against the new release's `requires-python` and C-05's lint copy against its pyproject (`constraints.txt` comment; decision 0011). Now tested with unblob 26.11.26 (2026-12-18), which doesn't contain #1255.
2. #1689: reply **posted 2026-12-18** (comment 7849327171) with the human's go-ahead; it leaves the door open (update the branch only if the maintainer still wants it upstream, otherwise close the PR). Wait for qkaiser's answer; don't push to the PR branch or close it without the human. Text and evidence: `docs/Method/project/upstream/pr1689-reply-draft.md`.

## Session log
- 2026-12-18: **Tested unblob 26.11.26; Python 3.11–3.14** (change request by the human; FSD 0.30.0, decision 0011). Weekly runs green on 26.11.26 (49442307186: 368 passed), but 26.11.26 requires Python ≥ 3.11 and its ruff target is py311; the human chose to drop 3.10 (end of life) over testing two unblob versions, and kept 3.11 over a 3.14-only floor. Changed: `constraints.txt`, Dockerfile (tools venv and wheelhouse on 26.11.26; CPython 3.11.17 from python-build-standalone 20261009 replaces 3.10.22, sha256 from that release's SHA256SUMS), `requires-python >=3.11`, ruff `target-version` py311, lint copy `tests/data/unblob-26.11.26-lint.toml`, TC-CON-05 allowed differences, TC-CON-02 on 3.11 (renamed `..._3_11_and_3_14`; ci.yml and unblob-latest.yml deselects follow), capability `python-3.11`, FR-PKG-01/03 and FR-COM-06 name the tested unblob, README/manual/CONTRIBUTING/GOAL/TESTING rig row, CHANGELOG. Image rebuilt, container recreated (runner 223 online). Checked locally: plan_audit 0 findings; ruff, format and TC-CON-05 clean. Not tested on hardware. By: agent: Claude Opus 5.5 via Claude Code
- 2026-12-18: **#1689 reply.** Before drafting, re-checked every claim: the six real v5 cabinets all carry `04 00 00 01` (so the suggested `05 00 00 00` pattern matches none); unshield 1.6.2 refuses unblob's `<start>-<end>.installshield` names; Realtek v21 `data1.cab` has descriptor size 0; the PR head ce0723f3's own handlers, run through unblob, claim the forged 101-byte blob (unshield segfaults on it) and leave `data3.cab` of a gapped set without any report; TC-ISC-06/10/12/13 pass on the plugin. The human read and approved the draft (2ddd29b); posted as comment 7849327171. No code or test-plan changes. Not tested on hardware. By: agent: Claude Opus 5.5 via Claude Code
- 2026-12-11 (end of session): **Summary.** Recorded full suites 48898954202 (1732e26) and 48907916494 (657baa0), 226/226. The human signed TC-CON-12 addenda V (incl. the `installshield` SAFETY REVIEW) and W. Dev container image rebuilt. v0.2.2 released (tag 3f24af8, release run 48918826439), copied to the public copy, handed back (harness b70339f), reinstalled and bench-checked 17/17. Internal CI moved to the bench runner (decision 0010; no Actions minutes). `runner-loop.sh` signs the runner off on stop. Public copy synced (b26ebda).
  - **Not independent:** the ready-for-shipment and shipped gate checks for v0.2.2 were done by the agent.
  - **Not verified:** `actionlint` on the changed workflows (not installed; its container run was refused), though both workflows have since run green on the bench. The public copy's hosted "lint + unit tests" at b26ebda was still running at session end.
  - **On hold:** the #1689 reply, by the human's choice.
  - **After that:** `TESTING.md` Sessions rows for v0.2.1 and v0.2.2 (release runs and bench checks; soak log left at 0 h by the human's choice). README install section leads with the v0.2.2 release wheel, hash-checked by pip (`#sha256=`; tried in a throwaway venv: right hash installs, wrong hash refused); `main` stays the development option. Shipped gate row 4: the README install line must name each release's wheel and SHA-256 (update it after every release). Public copy synced to 9611c20.
  - **Next session:** check the public runs at 9611c20; watch the weekly `unblob latest` runs for an unblob release that includes #1255.

  By: agent: Claude Opus 5.5 via Claude Code
- 2026-12-11 (late): **Runner signs off on stop.** `runner-loop.sh`: on SIGTERM it stops `run.sh` gracefully (`RUNNER_MANUALLY_TRAP_SIG=1`, so the listener ends its GitHub session) and removes its registration; at start it deletes any leftover registration under its name; sleeps no longer delay a stop. `compose.yaml`: `stop_grace_period: 90s`. Image rebuilt, container recreated. Observed: recreate from the old script left registration 208, deleted at start (209, no session conflict); `docker compose stop` took 38 s, "Runner removed successfully", 0 runners listed while stopped; start registered 210. `.devcontainer/` is in TC-CON-12's scope: the next release addendum covers it. By: agent: Claude Opus 5.5 via Claude Code
- 2026-12-11 (late): **v0.2.2 handed back.** Harness b70339f pins the 0.2.2 wheel (host tests 1034 passed, ruff clean; pushed). Reinstalled on the bench PC through `firmware-re`'s `comp_install` run as root (no warnings; installed wheel hash = release). Bench check 17/17, Avigo 51/51 MD5; two WARNINGs from unblob's built-in `arc`/`gzip` on false-positive chunks, as in v0.2.1. Shipped gate recorded (agent, not independent). By: agent: Claude Opus 5.5 via Claude Code
- 2026-12-11 (late): **v0.2.2 released.** Tag `v0.2.2` (annotated) on 3f24af8, pushed by the agent on the human's instruction. Release run 48918826439: build, verify (17 journey passed on the wheel from verify-venv, 0 skipped), release, by github-actions[bot]. Release wheel `1bc03bf6…6ea0d4` and sdist `765ab754…a6c71` byte-identical to the run's `dist` artifact; sdist holds no internal path. `make publish-releases`: public `main` 8884f1b, tag and release copied (Latest), wheel downloads anonymously with the same SHA-256; public Hygiene green. Hand-back and bench reinstall not done. Not tested on hardware. By: agent: Claude Opus 5.5 via Claude Code
- 2026-12-11/12 (night, later): **v0.2.2 prepared.**
  - Dev container image rebuilt from the Dockerfile and the container recreated: `/opt/pr1255` at #1255's merge commit now comes from the image; TC-PE-05/06 pass in it (7 cases).
  - Version 0.2.2 (657baa0), CHANGELOG dated, compare links for 0.2.1/0.2.2. TC-CON-12 release addendum W signed by Ext745 at 657baa0 (cb193b7).
  - Full suite 48907916494 at 657baa0 (460 passed) recorded, 226/226; release dry run 48902986711 recorded in `release-verification`. Ready-for-shipment checked by the agent (not independent): rows 1-7, mechanical checks and the judgement check met; gate record in the plan.
  - CI: Hygiene and internal PR checks moved to the bench runner in the internal repository (decision 0010, supersedes 0004), so internal pushes use no Actions minutes; the public copy keeps hosted jobs. First bench run 48911412818 at 3ef5ffc passed (gitleaks 357 commits, no leaks).
  - Runner: after the container was recreated, a queued job sat for 30 min (stale runner session); cancel + re-run fixed it.

  Not tested on hardware (no bench-PC reinstall of 0.2.2). By: agent: Claude Opus 5.5 via Claude Code
- 2026-12-11 (night): **Evidence recorded.**
  - Full suite 48898954202 at 1732e26: 460 passed, 0 skipped/xfailed; plan statuses recorded from its JUnit artifact, now 226/226 successful (TC-PE-05/06, TC-CON-07 newly successful).
  - TC-CON-12 addendum V signed by Ext745 at e789fce (V1-V4 ok); this was also the human's SAFETY REVIEW of the `installshield` change (V1). Recorded in the plan (9a07fcc).
  - Public copy synced with `make publish` at 1732e26 (public `main` ca24f44); needs another `make publish` for this commit.
  - Found: this repo's runner runs inside the dev container, so `full.yml` uses the container's in-place `/opt/pr1255`.

  Not tested on hardware (no bench-PC reinstall). By: agent: Claude Opus 5.5 via Claude Code
- 2026-12-11: **Upstream news.**
  - **Merged:** #1255, on 2026-12-11.
  - **Closed unmerged:** #1687 (UF2) and #1688 (MCUboot), "already supported on our end". These now ship only in this plugin (README, PLAN.md, decision 0009).
  - **#1689 reviewed:** 15 comments, applied to `installshield.py` as decision 0009 lists:
    - C struct definitions with `StructParser`
    - version 5 enforced by the pattern, held to `unshield`'s rule
    - `cabinet_end` inlined
    - description and limitations reworded

    Not applied, each with its reason recorded: `Command`, dropping the temporary copy, the suggested pattern bytes, removing the directory handler.
  - **Tests:** TC-ISC-06 rewritten to check the pattern; 5 pattern mutants caught. ruff and pyright clean. In the dev container, the InstallShield unit, integration and real-file tests passed (121). The full unit + integration result is in the commit message.
  - **Not done:** not a `full.yml` record; plan statuses unchanged. **SAFETY REVIEW NEEDED.**
  - **Not pushed:** held with the earlier commits.

  - **Later the same day:** #1255 step 3 (e789fce, FSD 0.29.0) and TC-CON-12 addendum V prepared (a306b7a, sign-off blank). Harness skills re-synced to harness 6f2c061; `.claude/` isn't tracked. Push and `full.yml` wait on a new `gh` login: the stored token went invalid mid-session.

  Not tested on hardware. By: agent: Claude Opus 5.5 via Claude Code
- 2026-12-04: **#1255 check.** No new comments or reviews since 7169657481. qkaiser rebased the PR onto upstream `main` and force-pushed it at 14:25Z (head `e4e6e147`; commits `bfb256d0` feature + `e4e6e147` hardening, both authored by jcrussell 2026-11-23). The five `pe/*.py` handler files are byte-identical to `849a8b0e`, so the 2026-11-25 re-test still applies. Still open, merge state blocked, no CI on the new head yet. Human decided to hold the unpushed commits until it merges. Nothing re-run; no code or test-plan changes. By: agent: Claude Opus 5.5 via Claude Code
- 2026-11-25 (late): **#1255 upstream response.** qkaiser squashed and reviewed the PR (2026-11-23); jcrussell addressed the review and asked for another look (2026-11-24). Head is now 849a8b0e: `pe` claims only PEs with an NSIS or UPX payload and documents Inno/Burn as not claimed. Re-ran the #1255 tests against 849a8b0e in the dev container (`/opt/pr1255` pin unchanged, temporary pytest override): TC-PE-05 6/6 and TC-PE-06 XPASS(strict), TC-NSIS-01 3/3, TC-PE-01/04, TC-INNO-04, TC-PKG-03/04 pass. UPX untested. Reply draft updated (`docs/Method/project/upstream/pr1255-reply-draft.md`) with simpler wording the human approved; posted as comment 7169657481. Not recorded in the test plan (not a `full.yml` run). By: agent: Claude Opus 5.5 via Claude Code
- 2026-11-25 (end of session):
  - **Allowlist:** also copied to Tvheadend_analog (PR #2, merged f4f7751), the only other public repo with the kit.
  - **Git identity:** the global `user.email` is now the GitHub noreply address. `sendemail.from` and a local `user.email` in hvr1950-fm and asm_unpack keep kernel patches on the real address.
  - **Open, for the human:** Tvheadend_analog's public history still has the personal email on 110 commits. Cleaning it means a history rewrite and force-push of a public repo.

  By: agent: Claude Opus 5.5 via Claude Code
- 2026-11-25: `.prepublish-allow` support ported to the kit template: Ext745/project-template PR #7 (`scrub.py` fingerprints and allowlist with a self-test case, mutation-checked; `prepublish.sh` count; `TEMPLATE_USAGE.md`). Its CI passed, and it was merged as e22476c. The project-specific exclusion of `test_setupfactory_real.py` was not ported. By: agent: Claude Opus 5.5 via Claude Code
- 2026-11-25: private vulnerability reporting enabled on the public repo, as `SECURITY.md` describes. By: agent: Claude Opus 5.5 via Claude Code
- 2026-11-25: v0.2.1 reinstalled on the bench PC through the firmware-re `comp_install`, after commenting out the bench profile's stale 0.1.2 wheel override (`x86/harness.conf`, untracked; backup kept in the session scratchpad). Plugin 0.2.1 with the release wheel's hash, unblob 26.6.4, all 16 handlers and 4 extractors present. Bench check: one real file per handler through the installed `unblob` command, all claimed by the intended handler with no plugin error report. By: agent: Claude Opus 5.5 via Claude Code
- 2026-11-25: v0.2.1 released.
  - **Evidence:** full suite 45611010432 at 87b2c4b (452 passed, 7 xfailed); statuses recorded; review addenda U and F signed by the human; ready-for-shipment checked by the agent (not independently); dry run 45615542502.
  - **Release:** tag on 81c99be, release run 45617195455 (17 journey steps on the wheel). Files byte-identical to the artifact, and the sdist is clean. Copied to the public copy (Latest).
  - **Harness:** pin bumped in cacf278, host tests 1016 passed.

  Not reinstalled on the bench PC. Not tested on hardware. By: agent: Claude Opus 5.5 via Claude Code
- 2026-11-25: unblob pin loosened, by the user (FSD 0.28.0, decision 0008).
  - **Package:** requires `unblob>=26.6.4`. `constraints.txt` pins the tested 26.6.4, used by `ci.yml`, `full.yml`, release verify, `make build` and TC-CON-02.
  - **New `unblob-latest.yml`:** weekly and on demand. Internal: pyright plus the unit and integration tiers on the bench. Public: pyright plus the unit tier, hosted.
  - **TC-CON-01** rewritten (floor, and tested version installed); its status is `not done` until the next `full.yml` run.
  - **First runs, by hand:** internal bench 45608964760 and public hosted 45608968261 both green (tested 26.6.4 = newest 26.6.4). `ci.yml` green in both repos.

  Not tested on hardware. By: agent: Claude Opus 5.5 via Claude Code
- 2026-11-25: the public copy went public, by the human's request.
  - **Ruleset 28071879:** no force-push or deletion on `main`.
  - **Probe PR #1 on the public copy:** Hygiene (45607678851) and the hosted lint, pyright and unit job (45607679102) passed, and the bench job was skipped. Closed, and its branch deleted.

  By: agent: Claude Opus 5.5 via Claude Code
- 2026-11-25: `unblob.log` stripped from the public history (decision 0007); the public copy was force-pushed once, before the flip. Not tested on hardware. By: agent: Claude Opus 5.5 via Claude Code
- 2026-11-25: sanity scan of the public copy (a fresh clone from GitHub).
  - **History:** clean apart from `unblob.log` (tracked until 2026-10-28), a debug log carrying local home-directory paths.
  - **Found and fixed:** every release sdist, v0.1.0 to v0.2.0, packed the internal records and the board MACs. Removed from the public releases (wheels checked clean, so they stay).
  - **Prevention:** `pyproject.toml` excludes the internal paths from the sdist (test build: 189 files, none internal). `export-public.sh --releases` refuses any file holding an internal path or a rewritten string; tested on the old sdist (refused), the wheel and the new sdist (both pass).

  Not tested on hardware. By: agent: Claude Opus 5.5 via Claude Code
- 2026-11-25: follow-ups.
  - **Prepublish allowlist:** `.prepublish-allow` holds 29 reviewed false positives, checked line by line. On the public export, `make prepublish` reports "Ready". The internal repo still flags its 6 real MAC lines, as it should.
  - **Small fixes:** `hygiene.yml` actions pinned by SHA; CONTRIBUTING explains how PRs flow; the public repo has a description and topics.
  - **New Makefile targets:** `make publish` / `publish-releases`.
  - **Host venv:** host `make test` gave ruff, format and pyright clean, pytest 406 passed and 15 failed. Every failure is a missing pinned extractor (`sfextract` fork, `innoextract` PR #210), which exist only in the container and on the runner.
  - **Ruleset:** saved in `tools/public-ruleset.json`; GitHub refuses it until the repo is public.

  `tools/scrub.py` and `tools/prepublish.sh` changed; the allowlist was ported to the kit template in Ext745/project-template PR #7. Not tested on hardware. By: agent: Claude Opus 5.5 via Claude Code
- 2026-11-25: upstream made optional, by the user. FSD 0.27.0: C-07 drops from [Must] to [Should] and is met by a PR link, an unblob version or "not offered"; Phases 5 and 7 are marked optional. GOAL row 5 reworded, and ten PLAN.md PR cells now read "not offered". TC-CON-07 is no longer an xfail: it passes, and fails on an unmarked cell (checked by mutation). Its plan status waits for the next `full.yml` run. The test change goes into the next release review addendum. Not tested on hardware. By: agent: Claude Opus 5.5 via Claude Code
- 2026-11-25: public copy set up (decision 0007). The repo was renamed to `Ext745/unblob-installer-handlers-internal`, and `.devcontainer/.env` `GH_REPO` was changed and the container recreated; the bench runner takes internal jobs (run 45598379977). `Ext745/unblob-installer-handlers` was created private and filled by `tools/export-public.sh --push --releases`, with releases v0.1.0 to v0.2.0 holding the same files (v0.2.0 wheel `c4cdff2f…227fcca4`, the harness's pin). A second export fast-forwarded, so syncs work. Sync after each internal push with `tools/export-public.sh --push`. Not tested on hardware. By: agent: Claude Opus 5.5 via Claude Code
- 2026-11-25: `make prepublish`: gitleaks clean (319 commits). Real personal data: the owner's email in 634 commits and two board MACs in history. Everything else is a reviewed false positive (decision 0007). Chosen by the human: a public copy exported with rewritten history; `docs/Method/`, the FSD, `testing/` and `PLAN.md` stay internal; the full kit is public; hosted CI only there. Added `tools/export-public.sh` (dry run verified: 116 commits, 4 tags, no old email, MACs or internal paths); bench jobs guarded to the internal repo; TC-CON-07/11 skip without `PLAN.md`; public docs no longer link internal files. New tool dependency: git-filter-repo 2.47.0 (export only). Nothing pushed or renamed yet. Not tested on hardware. By: agent: Claude Opus 5.5 via Claude Code
- 2026-11-25: `make test` and `make hil` pass `--basetemp` to pytest, defaulting to `~/.cache/unblob-installer-handlers/pytest` (override with `PYTEST_BASETEMP`), because pytest's temp dirs filled the 3.8 GB `/tmp` tmpfs on this PC. `ci.yml` and `full.yml` call pytest directly and are unchanged. Checked with `tests/integration/test_common.py` (15 passed, nothing written to `/tmp`). By: agent: Claude Opus 5.5 via Claude Code
- 2026-11-25: repo kit landed on `main` as a merge of `repo-kit` (PR #1), so PR #1 closes as merged. Test files reformatted for `ruff format` with each `scrub:allow` kept on the line holding the version string. On this host: scrub, ruff, ruff format and pyright pass. pytest: 388 passed, 32 failed, because the devcontainer-built `.venv` has `/workspaces/...` shebangs (pyright, extractors) that don't resolve here. The runner's CI on `main` is the evidence. Not tested on hardware. By: agent: Claude Opus 5.5 via Claude Code
- 2026-11-25: repo kit ported onto `main` after v0.2.0: conflicts in `ci.yml`, `.gitignore`, `CHANGELOG.md`, `README.md` resolved; STATUS, GOAL, TESTING, AGENTS updated to v0.2.0; decision 0006 added. Not tested on hardware. By: agent: Claude Opus 5.5 via Claude Code
- 2026-11-25: v0.2.0 shipped, sixteen handlers. By: human + agent via Claude Code (from commit trailers)
- 2026-11-18: v0.1.2 shipped (InstallShield fixes). By: human + agent via Claude Code (from commit trailers)
- 2026-11-06: repo kit retrofit: added AGENTS.md, Makefile, tools, hooks, hygiene CI, GOAL, STATUS, TESTING, CHANGELOG, decisions. `tools/` is excluded from ruff and pyright, and added to TC-CON-05's allowed differences; lint rules are unchanged. By: agent: Claude Opus 5.5 via Claude Code
- 2026-10-30: v0.1.1 shipped, from `git log`. By: human + agent via Claude Code (from commit trailers)
