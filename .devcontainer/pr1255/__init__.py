"""Upstream PR #1255's PE handler, loaded as an unblob plugin for tests.

FSD §15: L0 foundation this project uses but does not own. The package pe/
is unblob's handlers/executable/pe as #1255 merged it (merge commit
04c6de32), unchanged. Load with `unblob -P /opt/pr1255`.
"""

from unblob.plugins import hookimpl

from .pe.pe import PEHandler


@hookimpl
def unblob_register_handlers():
    return [PEHandler]
