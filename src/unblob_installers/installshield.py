"""InstallShield cabinet handler (FSD §6).

Format: as read by unshield (https://github.com/twogood/unshield, MIT): a
common header, a cabinet descriptor with a file table, and file data. The
file handler takes self-contained cabinets of the version 5 layout (header
version 0x01xxxxxx, major 0 or 5). A multi-volume set (data1.hdr and/or
data1.cab ... dataN.cab in one directory) is taken by the directory handler
and given to unshield whole, whatever its version (FR-ISC-04).
"""

import io
import shutil
import struct
from pathlib import Path

from unblob.file_utils import Endian, InvalidInputFormat, SeekError, StructParser
from unblob.models import (
    DirectoryExtractor,
    DirectoryHandler,
    ExtractError,
    Extractor,
    ExtractResult,
    File,
    Glob,
    Handler,
    HandlerDoc,
    HandlerType,
    HexString,
    MultiFile,
    Reference,
    ValidChunk,
)
from unblob.report import ExtractCommandFailedReport, ExtractionProblem, Report

from ._extract import run_tool, scratch_dir

C_DEFINITIONS = r"""
    typedef struct installshield_header {
        char   signature[4];        // "ISc("
        uint32 version;
        uint32 volume_info;
        uint32 descriptor_offset;   // from the cabinet start
        uint32 descriptor_size;
    } installshield_header_t;

    // version 5 layout, right after the common header
    typedef struct installshield_volume_v5 {
        uint32 data_offset;
        uint32 unknown;
        uint32 first_file_index;
        uint32 last_file_index;
        uint32 first_file_offset;
        uint32 first_file_size_expanded;
        uint32 first_file_size_compressed;
        uint32 last_file_offset;
        uint32 last_file_size_expanded;
        uint32 last_file_size_compressed;
    } installshield_volume_v5_t;

    // the fields of the cabinet descriptor this handler reads
    typedef struct installshield_descriptor {
        char   _unused0[0x0C];
        uint32 file_table_offset;   // from the descriptor start
        char   _unused1[0x0C];
        uint32 directory_count;
        char   _unused2[0x08];
        uint32 file_count;
    } installshield_descriptor_t;

    // version 5 file descriptor, at a file table offset
    typedef struct installshield_file_v5 {
        char   _unused0[8];
        uint16 flags;
        uint32 expanded_size;
        uint32 compressed_size;
        char   _unused1[20];
        uint32 data_offset;         // from the cabinet start
    } installshield_file_v5_t;
"""
_parser = StructParser(C_DEFINITIONS)
HEADER_SIZE = 20 + 40  # common header + version 5 volume header
# installshield_file_v5_t as a struct: the file table loop runs once per table
# entry, which a hostile input can make the size of the input / 4; cstruct is
# 25 times slower there (the same trade as _pe_headers, NFR-SEC-06).
_FILE_V5 = struct.Struct("<8xHII20xI")
_OFFSET = struct.Struct("<I")
FILE_INVALID = 0x8
# unshield 1.6.2 (libunshield.c, unshield_get_cab_descriptor) reads 0x3E bytes
# of fields and 71 file-group and 71 component offsets from the descriptor,
# whatever size the header declares (FR-ISC-07). The file table is not bounded
# by the declared size: real cabinets place it beyond. Both defects (FR-ISC-07,
# FR-ISC-09) were found by BookCatKid/unblob#1 (MIT), which uses the same bound.
MIN_DESCRIPTOR_SIZE = 0x3E + 2 * 71 * 4  # 0x276

# "ISc(" and a version unshield reads with the version 5 layout (major 5 or
# less, FR-ISC-06). unshield derives the major from the little-endian version:
# 0x01xxxxxx: bits 12-15 (the high nibble of byte 5) -> 0..5;
# 0x02xxxxxx, 0x04xxxxxx: low 16 bits / 100 -> below 600 (0x258).
PATTERN = HexString(
    """
    49 53 63 28
    ( ?? ( 0? | 1? | 2? | 3? | 4? | 5? ) ?? 01
    | ?? ( 00 | 01 ) ?? ( 02 | 04 )
    | ( 0? | 1? | 2? | 3? | 4? | 50 | 51 | 52 | 53 | 54 | 55 | 56 | 57 ) 02 ?? ( 02 | 04 )
    )
    """
)


def _parse(name: str, file: File, offset: int):
    try:
        file.seek(offset, io.SEEK_SET)
        return _parser.parse(name, file, Endian.LITTLE)
    except (EOFError, SeekError):
        raise InvalidInputFormat(
            "InstallShield structure runs past the end of the data"
        ) from None


def _unpack(layout: struct.Struct, file: File, offset: int) -> tuple:
    if offset < 0 or offset + layout.size > len(file):
        raise InvalidInputFormat(
            "InstallShield structure runs past the end of the data"
        )
    return layout.unpack_from(file, offset)


def _file_table_end(file: File, start: int, descriptor: int) -> int:
    """Furthest data offset + compressed size over the v5 file table."""
    fields = _parse("installshield_descriptor_t", file, descriptor)
    table = descriptor + fields.file_table_offset
    end = 0
    first = fields.directory_count
    if table + 4 * (first + fields.file_count) > len(file):
        raise InvalidInputFormat(
            "InstallShield structure runs past the end of the data"
        )
    for index in range(first, first + fields.file_count):
        (entry,) = _unpack(_OFFSET, file, table + 4 * index)
        flags, _expanded, compressed, data_offset = _unpack(
            _FILE_V5, file, table + entry
        )
        if flags & FILE_INVALID or not data_offset:
            continue
        end = max(end, start + data_offset + compressed)
    return end


def run_unshield(target: Path, outdir: Path) -> None:
    """Extract with unshield into outdir, only if it succeeds.

    Some cabinets need unshield's old-compression mode (-O); unshield's own
    tests mark the Avigo Manager set so. A failed run (a missing volume,
    say) leaves nothing in outdir.
    """
    result = None
    for options in ([], ["-O"]):
        with scratch_dir(outdir) as tmp:
            command = ["unshield", *options, "-d", tmp, "x", str(target)]
            result = run_tool(command)
            if result.returncode == 0:
                for item in Path(tmp).iterdir():
                    shutil.move(item, outdir / item.name)
                return
    assert result is not None
    raise ExtractError(
        ExtractCommandFailedReport(
            command=" ".join(result.args),
            stdout=result.stdout,
            stderr=result.stderr,
            exit_code=result.returncode,
        )
    )


class UnshieldExtractor(Extractor):
    def get_dependencies(self) -> list[str]:
        return ["unshield"]

    def extract(self, inpath: Path, outdir: Path) -> ExtractResult | None:
        # unshield derives sibling volume names from "data1.cab".
        with scratch_dir(outdir) as tmp:
            cab = Path(tmp) / "data1.cab"
            shutil.copyfile(inpath, cab)
            run_unshield(cab, outdir)
        return ExtractResult(reports=[])


class InstallShieldHandler(Handler):
    NAME = "installshield"
    PATTERNS = [PATTERN]
    EXTRACTOR = UnshieldExtractor()
    DOC = HandlerDoc(
        name="InstallShield cabinet",
        description="InstallShield cabinet holding an installer's files, extracted with unshield.",
        handler_type=HandlerType.ARCHIVE,
        vendor="Flexera (InstallShield)",
        references=[
            Reference(title="unshield", url="https://github.com/twogood/unshield"),
            Reference(
                title="InstallScript .cab and .hdr files",
                url="https://docs.revenera.com/installshield/helplibrary/IsCabViewOverview.htm",
            ),
        ],
        limitations=[
            "Only self-contained version 5 cabinets are supported",
        ],
    )

    def calculate_chunk(self, file: File, start_offset: int) -> ValidChunk | None:
        """End offset of the self-contained cabinet (FR-ISC-02).

        The pattern has checked the signature and the version (FR-ISC-06).
        """
        header = _parse("installshield_header_t", file, start_offset)
        if header.descriptor_size == 0:
            raise InvalidInputFormat("continuation volume without a descriptor")
        if header.descriptor_offset < HEADER_SIZE:
            raise InvalidInputFormat("cabinet descriptor overlaps the volume header")
        if header.descriptor_size < MIN_DESCRIPTOR_SIZE:
            raise InvalidInputFormat("cabinet descriptor shorter than unshield reads")
        descriptor = start_offset + header.descriptor_offset
        end = descriptor + header.descriptor_size
        volume = _parse("installshield_volume_v5_t", file, start_offset + 20)
        if volume.last_file_offset:  # a spanned volume records where its data ends
            last = volume.last_file_offset + volume.last_file_size_compressed
            end = max(end, start_offset + last)
        else:
            end = max(end, _file_table_end(file, start_offset, descriptor))
        if end > len(file):
            raise InvalidInputFormat(
                "file data lies beyond the data (a multi-volume set)"
            )
        return ValidChunk(start_offset=start_offset, end_offset=end)


def _volume_number(path: Path) -> int | None:
    """N for dataN.cab (any case), else None."""
    name = path.name.lower()
    if name.startswith("data") and name.endswith(".cab") and name[4:-4].isdigit():
        return int(name[4:-4])
    return None


def _is_cabinet(path: Path) -> bool:
    with path.open("rb") as f:
        return f.read(4) == b"ISc("


def _incomplete_volumes(paths: list[Path]) -> list[Report]:
    """Report each missing or invalid dataN.cab of the set (FR-ISC-09)."""
    volumes = {n: p for p in paths if (n := _volume_number(p)) is not None}
    problems: list[Report] = []
    for n in range(1, max(volumes, default=0) + 1):
        volume = volumes.get(n)
        if volume is None:
            problem = f"InstallShield set has no data{n}.cab volume"
        elif not _is_cabinet(volume):
            problem = f"InstallShield set volume {volume.name} lacks the ISc( signature"
        else:
            continue
        problems.append(
            ExtractionProblem(
                problem=problem,
                resolution="Set not extracted.",
                path=str(volume or f"data{n}.cab"),
            )
        )
    return problems


class UnshieldSetExtractor(DirectoryExtractor):
    def get_dependencies(self) -> list[str]:
        return ["unshield"]

    def extract(self, paths: list[Path], outdir: Path) -> ExtractResult | None:
        problems = _incomplete_volumes(paths)
        if problems:  # FR-ISC-09: reported, nothing extracted
            return ExtractResult(reports=problems)
        # unshield finds the volumes by their lower-case names beside data1.
        with scratch_dir(outdir) as tmp:
            for path in paths:
                shutil.copyfile(path, Path(tmp) / path.name.lower())
            header = Path(tmp) / "data1.hdr"
            run_unshield(header if header.exists() else Path(tmp) / "data1.cab", outdir)
        return ExtractResult(reports=[])


class InstallShieldSetHandler(DirectoryHandler):
    NAME = "installshield_set"
    PATTERN = Glob("[dD][aA][tT][aA]1.[hH][dD][rR]", "[dD][aA][tT][aA]1.[cC][aA][bB]")
    EXTRACTOR = UnshieldSetExtractor()
    DOC = HandlerDoc(
        name="InstallShield multi-volume set",
        description="InstallShield cabinet set: data1.hdr and/or data1.cab ... dataN.cab in one directory, extracted as one set with unshield.",
        handler_type=HandlerType.ARCHIVE,
        vendor="Flexera (InstallShield)",
        references=[
            Reference(title="unshield", url="https://github.com/twogood/unshield"),
        ],
        limitations=[
            "Volumes must be named dataN.cab",
            "A set with a missing volume or a volume without the ISc( signature is reported, not extracted",
        ],
    )

    def calculate_multifile(self, file: Path) -> MultiFile | None:
        siblings = {p.name.lower(): p for p in file.parent.iterdir() if p.is_file()}
        header = siblings.get("data1.hdr")
        if file.name.lower() == "data1.cab" and header is not None:
            return None  # the set starts at data1.hdr
        if not _is_cabinet(file):
            return None
        # FR-ISC-08: every dataN.cab, after a gap or without ISc( too; the
        # extractor reports those instead of extracting (FR-ISC-09).
        volumes = sorted(
            (p for p in siblings.values() if _volume_number(p) is not None),
            key=lambda p: _volume_number(p) or 0,
        )
        if header is None and len(volumes) < 2:
            return None
        paths = ([header] if header is not None else []) + volumes
        return MultiFile(name=file.stem, paths=paths)
