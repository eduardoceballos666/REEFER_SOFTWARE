"""Common data model shared by every reader.

Whatever the brand, a log is turned into two tables:

* ``readings`` - timestamp-indexed numeric sensor values (setpoint, supply/return air, ...)
* ``events``   - discrete things that happened (alarms, defrost start/end, power loss, ...)
"""
from __future__ import annotations

from dataclasses import dataclass, field

import pandas as pd

# Canonical numeric columns a reader may fill. Missing ones are simply absent.
READING_COLUMNS = [
    "setpoint",
    "supply_temp",
    "return_temp",
    "usda1",
    "usda2",
    "usda3",
    "cargo_temp",
    "ambient_temp",
    "humidity",
    "current_a",
    "current_b",
    "current_c",
    "evap_temp",
    "suction_press",
    "discharge_press",
    "freq",
]

# Columns holding a temperature (converted when a log is in Fahrenheit).
TEMP_COLUMNS = [
    "setpoint",
    "supply_temp",
    "return_temp",
    "usda1",
    "usda2",
    "usda3",
    "cargo_temp",
    "ambient_temp",
    "evap_temp",
]

EVENT_COLUMNS = ["ts", "event_type", "code", "text", "severity", "subsystem", "active"]


class EventType:
    ALARM = "alarm"
    DEFROST_START = "defrost_start"
    DEFROST_END = "defrost_end"
    SETPOINT_CHANGE = "setpoint_change"
    POWER_OFF = "power_off"
    POWER_ON = "power_on"
    TRIP_START = "trip_start"
    PRETRIP_START = "pretrip_start"
    PRETRIP_END = "pretrip_end"
    OTHER = "other"


def empty_events() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "ts": pd.Series(dtype="datetime64[ns]"),
            "event_type": pd.Series(dtype="object"),
            "code": pd.Series(dtype="object"),
            "text": pd.Series(dtype="object"),
            "severity": pd.Series(dtype="int64"),
            "subsystem": pd.Series(dtype="object"),
            "active": pd.Series(dtype="bool"),
        }
    )


@dataclass
class ContainerLog:
    """One container's log, in the common schema."""

    container_id: str
    brand: str  # "carrier" | "starcool" | "generic"
    readings: pd.DataFrame  # DatetimeIndex, columns subset of READING_COLUMNS
    events: pd.DataFrame = field(default_factory=empty_events)
    source_file: str = ""
    meta: dict = field(default_factory=dict)

    @property
    def start(self):
        return self.readings.index.min() if len(self.readings) else pd.NaT

    @property
    def end(self):
        return self.readings.index.max() if len(self.readings) else pd.NaT

    def interval_minutes(self) -> float:
        """Median spacing between consecutive readings, in minutes."""
        if len(self.readings) < 2:
            return float("nan")
        d = self.readings.index.to_series().diff().dropna()
        return float(d.median() / pd.Timedelta(minutes=1))

    def summary(self) -> dict:
        ev = self.events
        return {
            "container_id": self.container_id,
            "brand": self.brand,
            "file": self.source_file,
            "rows": int(len(self.readings)),
            "start": self.start,
            "end": self.end,
            "interval_min": round(self.interval_minutes(), 1),
            "columns": [c for c in self.readings.columns if c in READING_COLUMNS],
            "events": ev["event_type"].value_counts().to_dict() if len(ev) else {},
            "warnings": self.meta.get("warnings", []),
        }
