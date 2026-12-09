"""Tolerant reader for delimited text logs (CSV / TXT) from reefer retrieval tools.

The public documentation of Carrier DataLINE reports and StarView CSV files does not
spell out every column, so instead of hard-coding one layout this reader:

1. finds the header row by recognising known column names (synonyms below),
2. guesses the delimiter and decimal separator,
3. merges separate Date + Time columns, resolving dd/mm vs mm/dd where it can,
4. splits rows into sensor readings and events,
5. converts Fahrenheit to Celsius when the file says so.

If a real export uses different column names, pass ``column_map`` (canonical name ->
header text) instead of editing code.
"""
from __future__ import annotations

import csv
import re
from pathlib import Path

import numpy as np
import pandas as pd

from ..alarms import classify_event, is_inactive_text
from ..i18n import t
from ..schema import EVENT_COLUMNS, READING_COLUMNS, TEMP_COLUMNS, ContainerLog, empty_events


class LogFormatError(ValueError):
    """The file could not be understood."""


class UnsupportedFormatError(LogFormatError):
    """A known format that this package cannot read directly (e.g. Carrier .dcx)."""


SYNONYMS: dict[str, set[str]] = {
    "date": {"date", "day", "logdate"},
    "time": {"time", "hour", "hhmm", "logtime"},
    "datetime": {"datetime", "timestamp", "datetimestamp", "dateandtime", "ts"},
    "setpoint": {"setpoint", "setpt", "sp", "tset", "set", "settemp", "spt", "tsetpoint", "controlsetpoint"},
    "supply_temp": {
        "supply", "sup", "srs", "sts", "tsup", "tsup1", "supplytemp", "supplyair", "supplyairtemp",
        "supplyrecorder", "supplytemperature", "supplyairsensor", "supplyairtemperature",
    },
    "return_temp": {
        "return", "ret", "rrs", "rts", "tret", "returntemp", "returnair", "returnairtemp",
        "returnrecorder", "returntemperature", "returnairsensor", "returnairtemperature",
    },
    "usda1": {"usda1", "usda1temp", "tusda1", "u1", "usdaprobe1", "probe1"},
    "usda2": {"usda2", "usda2temp", "tusda2", "u2", "usdaprobe2", "probe2"},
    "usda3": {"usda3", "usda3temp", "tusda3", "u3", "usdaprobe3", "probe3"},
    "cargo_temp": {"cargo", "cargoprobe", "tcargo", "cp", "cargotemp", "cargotemperature"},
    "ambient_temp": {"ambient", "amb", "tamb", "ambienttemp", "ambtemp", "ambientair", "ambienttemperature"},
    "humidity": {"humidity", "hum", "rh", "relhumidity", "relativehumidity"},
    "current_a": {
        "currenta", "phasea", "phaseacurrent", "ia", "amps", "current", "curr", "fci", "fccurrent",
        "compcurrent", "compressorcurrent", "currentphasea",
    },
    "current_b": {"currentb", "phaseb", "phasebcurrent", "ib", "currentphaseb"},
    "current_c": {"currentc", "phasec", "phaseccurrent", "ic", "currentphasec"},
    "evap_temp": {"evap", "tevap", "evaptemp", "evaporatortemp", "evaporator", "evaporatortemperature"},
    "suction_press": {"psuc", "suctionpressure", "suctpress", "suction", "pressuresuction", "suctionpress"},
    "discharge_press": {"pdis", "dischargepressure", "dischpress", "discharge", "pressuredischarge", "dischargepress"},
    "freq": {"freq", "frequency", "compfreq", "fcfreq", "compressorfrequency", "hz"},
    "event": {"event", "eventid", "evt", "eventcode", "alarm", "alarmcode", "alarmid", "id", "code"},
    "event_text": {"text", "eventtext", "description", "desc", "message", "displaytext", "alarmtext", "info", "eventdescription"},
    "row_type": {"type", "logtype", "source", "kind", "rowtype", "entry", "recordtype"},
    "event_state": {"state", "status", "active", "alarmstate", "alarmstatus"},
    "container": {"container", "containerid", "containerno", "containernumber", "unitid"},
}

# Spanish header names: a best guess for locally configured exports; use column_map if yours differ.
_ES = {
    "date": {"fecha"},
    "time": {"hora"},
    "datetime": {"fechahora", "fechayhora"},
    "setpoint": {"consigna", "puntoajuste", "temperaturaconsigna", "tconsigna"},
    "supply_temp": {"suministro", "impulsion", "tempsuministro", "tempimpulsion", "aireimpulsion", "airesuministro"},
    "return_temp": {"retorno", "tempretorno", "aireretorno"},
    "ambient_temp": {"ambiente", "tempambiente", "temperaturaambiente"},
    "humidity": {"humedad", "humedadrelativa"},
    "current_a": {"corriente", "corrientea", "amperios"},
    "event": {"evento", "alarma", "codigo", "codigoalarma"},
    "event_text": {"descripcion", "texto", "mensaje"},
    "row_type": {"tipo"},
    "event_state": {"estado"},
    "container": {"contenedor", "numerocontenedor"},
}
for _k, _v in _ES.items():
    SYNONYMS[_k] |= _v

_EMPTY = {"", "-", "--", "---", "----", "nan", "none", "n/a", "na", "null", "0"}
_ISO6346 = re.compile(r"(?<![A-Z0-9])([A-Z]{3}[UJZR])[\s\-]?(\d{6})[\s\-]?(\d)(?![A-Z0-9])")


def read_text(path) -> list[str]:
    raw = Path(path).read_bytes()
    if raw.startswith((b"\xff\xfe", b"\xfe\xff")):
        txt = raw.decode("utf-16")
    else:
        try:
            txt = raw.decode("utf-8-sig")
        except UnicodeDecodeError:
            txt = raw.decode("cp1252", errors="replace")
    return txt.splitlines()


def norm(cell: str) -> str:
    s = re.sub(r"[\(\[\{].*?[\)\]\}]", "", cell or "")
    s = re.sub(r"°\s*[cf]\b|\bdeg\s*[cf]\b", "", s, flags=re.I)
    return re.sub(r"[^a-z0-9]", "", s.lower())


def _split(line: str, delim: str) -> list[str]:
    return next(csv.reader([line], delimiter=delim))


def _lookup(extra: dict[str, set[str]] | None = None) -> dict[str, str]:
    table: dict[str, str] = {}
    syn = {k: set(v) for k, v in SYNONYMS.items()}
    for k, v in (extra or {}).items():
        syn.setdefault(k, set()).update(v)
    for canon, toks in syn.items():
        for t in toks:
            table.setdefault(t, canon)
    return table


def find_header(lines: list[str], lookup: dict[str, str], header_row: int | None = None):
    if header_row is not None:
        line = lines[header_row]
        delim = max((";", ",", "\t", "|"), key=line.count)
        cells = _split(line, delim)
        return header_row, delim, cells, [lookup.get(norm(c)) for c in cells]
    rows = range(min(len(lines), 400))
    for i in rows:
        line = lines[i]
        if not line.strip():
            continue
        for delim in (";", ",", "\t", "|"):
            if delim not in line:
                continue
            cells = _split(line, delim)
            if len(cells) < 3:
                continue
            canon = [lookup.get(norm(c)) for c in cells]
            hits = {c for c in canon if c}
            if hits & {"date", "time", "datetime"} and len(hits) >= 3:
                return i, delim, cells, canon
    raise LogFormatError(t("err.no_header"))


def _is_empty(v) -> bool:
    return str(v).strip().lower() in _EMPTY


def to_numeric(series: pd.Series, decimal_comma: bool) -> pd.Series:
    s = series.astype(str).str.strip()
    s = s.str.replace(r"[^\d,.\-+eE]", "", regex=True)
    s = s.str.replace(",", ".", regex=False) if decimal_comma else s.str.replace(",", "", regex=False)
    return pd.to_numeric(s, errors="coerce")


def parse_timestamps(date_s: pd.Series, time_s: pd.Series | None, dayfirst: bool | None) -> pd.Series:
    d = date_s.astype(str).str.strip()
    if dayfirst is None:
        dayfirst = True
        parts = d.str.extract(r"^(\d{1,2})[/.\-](\d{1,2})[/.\-](\d{2,4})")
        a = pd.to_numeric(parts[0], errors="coerce")
        b = pd.to_numeric(parts[1], errors="coerce")
        if (a > 12).any():
            dayfirst = True
        elif (b > 12).any():
            dayfirst = False
    if time_s is not None:
        d = d + " " + time_s.astype(str).str.strip()
    return pd.to_datetime(d, errors="coerce", dayfirst=dayfirst, format="mixed")


def parse_preamble(lines: list[str], upto: int) -> dict:
    """Pull container id / temperature unit out of the lines above the table."""
    meta: dict = {}
    head = "\n".join(lines[: max(upto, 0)])
    m = _ISO6346.search(head)
    if m:
        meta["container_id"] = "".join(m.groups())
    u = re.search(r"(?:temp(?:erature)?\s*)?units?\s*[:=,;]\s*(?:°|deg(?:rees)?\s*)?\s*(celsius|fahrenheit|c|f)\b", head, re.I)
    if u:
        meta["temp_unit"] = "F" if u.group(1).lower().startswith("f") else "C"
    return meta


def _guess_container_id(meta: dict, path: Path) -> str:
    if meta.get("container_id"):
        return meta["container_id"]
    m = _ISO6346.search(path.stem.upper())
    if m:
        return "".join(m.groups())
    return path.stem


def read_tabular(
    path,
    brand: str = "generic",
    *,
    container_id: str | None = None,
    temp_unit: str = "auto",
    column_map: dict | None = None,
    dayfirst: bool | None = None,
    header_row: int | None = None,
    extra_synonyms: dict[str, set[str]] | None = None,
) -> ContainerLog:
    path = Path(path)
    lines = read_text(path)
    lookup = _lookup(extra_synonyms)
    hdr_i, delim, cells, canon = find_header(lines, lookup, header_row)

    # ---- column mapping (first match wins), with user overrides
    colmap: dict[str, int] = {}
    for idx, c in enumerate(canon):
        if c and c not in colmap:
            colmap[c] = idx
    for key, target in (column_map or {}).items():
        if isinstance(target, int):
            colmap[key] = target
        else:
            hits = [i for i, c in enumerate(cells) if norm(c) == norm(str(target))]
            if not hits:
                raise LogFormatError(t("err.map_missing", target=target, headers=cells))
            colmap[key] = hits[0]

    # ---- body rows
    body = []
    for row in csv.reader(lines[hdr_i + 1 :], delimiter=delim):
        if not row or all(not x.strip() for x in row):
            continue
        row = (row + [""] * len(cells))[: len(cells)]
        body.append(row)
    if not body:
        raise LogFormatError(t("err.no_rows"))
    raw = pd.DataFrame(body, columns=[f"c{i}" for i in range(len(cells))])

    def col(name):
        return raw[f"c{colmap[name]}"] if name in colmap else None

    # ---- timestamps
    if "datetime" in colmap:
        ts = parse_timestamps(col("datetime"), None, dayfirst)
    elif "date" in colmap and "time" in colmap:
        ts = parse_timestamps(col("date"), col("time"), dayfirst)
    elif "date" in colmap:
        ts = parse_timestamps(col("date"), None, dayfirst)
    else:
        raise LogFormatError(t("err.no_date"))
    ok = ts.notna()
    dropped = int((~ok).sum())

    meta = parse_preamble(lines, hdr_i)
    warnings: list[str] = []
    if dropped:
        warnings.append(t("warn.bad_ts", n=dropped))

    # ---- temperature unit
    unit = temp_unit.upper() if temp_unit != "auto" else meta.get("temp_unit")
    if unit is None:
        header_f = any(
            re.search(r"°\s*F|\(\s*F\s*\)|\[\s*F\s*\]|deg\s*F", cells[i], re.I)
            for k, i in colmap.items()
            if k in TEMP_COLUMNS
        )
        unit = "F" if header_f else "C"

    decimal_comma = delim != ","
    readings = pd.DataFrame(index=ts[ok])
    for name in READING_COLUMNS:
        if name in colmap:
            vals = to_numeric(raw[f"c{colmap[name]}"][ok], decimal_comma).to_numpy(dtype=float)
            readings[name] = vals
    if unit == "F":
        for name in TEMP_COLUMNS:
            if name in readings:
                readings[name] = (readings[name] - 32.0) / 1.8
        meta["converted_from_F"] = True

    # ---- events
    ev_rows = []
    ev_cells = col("event")
    txt_cells = col("event_text")
    typ_cells = col("row_type")
    st_cells = col("event_state")
    ev_mask = pd.Series(False, index=raw.index)
    if ev_cells is not None:
        ev_mask = ~ev_cells.map(_is_empty)
    if typ_cells is not None:
        kind = typ_cells.astype(str).str.strip().str.lower()
        ev_mask = ev_mask | kind.isin({"alarm", "warning", "alarm/warning", "event", "fault"})
        # a row explicitly typed as timed sensor data is never an event
        ev_mask = ev_mask & ~kind.isin({"log", "timed", "data", "sensor", "reading", "timed log"})
    ev_mask = ev_mask & ok
    for i in raw.index[ev_mask]:
        code = str(ev_cells[i]).strip() if ev_cells is not None else ""
        code = "" if code.lower() in {"nan", "none"} else code
        text = str(txt_cells[i]).strip() if txt_cells is not None else ""
        rtype = str(typ_cells[i]).strip() if typ_cells is not None else ""
        etype, c2, t2, sev, sub = classify_event(brand, code, text, rtype)
        active = True
        if st_cells is not None:
            s = str(st_cells[i]).strip().lower()
            if s in {"inactive", "cleared", "0", "off", "false", "no", "reset"}:
                active = False
        if is_inactive_text(t2) or is_inactive_text(text):
            active = False
        ev_rows.append((ts[i], etype, c2, t2, sev, sub, active))
    events = pd.DataFrame(ev_rows, columns=EVENT_COLUMNS) if ev_rows else empty_events()
    events = events.sort_values("ts", kind="stable").reset_index(drop=True)

    # ---- keep only rows that really carry sensor values as readings
    sensor_cols = [c for c in ("supply_temp", "return_temp", "setpoint") if c in readings]
    if sensor_cols:
        has_val = readings[sensor_cols].notna().any(axis=1)
        readings = readings[has_val]
    readings = readings[~readings.index.duplicated(keep="last")].sort_index()

    # ---- container id
    cid = container_id
    if cid is None and "container" in colmap:
        vals = raw[f"c{colmap['container']}"][ok].astype(str).str.strip()
        vals = vals[~vals.map(_is_empty)]
        if len(vals):
            cid = vals.mode().iloc[0]
    cid = cid or _guess_container_id(meta, path)

    # ---- sanity warnings
    for name in ("supply_temp", "return_temp"):
        if name in readings and readings[name].notna().any():
            med = readings[name].median()
            if med > 60 or med < -60:
                warnings.append(t("warn.unit", name=name, med=med))
    missing = [c for c in ("setpoint", "supply_temp", "return_temp") if c not in readings]
    if missing:
        warnings.append(t("warn.missing_cols", cols=", ".join(missing)))
    meta["warnings"] = warnings

    return ContainerLog(
        container_id=cid,
        brand=brand,
        readings=readings,
        events=events,
        source_file=str(path),
        meta=meta,
    )
