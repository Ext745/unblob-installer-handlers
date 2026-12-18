# unblob-installer-handlers

**Maturity:** `experimental` · **Tested on:** Linux x86-64, real vendor files · **Soak time:** 0 h. See [TESTING.md](TESTING.md) and [STATUS.md](STATUS.md)

An [unblob](https://github.com/onekey-sec/unblob) plugin that adds sixteen
handlers: eight for MCU firmware containers and eight for Windows installers.
Install it next to unblob and the handlers are found through unblob's plugin
entry point. unblob carves their chunks and recurses into what they extract,
so there is no separate tool to learn.

| Handler | Format | Output |
|---|---|---|
| `uf2` | UF2 | one `.bin` per family and contiguous address region |
| `ihex` | Intel HEX, also when embedded in binary data | one `.bin` per contiguous address region |
| `dfuse` | ST DfuSe `.dfu` | one `.bin` per target element |
| `mcuboot` | MCUboot images (little-endian) | header, image and TLV area; image metadata in unblob's report |
| `installshield` | InstallShield version 5 `data1.cab` | the cabinet's files (`unshield`) |
| `installshield_set` | a directory holding an InstallShield cabinet set, version 5 or 6 and later | the set's files (`unshield`) |
| `installshield_setup` | the package a single-file InstallShield `setup.exe` carries (`InstallShield` and `ISSetupStream` layouts) | its members (MSI, cabinets, `Setup.ini`, …) de-obfuscated and inflated, unpacked further by unblob |
| `inno` | Inno Setup 5.1.5–7.1 installers | the installer's files (`innoextract`) |
| `setup_factory` | Setup Factory 7–10 installers | the installer's files (`sfextract`) |
| `wix_burn` | WiX Burn bundles | the UX and attached containers as `.cab`, unpacked further by unblob |
| `cyacd` | Cypress `.cyacd` (PSoC 3/4/5LP bootloader) | per flash array, one `.bin` per run of contiguous rows at row number × row length; silicon ID in unblob's report |
| `cyacd2` | Infineon `.cyacd2` (DFU SDK, PSoC 4/6) | one `.bin` per contiguous address range; header values, `@APPINFO` and encryption (`@EIV`, written as stored) in unblob's report |
| `installshield_plain` | a single-file InstallShield `setup.exe` whose files follow the PE image unencrypted (ANSI or UTF-16 "plain" layout, no package header) | each file under its destination name, e.g. `Disk1/data1.hdr`; an InstallShield set among them is unpacked further by `installshield_set` |
| `nsis` | Nullsoft (NSIS) installers | the installer's files (`7z`), after its CRC is checked (a mismatch is reported) |
| `gbl` | Silicon Labs GBL v3 (Gecko Bootloader) | one `.bin` per contiguous address range of the program data; other tags as `tag_0x<id>_<n>.bin`; encrypted images as raw tags |
| `zigbee_ota` | Zigbee OTA upgrade files | one `tag_0x<tag>_<n>.bin` per sub-element, unpacked further by unblob; header fields in unblob's report |

The firmware containers are written without fill bytes: a gap in the address
space is a gap between files, and the base address is in each file name
(`0x10000000.bin`).

## Requirements

- Linux x86-64, CPython 3.11–3.14 (v0.2.2 and earlier also run on 3.10).
- unblob **26.6.4 or later**. Releases are tested with the version in
  [`constraints.txt`](constraints.txt) (26.11.26 from the next release;
  v0.2.2 was tested with 26.6.4); newer unblob releases are tried weekly
  in CI.
- For the installer formats, these tools on `PATH`:

| Command | Needed for | Version |
|---|---|---|
| `unshield` | InstallShield | 1.6.2 |
| `innoextract` | Inno Setup | upstream PR [#210](https://github.com/dscharrer/innoextract/pull/210) at `376a13e7`; the packaged 1.9 fails on Inno Setup 6.4.3 and later |
| `sfextract` | Setup Factory | the fork [`Ext745/sfextract`](https://github.com/Ext745/sfextract) at `33399fae` (Setup Factory 7–10 fixes, offered upstream as [CybercentreCanada/sfextract#12](https://github.com/CybercentreCanada/sfextract/pull/12)) |
| `7z` | NSIS installers (`nsis`); unblob's own CAB handler, for Burn containers | 7-Zip 26.00 (FSD C-04) |

UF2, Intel HEX, DfuSe, MCUboot, Zigbee OTA, GBL, `.cyacd`/`.cyacd2`,
single-file InstallShield setup files and WiX/Burn need no external tool.
[`.devcontainer/Dockerfile`](.devcontainer/Dockerfile) builds all of them.

## Installation

The package is not on PyPI. Install the wheel from a
[GitHub release](https://github.com/Ext745/unblob-installer-handlers/releases)
into the same environment as unblob. It is the exact file the release
workflow ran the journey tests on. For the current release, v0.2.2:

```sh
pip install "https://github.com/Ext745/unblob-installer-handlers/releases/download/v0.2.2/unblob_installer_handlers-0.2.2-py3-none-any.whl#sha256=1bc03bf6e4f9d3fcd12db64d7162c834ec6e4499ab248d324634e4aa1a6ea0d4"
```

pip checks the `#sha256=` value and refuses a file that doesn't match.
Releases from 0.2.1 on also carry the sdist.

To try unreleased changes, install from `main` instead (`pip install
git+https://github.com/Ext745/unblob-installer-handlers`, or `pip install .`
from a checkout); no release run has tested that code.

Check that unblob sees the handlers and their tools:

```sh
unblob --show-external-dependencies
```

## Usage

Run unblob as usual; the handlers have no options of their own:

```sh
unblob -e out/ --report report.json updater.exe
```

## Limitations

- **NSIS** support carries the NSIS code of unblob PR
  [#1255](https://github.com/onekey-sec/unblob/pull/1255) (MIT, ONEKEY GmbH;
  module headers name the commit). 7-Zip does not verify the installer CRC;
  the handler does and reports a mismatch.
- **Single-file InstallShield** (`installshield_setup`) carries the code of
  unblob PR [#1707](https://github.com/onekey-sec/unblob/pull/1707) (MIT,
  ONEKEY GmbH; the module header names the commit). Layout types 5 and
  later are not recognised, and member names that would land outside the
  extraction directory are skipped and reported.
- **unblob's own `pe` handler.** unblob PR
  [#1255](https://github.com/onekey-sec/unblob/pull/1255) was merged on
  2026-12-11, after unblob 26.11.26. In an unblob that contains it, its `pe`
  handler is asked before any plugin, and it claims NSIS installers (and UPX
  packed PEs) first, with the same NSIS code. This package's `nsis` handler
  then finds nothing to do; it is kept for unblob releases without `pe`.
  `pe` leaves Inno Setup, Setup Factory and Burn installers to this package.
- InstallShield version 6 and later is handled only as a set, not as a lone
  `data1.cab` or `data1.hdr`.
- MCUboot signatures are not verified, and encrypted payloads are not
  decrypted.

The full list is in the [user manual](docs/UserDocumentation/User-Manual.md#5-limitations).

## Upstream

This plugin is how these handlers ship, and it works with stock unblob. It
doesn't wait for any of them to be merged into unblob. Three were offered
upstream, and two carry code from unblob pull requests:

| Handler | unblob PR |
|---|---|
| UF2 | offered in [#1687](https://github.com/onekey-sec/unblob/pull/1687), closed unmerged: ships only in this plugin |
| MCUboot | offered in [#1688](https://github.com/onekey-sec/unblob/pull/1688), closed unmerged: ships only in this plugin |
| InstallShield | offered in [#1689](https://github.com/onekey-sec/unblob/pull/1689) |
| Single-file InstallShield (`installshield_setup`) | carries code from [#1707](https://github.com/onekey-sec/unblob/pull/1707) |
| NSIS (`nsis`) | carries code from [#1255](https://github.com/onekey-sec/unblob/pull/1255) |

## Documentation

- [User manual](docs/UserDocumentation/User-Manual.md): installation, the
  output layout per format, limitations, troubleshooting.
- [Decision records](docs/decisions/): why the project is shaped as it is.
- The functional specification (FSD), the test plan, the project plan and the
  method docs are kept in the project's internal repository (not public). Requirement IDs (`FR-…`,
  `NFR-…`, `C-…`) and "FSD §" section numbers in this repo refer to that
  specification.

## Contributing

See [CONTRIBUTING.md](CONTRIBUTING.md), [SECURITY.md](SECURITY.md) for
reporting a vulnerability, and [CHANGELOG.md](CHANGELOG.md) for what each
release changed.

## How this project is built

This project is **AI-led and human-directed**, and every part is labelled honestly as verified, experimental, or abandoned.

- [Development approach](https://github.com/Ext745/.github/blob/main/APPROACH.md)
- [AI usage policy](https://github.com/Ext745/.github/blob/main/AI_POLICY.md)
- [Support](https://github.com/Ext745/.github/blob/main/SUPPORT.md)

## Licence

MIT, see [`LICENSE`](LICENSE). No code is taken from GPL or reciprocal-licence
sources; format facts from documented sources are cited in the modules that
use them.
