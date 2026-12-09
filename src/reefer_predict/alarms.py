"""Event and alarm vocabularies for Carrier and StarCool logs.

Carrier: event acronyms come from the DataLINE operating guide (62-10629), Table 6-1.
StarCool: alarm numbers were compiled from a third-party list of Star Cool controller
alarm codes. That list has known inconsistencies, so VERIFY against the official
Star Cool operating and service manual before relying on a specific code. Unknown
codes are never guessed: they are kept with their raw number and a neutral severity.
"""
from __future__ import annotations

import re

from .schema import EventType

# severity: 0 info, 1 warning, 2 alarm, 3 critical (cargo or unit at risk)

# --------------------------------------------------------------------------- Carrier
_CARRIER = {
    "AL": EventType.ALARM,
    "DAL": EventType.ALARM,  # DataCorder alarm
    "RMAL": EventType.ALARM,  # remote evaporator alarm
    "CAAL": EventType.ALARM,  # controlled atmosphere alarm
    "DS": EventType.DEFROST_START,
    "DE": EventType.DEFROST_END,
    "SP": EventType.SETPOINT_CHANGE,
    "RMSP": EventType.SETPOINT_CHANGE,
    "CASP": EventType.SETPOINT_CHANGE,
    "OFF": EventType.POWER_OFF,
    "OFFWB": EventType.POWER_OFF,
    "ON": EventType.POWER_ON,
    "ONWB": EventType.POWER_ON,
    "TS": EventType.TRIP_START,
    "PS": EventType.PRETRIP_START,
    "PE": EventType.PRETRIP_END,
    "CAPS": EventType.PRETRIP_START,
    "CAPE": EventType.PRETRIP_END,
}

# --------------------------------------------------------------------------- StarCool
# code -> (display text, subsystem, severity)
_S = {}


def _add(subsystem: str, severity: int, rows: dict):
    for code, text in rows.items():
        _S[int(code)] = (text, subsystem, severity)


_add("sensor", 2, {
    102: "Tret invalid", 105: "Tsup 1 invalid", 108: "Tsup 2 invalid",
    111: "Tusda 1 out of range", 114: "Tusda 2 out of range", 117: "Tusda 3 out of range",
    120: "Tcargo out of range", 123: "Tevap invalid", 126: "Tsuc invalid", 129: "Tamb invalid",
    148: "Tsup error", 203: "Pdis invalid", 207: "Psuc invalid", 302: "RH invalid",
    303: "AirEx invalid", 730: "RH sensor missing",
})
_add("compressor", 3, {
    306: "HPS switch", 604: "High press trouble", 620: "Cpr start failed",
    845: "Cpr pump down", 840: "Valve leaks", 842: "Expansion valve",
    843: "Economizer valve", 844: "Hot gas valve",
})
_add("compressor", 1, {621: "Cpr restarted"})
_add("fan_heater", 2, {
    400: "Mevap 1 over heat", 401: "Mevap 2 over heat", 402: "Mcond over heat",
    613: "Motor trouble", 631: "Fuse blown", 805: "Idle current",
    810: "Mevap cur LO speed", 811: "Mevap cur HI speed", 812: "Mevap current OFF",
    815: "Mcond cur LO speed", 816: "Mcond cur HI speed", 817: "Mcond current OFF",
    820: "Hevap current ON", 821: "Hevap current OFF",
})
_add("power", 2, {
    415: "Over voltage", 418: "Under voltage", 421: "Over current", 423: "No phase direction",
    424: "Power frequency", 425: "Frequency too high", 429: "U/f ratio", 430: "Cpr connection",
    632: "Phase missing",
})
_add("power", 1, {630: "Manual phase dir"})
_add("power", 3, {910: "Main power failure"})
_add("fc", 3, {
    508: "FC short circuit", 509: "FC 24 V fault", 510: "FC earth fault",
    511: "Compr over current", 513: "Compr overload", 514: "FC voltage low",
    515: "FC voltage high", 516: "FC supply error", 517: "FC over temp", 518: "FC inrush",
    519: "FC internal error", 599: "FC Trip Lock", 612: "FC trouble", 700: "FC missing",
    846: "FC Check",
})
_add("fc", 1, {
    501: "FC local control", 521: "FC high volt", 522: "FC high temp", 523: "FC phase loss",
    524: "FC current limit", 525: "FC overload", 529: "FC setup error", 566: "FC undefined alarm",
})
_add("defrost", 1, {609: "Defrost trouble"})
_add("defrost", 2, {610: "Defrost time exceed", 870: "PTI defrost fault"})
_add("control", 3, {600: "No control sensors", 603: "In range fault", 611: "Too many sensor err"})
_add("control", 2, {
    146: "Check system", 147: "System trouble", 601: "No water cooling",
    607: "AirEx open", 625: "CT outrange",
})
_add("control", 1, {614: "Humidity deactivated"})
_add("internal", 2, {
    800: "Func test failed", 801: "Controller", 980: "Tinternal LO", 981: "Tinternal HI",
    990: "Firmware update fail", 996: "Software CRC error", 997: "Eeprom error",
})
for _c in range(953, 975):
    _S.setdefault(_c, ("Internal voltage ref", "internal", 2))
_add("battery_clock", 1, {
    902: "Battery malfunction", 907: "Real-time error", 908: "Real-time invalid",
    911: "Battery voltage LO", 912: "Battery voltage HI",
})
_add("comm", 1, {710: "Display missing", 720: "Power module missing", 904: "Datalog error", 905: "Database corrupt"})
_add("pti", 2, {850: "PTI test failed", 855: "PTI Tset 5", 860: "PTI Tset 0", 880: "PTI Tset -18"})

STARCOOL_ALARMS = dict(_S)

_INACTIVE_WORDS = re.compile(r"inactive|cleared|reset|acknowledg|deactiv|\bended\b|\brecovered\b", re.I)


def is_inactive_text(text: str) -> bool:
    return bool(text) and bool(_INACTIVE_WORDS.search(text))


def _keyword_type(text: str):
    t = (text or "").lower()
    if not t:
        return None
    if "defrost" in t and "trouble" not in t and "exceed" not in t and "fault" not in t:
        if re.search(r"end|term|stop|finish|off|complete", t):
            return EventType.DEFROST_END
        return EventType.DEFROST_START
    if "setpoint" in t or "set point" in t or "set-point" in t:
        return EventType.SETPOINT_CHANGE
    if "power" in t and re.search(r"loss|fail|off|lost", t):
        return EventType.POWER_OFF
    if "power" in t and re.search(r"\bon\b|restor|regain|back", t):
        return EventType.POWER_ON
    if "trip start" in t:
        return EventType.TRIP_START
    if "pre-trip" in t or "pretrip" in t or "pti" in t:
        if re.search(r"end|term|stop|finish|complete", t):
            return EventType.PRETRIP_END
        return EventType.PRETRIP_START
    return None


def classify_event(brand: str, code: str, text: str = "", row_type: str = ""):
    """Return (event_type, code, text, severity, subsystem) for one raw event row."""
    code = (code or "").strip()
    text = (text or "").strip()
    row_type = (row_type or "").strip().lower()

    # ---- Carrier acronyms, optionally with a trailing number ("AL 17", "AL17", "dAL")
    m = re.fullmatch(r"([A-Za-z_]+?)[\s\-:#]*(\d+)?", code)
    if m:
        acro = re.sub(r"[\s_]", "", m.group(1)).upper()
        num = m.group(2)
        if acro in _CARRIER and (brand != "starcool"):
            etype = _CARRIER[acro]
            sev = 2 if etype == EventType.ALARM else 0
            return etype, (f"{acro}{num}" if num else acro), text, sev, "carrier" if sev else ""

    # ---- StarCool numeric alarm / event ids
    digits = re.fullmatch(r"\D*(\d+)\D*", code)
    if digits:
        num = int(digits.group(1))
        if num in STARCOOL_ALARMS and brand != "carrier":
            disp, subsystem, sev = STARCOOL_ALARMS[num]
            return EventType.ALARM, str(num), text or disp, sev, subsystem
        kw = _keyword_type(text)
        if kw:
            return kw, str(num), text, 0, ""
        if row_type in {"alarm", "warning", "alarm/warning", "fault"}:
            return EventType.ALARM, str(num), text, 2, "unknown"
        return EventType.OTHER, str(num), text, 0, ""

    kw = _keyword_type(f"{code} {text}")
    if kw:
        return kw, code, text, 2 if kw == EventType.ALARM else 0, ""
    if row_type in {"alarm", "warning", "alarm/warning", "fault"}:
        return EventType.ALARM, code, text, 2, "unknown"
    return EventType.OTHER, code, text, 0, ""
