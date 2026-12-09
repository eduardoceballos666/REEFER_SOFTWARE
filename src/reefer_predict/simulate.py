"""Simulated reefer trips written in Carrier-style and StarCool-style text exports.

PURPOSE: let you test the whole pipeline before real data is available, and give the
model something to learn from in the demo notebook. It is NOT a substitute for real logs:

* the file layouts below are *assumed* from public documentation (the real column
  layouts are not published), so real exports may differ - the readers accept a
  ``column_map`` for that;
* alarm numbers used for Carrier rows ("AL 003", ...) are invented placeholders;
* the physics is a deliberately simple thermal model with injected faults.

Climate presets:
  guayaquil   hot, humid coastal Ecuador: air ~26-30 C on average plus strong sun load on
              containers waiting in the yard, so units run near capacity for much of the
              day, fail more often and fail faster
  temperate   milder reference climate

Injected fault types (ground truth is written to ``ground_truth.json``):
  comp_degrade  compressor capacity fades over days -> control effort rises, then
                supply/return drift away from setpoint and alarms follow
  fan_degrade   evaporator airflow fades -> return-supply difference widens
  sensor_drift  supply sensor drifts -> unit controls on a wrong reading
  power_loss    unpredictable outages (a "noise" case the model cannot foresee)
"""
from __future__ import annotations

import math
from dataclasses import dataclass, field
from pathlib import Path

import numpy as np
import pandas as pd


def _check_digit(prefix4: str, digits6: str) -> int:
    letters = "ABCDEFGHIJKLMNOPQRSTUVWXYZ"
    values, v = {}, 10
    for ch in letters:
        if v % 11 == 0:
            v += 1
        values[ch] = v
        v += 1
    total = sum(values[c] * (2**i) for i, c in enumerate(prefix4))
    total += sum(int(d) * (2 ** (4 + i)) for i, d in enumerate(digits6))
    return (total % 11) % 10


def make_container_id(rng: np.random.Generator) -> str:
    owner = rng.choice(["MSKU", "TGHU", "CMAU", "HLXU", "MRKU", "SEGU", "TCLU", "FCIU"])
    digits = "".join(str(d) for d in rng.integers(0, 10, size=6))
    return f"{owner}{digits}{_check_digit(owner, digits)}"


@dataclass
class SimTrip:
    container_id: str
    brand: str
    fault: str
    fault_start_h: float | None
    start: pd.Timestamp
    log_step_h: float
    readings: pd.DataFrame
    events: list = field(default_factory=list)  # (ts, kind, code, text, active)
    setpoint: float = 0.0


def _ramp(t, t0, dur):
    return float(np.clip((t - t0) / dur, 0.0, 1.0))


def simulate_trip(
    rng: np.random.Generator,
    brand: str,
    fault: str,
    days: float,
    start: pd.Timestamp,
    log_step_h: float,
    climate: str = "guayaquil",
) -> SimTrip:
    hours = days * 24.0
    dt = 0.1
    n = int(hours / dt)
    set_c = float(rng.choice([-20, -18, -18, -18, -15, 0, 2, 3, 5, 13]))
    frozen = set_c <= -10
    hot = climate == "guayaquil"
    if hot:
        amb_base = rng.uniform(25.5, 29.5)
        amb_amp = rng.uniform(3.0, 5.0)
        solar_peak = rng.uniform(3.0, 8.0)  # extra heat from sun on the container shell (K)
    else:
        amb_base = rng.uniform(16, 33)
        amb_amp = rng.uniform(3, 7)
        solar_peak = rng.uniform(0.0, 3.0)
    slow = 0.0
    tau = rng.uniform(26, 42)
    qmax = rng.uniform(2.6, 3.4)
    dmax = rng.uniform(4.0, 5.5)
    ret_off = rng.uniform(0.3, 0.6)
    resp = 0.0 if frozen else rng.uniform(0.02, 0.07)
    t_box = set_c + (rng.uniform(0, 3) if frozen else rng.uniform(0, 7))
    i0 = rng.uniform(9, 14)
    defrost_every = 12.0 if frozen else (24.0 if rng.random() < 0.5 else None)
    defrost_len = 0.6
    defrost_phase = rng.uniform(0, 8)

    # ---- fault configuration
    t_fault = None
    cf_end, af_end, bias_rate, bias_sign = 1.0, 1.0, 0.0, 1.0
    ramp_dur = 1.0
    if fault == "comp_degrade":
        t_fault = rng.uniform(0.25, 0.55) * hours
        ramp_dur = rng.uniform(48, 120) * (0.7 if hot else 1.0)
        cf_end = rng.uniform(0.22, 0.45) + (0.08 if hot else 0.0)
    elif fault == "fan_degrade":
        t_fault = rng.uniform(0.25, 0.55) * hours
        ramp_dur = rng.uniform(24, 72)
        af_end = rng.uniform(0.35, 0.6)
    elif fault == "sensor_drift":
        t_fault = rng.uniform(0.3, 0.6) * hours
        bias_rate = rng.uniform(0.03, 0.08)  # K per hour
        bias_sign = rng.choice([-1.0, 1.0])
    outages = []
    if fault == "power_loss":
        for _ in range(rng.integers(1, 3)):
            a = rng.uniform(0.2, 0.9) * hours
            outages.append((a, a + rng.uniform(5, 14)))
        t_fault = outages[0][0]
    setpoint_change = None
    if rng.random() < 0.05 and not frozen:
        setpoint_change = (rng.uniform(0.2, 0.5) * hours, set_c + float(rng.choice([-2, 2, 3])))

    u = 0.5
    integ = 0.0
    set_now = set_c
    steps_per_log = max(1, int(round(log_step_h / dt)))

    rows = []
    events: list = []
    ts0 = start
    active = {"inrange": False, "caplimit": False, "sensor": False, "power": False}
    inrange_h = 0.0
    cap_h = 0.0
    prev_def = False
    defrost_end_t = -1.0
    disturb_until = 12.0  # hours of pull-down/loading at trip start

    def stamp(t_h):
        return ts0 + pd.Timedelta(hours=float(t_h))

    for k in range(n):
        t = k * dt
        slow += (-0.02 * slow) * dt + rng.normal(0, 0.15) * math.sqrt(dt)
        hod = (start.hour + start.minute / 60.0 + t) % 24.0
        amb = (
            amb_base
            + amb_amp * math.sin(2 * math.pi * (hod - 9) / 24)
            + solar_peak * max(0.0, math.sin(math.pi * (hod - 6) / 12))
            + slow
        )

        if setpoint_change and t >= setpoint_change[0] and set_now != setpoint_change[1]:
            set_now = setpoint_change[1]
            events.append((stamp(t), "setpoint", "SP", f"Setpoint change to {set_now:.1f}", True))
            disturb_until = t + 12.0

        fr = _ramp(t, t_fault, ramp_dur) if t_fault is not None else 0.0
        cf = 1.0 - (1.0 - cf_end) * fr if fault == "comp_degrade" else 1.0
        af = 1.0 - (1.0 - af_end) * fr if fault == "fan_degrade" else 1.0
        bias = bias_sign * bias_rate * max(0.0, t - t_fault) if (fault == "sensor_drift" and t_fault is not None) else 0.0
        bias = float(np.clip(bias, -4.5, 4.5))

        off = any(a <= t < b for a, b in outages)
        in_def = False
        if defrost_every is not None and not off:
            ph = (t - defrost_phase) % defrost_every
            in_def = t >= defrost_phase and ph < defrost_len

        t_ret_true = t_box + ret_off
        # measured values used by the controller (previous state, small noise)
        ret_meas = t_ret_true + rng.normal(0, 0.1)
        delta_air = dmax * u * cf / max(af, 0.2)
        sup_true = t_ret_true - delta_air
        sup_meas = sup_true + bias + rng.normal(0, 0.1)

        if off or in_def:
            u_target = 0.0
        elif frozen:
            e = ret_meas - set_now
            integ = float(np.clip(integ + 0.30 * e * dt, -0.6, 1.0))
            u_target = float(np.clip(0.5 * e + integ + 0.1, 0.0, 1.0))
        else:
            e = sup_meas - set_now
            integ = float(np.clip(integ + 0.40 * e * dt, -0.6, 1.0))
            u_ff = (ret_meas - set_now) / dmax
            u_target = float(np.clip(u_ff + integ, 0.0, 1.0))
        u += (u_target - u) * min(1.0, dt / 0.15)

        q = qmax * u * cf * (0.5 + 0.5 * af)
        heater = 0.3 if in_def else 0.0
        fan_heat = 0.0 if off else 0.08
        t_box += dt * ((amb - t_box) / tau + resp + fan_heat + heater - q)

        if in_def and not prev_def:
            events.append((stamp(t), "defrost_start", "DS", "Defrost start", True))
        if prev_def and not in_def:
            defrost_end_t = t
            events.append((stamp(t), "defrost_end", "DE", "Defrost end", True))
        prev_def = in_def

        # ---------------- logging
        if k % steps_per_log == 0 and k > 0:
            ret_bump = 3.5 if in_def else (1.5 * math.exp(-(t - defrost_end_t) / 0.7) if defrost_end_t >= 0 else 0.0)
            sup_bump = 1.5 if in_def else 0.0
            t_ret_log = t_ret_true + ret_bump + rng.normal(0, 0.12)
            t_sup_log = sup_true + bias + sup_bump + rng.normal(0, 0.12)
            u_eff = 0.0 if (off or in_def) else u
            row = dict(
                ts=stamp(t),
                setpoint=set_now,
                supply_temp=t_sup_log,
                return_temp=t_ret_log,
                ambient_temp=amb + rng.normal(0, 0.4),
                humidity=np.nan if frozen else 85 + rng.normal(0, 3),
                current_a=(0.1 if off else i0 * (0.30 + 0.70 * u_eff) * (1 - 0.18 * (1 - cf)) + rng.normal(0, 0.15)),
                evap_temp=t_sup_log - 3 - 2 * u_eff + rng.normal(0, 0.2),
                suction_press=1.2 + 0.03 * (t_box + 20) + 1.6 * (1 - cf) * (u_eff > 0.15) - 0.5 * u_eff + rng.normal(0, 0.04),
                discharge_press=11 + 0.22 * (amb - 25) + 0.8 * u_eff - 2.5 * (1 - cf) * u_eff + rng.normal(0, 0.15),
                freq=25 + 65 * u_eff + rng.normal(0, 0.5),
            )
            rows.append(row)

            ctrl = t_ret_log if frozen else t_sup_log
            err = ctrl - set_now
            quiet = (t < disturb_until) or in_def or (t - defrost_end_t < 3.0 and defrost_end_t >= 0) or off
            # in-range alarm
            inrange_h = inrange_h + log_step_h if (abs(err) > 3.0 and not quiet) else 0.0
            if not active["inrange"] and inrange_h >= 3.0:
                active["inrange"] = True
                events.append((stamp(t), "alarm", "inrange", "In range fault", True))
            elif active["inrange"] and abs(err) < 1.5:
                active["inrange"] = False
                events.append((stamp(t), "alarm", "inrange", "In range fault", False))
            # capacity limit warning
            cap_h = cap_h + log_step_h if (u_eff >= 0.95 and not off) else 0.0
            if not active["caplimit"] and cap_h >= 3.0:
                active["caplimit"] = True
                events.append((stamp(t), "alarm", "caplimit", "Capacity limit reached", True))
            elif active["caplimit"] and u_eff < 0.85:
                active["caplimit"] = False
                events.append((stamp(t), "alarm", "caplimit", "Capacity limit reached", False))
            # sensor plausibility alarm
            if not active["sensor"] and abs(bias) > 2.5:
                active["sensor"] = True
                events.append((stamp(t), "alarm", "sensor", "Supply sensor error", True))
            # power
            if off and not active["power"]:
                active["power"] = True
                events.append((stamp(t), "power_off", "OFF", "Power loss", True))
            elif (not off) and active["power"]:
                active["power"] = False
                events.append((stamp(t), "power_on", "ON", "Power on", True))
                disturb_until = t + 6.0

    df = pd.DataFrame(rows).set_index("ts")
    return SimTrip(
        container_id="",
        brand=brand,
        fault=fault,
        fault_start_h=t_fault,
        start=start,
        log_step_h=log_step_h,
        readings=df,
        events=events,
        setpoint=set_c,
    )


# ----------------------------------------------------------------------------- writers
_STAR_CODES = {"inrange": "603", "caplimit": "524", "sensor": "148"}
_CARRIER_CODES = {"inrange": "AL 003", "caplimit": "AL 051", "sensor": "AL 027"}  # placeholders


def _fmt(x, nd=1, decimal_comma=False):
    if x is None or (isinstance(x, float) and np.isnan(x)):
        return ""
    s = f"{x:.{nd}f}"
    return s.replace(".", ",") if decimal_comma else s


def _jitter(ts, rng):
    return ts + pd.Timedelta(minutes=float(rng.uniform(0, 20)))


def write_starcool_csv(trip: SimTrip, path: Path, rng: np.random.Generator, decimal_comma: bool) -> None:
    d = ";"
    hdr = ["Date", "Time", "Type", "EventID", "Text", "Tset", "Tsup1", "Tret", "Tamb", "RH", "Tevap", "Psuc", "Pdis", "FCI", "Freq"]
    lines = [d.join(hdr)]
    recs = []
    for ts, r in trip.readings.iterrows():
        recs.append((ts, 0, [
            "LOG", "", "",
            _fmt(r.setpoint, 1, decimal_comma), _fmt(r.supply_temp, 1, decimal_comma), _fmt(r.return_temp, 1, decimal_comma),
            _fmt(r.ambient_temp, 1, decimal_comma), _fmt(r.humidity, 0, decimal_comma), _fmt(r.evap_temp, 1, decimal_comma),
            _fmt(r.suction_press, 2, decimal_comma), _fmt(r.discharge_press, 1, decimal_comma),
            _fmt(r.current_a, 1, decimal_comma), _fmt(r.freq, 0, decimal_comma),
        ]))
    for ts, kind, code, text, active in trip.events:
        ts = _jitter(ts, rng)
        if kind == "alarm":
            ev_id = _STAR_CODES[code]
            rtype = "ALARM"
            text = text + ("" if active else " inactive")
        elif kind == "defrost_start":
            ev_id, rtype = "1001", "EVENT"
        elif kind == "defrost_end":
            ev_id, rtype = "1002", "EVENT"
        elif kind == "setpoint":
            ev_id, rtype = "1003", "EVENT"
        elif kind == "power_off":
            ev_id, rtype, text = "910", "ALARM", "Main power failure"
        else:
            ev_id, rtype = "1004", "EVENT"
        recs.append((ts, 1, [rtype, ev_id, text] + [""] * 10))
    recs.sort(key=lambda x: (x[0], x[1]))
    for ts, _, cells in recs:
        lines.append(d.join([ts.strftime("%d/%m/%Y"), ts.strftime("%H:%M:%S")] + cells))
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def write_carrier_csv(trip: SimTrip, path: Path, rng: np.random.Generator, fahrenheit: bool) -> None:
    def tc(x):
        if x is None or (isinstance(x, float) and np.isnan(x)):
            return ""
        return f"{(x * 1.8 + 32) if fahrenheit else x:.1f}"

    start, end = trip.readings.index.min(), trip.readings.index.max()
    lines = [
        "DataLINE Raw Data Report (simulated layout)",
        f"Container ID: {trip.container_id}",
        f"Date Range: {start:%m/%d/%Y} - {end:%m/%d/%Y}",
        f"Temperature Units: {'F' if fahrenheit else 'C'}",
        "Controller Serial: SIM0001",
        "",
        "Date,Time,Event,Status,SetPt,SRS,RRS,USDA1,Hum,Amb,PhaseA,Psuc,Pdis",
    ]
    recs = []
    for ts, r in trip.readings.iterrows():
        recs.append((ts, 0, ["", "", tc(r.setpoint), tc(r.supply_temp), tc(r.return_temp), "",
                              "" if np.isnan(r.humidity) else f"{r.humidity:.0f}", tc(r.ambient_temp),
                              f"{r.current_a:.1f}", f"{r.suction_press * 14.5:.0f}", f"{r.discharge_press * 14.5:.0f}"]))
    for ts, kind, code, text, active in trip.events:
        ts = _jitter(ts, rng)
        if kind == "alarm":
            ev, st = _CARRIER_CODES[code], ("ACTIVE" if active else "INACTIVE")
        elif kind == "defrost_start":
            ev, st = "DS", ""
        elif kind == "defrost_end":
            ev, st = "DE", ""
        elif kind == "setpoint":
            ev, st = "SP", ""
        elif kind == "power_off":
            ev, st = "OFF", ""
        else:
            ev, st = "ON", ""
        recs.append((ts, 1, [ev, st] + [""] * 9))
    recs.sort(key=lambda x: (x[0], x[1]))
    for ts, _, cells in recs:
        lines.append(",".join([ts.strftime("%m/%d/%Y"), ts.strftime("%H:%M:%S")] + cells))
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")


def simulate_dataset(
    out_dir,
    n_containers: int = 60,
    days=(12, 28),
    seed: int = 0,
    starcool_share: float = 0.5,
    fault_rate: float | None = None,
    climate: str = "guayaquil",
) -> pd.DataFrame:
    """Write ``n_containers`` simulated trips under ``out_dir/{carrier,starcool}`` and return the ground truth."""
    if fault_rate is None:
        fault_rate = 0.55 if climate == "guayaquil" else 0.5  # hot climates fail more often
    rng = np.random.default_rng(seed)
    out = Path(out_dir)
    (out / "carrier").mkdir(parents=True, exist_ok=True)
    (out / "starcool").mkdir(parents=True, exist_ok=True)
    truth = []
    fault_types = ["comp_degrade", "fan_degrade", "sensor_drift", "power_loss"]
    fault_p = [0.50, 0.25, 0.10, 0.15] if climate == "guayaquil" else [0.45, 0.25, 0.15, 0.15]
    used = set()
    for i in range(n_containers):
        brand = "starcool" if rng.random() < starcool_share else "carrier"
        fault = str(rng.choice(fault_types, p=fault_p)) if rng.random() < fault_rate else "none"
        d = float(rng.uniform(*days))
        start = pd.Timestamp("2026-01-05") + pd.Timedelta(days=float(rng.uniform(0, 240)))
        start = start.floor("h")
        step = float(rng.choice([0.5, 1.0])) if brand == "starcool" else 1.0
        trip = simulate_trip(rng, brand, fault, d, start, step, climate)
        cid = make_container_id(rng)
        while cid in used:
            cid = make_container_id(rng)
        used.add(cid)
        trip.container_id = cid
        if brand == "starcool":
            fname = out / "starcool" / f"{cid}_log.csv"
            write_starcool_csv(trip, fname, rng, decimal_comma=bool(rng.random() < 0.4))
        else:
            fname = out / "carrier" / f"{cid}_dataline_raw.csv"
            write_carrier_csv(trip, fname, rng, fahrenheit=bool(rng.random() < 0.2))
        truth.append(
            dict(
                container_id=cid,
                brand=brand,
                fault=fault,
                fault_start=None if trip.fault_start_h is None else start + pd.Timedelta(hours=trip.fault_start_h),
                trip_start=start,
                trip_days=round(d, 1),
                setpoint=trip.setpoint,
                climate=climate,
                file=str(fname.relative_to(out)),
            )
        )
    gt = pd.DataFrame(truth)
    # .json so that read_folder() (which reads *.csv/*.txt/...) never mistakes it for a log
    gt.to_json(out / "ground_truth.json", orient="records", date_format="iso", indent=1)
    return gt


def load_ground_truth(out_dir) -> pd.DataFrame:
    gt = pd.read_json(Path(out_dir) / "ground_truth.json", orient="records")
    for c in ("fault_start", "trip_start"):
        gt[c] = pd.to_datetime(gt[c])
    return gt
