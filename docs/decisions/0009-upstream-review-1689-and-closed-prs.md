# 0009 — The #1689 review in the plugin's InstallShield handler; UF2 and MCUboot plugin-only

**Date:** 2026-12-11 · **Status:** accepted · **Proposed by:** human (scope), agent (how each comment was applied)

## Context
On 2026-12-11 the unblob maintainer closed #1687 (UF2) and #1688 (MCUboot) unmerged: "already supported on our end", with the plugin route (`unblob --plugins-path`) suggested. The same day, #1689 (InstallShield) got its first code review: 15 inline comments (review 6297609951) and "Your branch is also missing integration tests". The human asked for the review to be applied to this repository's handler, and for the closed formats to be kept here.

## Decision
**UF2 and MCUboot** ship only in this plugin. Intel HEX and DfuSe were never offered (OD-1 was closed by the human on 2026-10-30, FSD 0.17.0). Their requirements don't change.

**#1689 review, applied to `src/unblob_installers/installshield.py`:**
- **C struct definitions:** the common header, the version 5 volume header and the descriptor fields are read with `StructParser` from C definitions.
- **Version in the pattern:** the signature and version 5 check moved into `PATTERNS`, with the redundant signature check removed. The pattern holds exactly the major-version rule of `unshield` 1.6.2. TC-ISC-06 checks it against that rule, over every low 16 bits for prefixes 0–5 and 0xFF, and over every prefix byte.
- **`cabinet_end`:** inlined into `calculate_chunk`.
- **Documentation wording:** "(data1.cab)" dropped from the description, the limitation reworded to "Only self-contained version 5 cabinets are supported", and the non-limitation removed.

**Not applied, with the reason:**
- **The pattern bytes the reviewer suggested** (`49 53 63 28 05 00 00 00`). Real version 5 cabinets carry `0x01000004` (bytes `04 00 00 01`): Baldur's Gate and Avigo Manager, the real-file store. That pattern would claim none of them. The pattern above enforces the same intent.
- **`Command` instead of the custom extractor, and no temporary copy.** `unshield` 1.6.2 refuses a cabinet whose name isn't `<name><N>.cab`-like ("Failed to open 16-5593.installshield", checked in the dev container 2026-12-11). unblob names carved chunks `<start>-<end>.installshield`, so the copy to `data1.cab` is needed. The extractor also retries with `-O`, writes output only when `unshield` succeeds, and keeps scratch files inside the extraction directory (FR-COM-03, FR-COM-06). `Command` does none of these.
- **The file-table loop stays on `struct`.** It mirrors `installshield_file_v5_t`. cstruct took 3.2 µs per entry against 0.13 µs. A hostile input can make the table as long as the input / 4, so cstruct would multiply the scan time by about 25 on input that must not hang (§18). `_pe_headers` makes the same trade (NFR-SEC-06). The loop also no longer unpacks the whole offset table into one tuple.
- **The directory handler stays.** FR-ISC-04, -08 and -09 are Must and Should requirements. A version 6+ set has its file table only in `data1.hdr` (the `.cab` volumes carry a zero-size descriptor), so per-cabinet matching can't extract it.
- **The module docstring stays.** Every module in this package keeps its FSD trace there.

## Alternatives considered
- Reply upstream first and change code only after agreement. Not chosen: the human asked for the code first, with the reply later.
- `Command` with a wrapper script that renames the file. Not chosen: an extra shipped file, and it would still lose the `-O` retry and the output-only-on-success rule.

## Consequences
- Behaviour is meant to be unchanged: the same cabinets are claimed, with the same chunk ends.
- Checked so far: the InstallShield unit, integration and real-file tests, and 5 pattern mutants caught by TC-ISC-06. Still to come: `full.yml` evidence, and the release review addendum for the TC-ISC-06 test change.
- The parsing of hostile input changed, so this needs **SAFETY REVIEW NEEDED** (§18).
- Any upstream reply on #1689 should explain the items not applied. No reply has been drafted.
