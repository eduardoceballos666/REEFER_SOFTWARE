"""Readers: turn Carrier / StarCool log exports into ``ContainerLog`` objects."""
from __future__ import annotations

from pathlib import Path

import pandas as pd

from ..i18n import t
from ..schema import ContainerLog
from .tabular import LogFormatError, UnsupportedFormatError, read_tabular, read_text

__all__ = [
    "LogFormatError",
    "UnsupportedFormatError",
    "detect_brand",
    "read_log",
    "read_folder",
    "merge_logs",
]

_CARRIER_HINTS = ["datacorder", "dataline", "dataview", "carrier", "micro-link", "microlink", "srs", "rrs", "setpt", "usda"]
_STAR_HINTS = ["star cool", "starcool", "starview", "tsup", "tret", "tset", "psuc", "pdis", "sccu", "scc6", "eventid"]

def detect_brand(path) -> str:
    """Guess 'carrier', 'starcool' or 'generic' from the file name and its first lines."""
    path = Path(path)
    head = (path.name + "\n" + "\n".join(read_text(path)[:300])).lower()
    c = sum(k in head for k in _CARRIER_HINTS)
    s = sum(k in head for k in _STAR_HINTS)
    if c == s == 0:
        return "generic"
    return "carrier" if c > s else "starcool" if s > c else "generic"


def read_log(path, brand: str | None = None, **kwargs) -> ContainerLog:
    """Read one log file.

    kwargs are passed to :func:`reefer_predict.readers.tabular.read_tabular`
    (container_id, temp_unit, column_map, dayfirst, header_row).
    """
    path = Path(path)
    if path.suffix.lower() == ".dcx":
        raise UnsupportedFormatError(t("err.dcx", name=path.name))
    brand = brand or detect_brand(path)
    return read_tabular(path, brand=brand, **kwargs)


def read_folder(
    folder,
    brand: str | None = None,
    recursive: bool = True,
    patterns=("*.csv", "*.txt", "*.tsv", "*.log", "*.dcx"),
    **kwargs,
) -> tuple[list[ContainerLog], list[tuple[str, str]]]:
    """Read every log in a folder. Returns (logs, errors) - one bad file never stops the rest."""
    folder = Path(folder)
    files: list[Path] = []
    for pat in patterns:
        files += list(folder.rglob(pat) if recursive else folder.glob(pat))
    logs: list[ContainerLog] = []
    errors: list[tuple[str, str]] = []
    for f in sorted(set(files)):
        try:
            logs.append(read_log(f, brand=brand, **kwargs))
        except Exception as exc:  # noqa: BLE001 - report and continue
            errors.append((str(f), f"{type(exc).__name__}: {exc}"))
    return logs, errors


def merge_logs(logs: list[ContainerLog]) -> list[ContainerLog]:
    """Join several files of the same container (e.g. one per download) into one log."""
    groups: dict[str, list[ContainerLog]] = {}
    for lg in logs:
        groups.setdefault(lg.container_id, []).append(lg)
    merged = []
    for cid, grp in groups.items():
        if len(grp) == 1:
            merged.append(grp[0])
            continue
        readings = pd.concat([g.readings for g in grp]).sort_index()
        readings = readings[~readings.index.duplicated(keep="last")]
        events = pd.concat([g.events for g in grp], ignore_index=True)
        events = events.drop_duplicates(["ts", "event_type", "code", "active"]).sort_values("ts").reset_index(drop=True)
        warnings = sum((g.meta.get("warnings", []) for g in grp), [])
        merged.append(
            ContainerLog(
                container_id=cid,
                brand=grp[0].brand,
                readings=readings,
                events=events,
                source_file="; ".join(g.source_file for g in grp),
                meta={"warnings": warnings, "merged_files": len(grp)},
            )
        )
    return merged
