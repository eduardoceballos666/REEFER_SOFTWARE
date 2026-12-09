import pandas as pd
import pytest

from reefer_predict import detect_brand, read_folder, read_log
from reefer_predict.readers import UnsupportedFormatError, merge_logs
from reefer_predict.simulate import load_ground_truth


def test_every_simulated_file_is_read_and_matches_truth(sim_dir):
    gt = load_ground_truth(sim_dir).set_index("container_id")
    logs, errors = read_folder(sim_dir)
    assert errors == []
    assert len(logs) == len(gt)
    for lg in logs:
        row = gt.loc[lg.container_id]
        assert lg.brand == row.brand == detect_brand(lg.source_file)
        for col in ("setpoint", "supply_temp", "return_temp"):
            assert col in lg.readings
        # Fahrenheit files and decimal-comma files must both come back as plain degrees C
        sp = lg.readings["setpoint"].dropna().iloc[0]
        assert sp == pytest.approx(row.setpoint, abs=0.15)
        assert lg.readings["supply_temp"].median() < 40
        assert lg.meta["warnings"] == []


def test_events_are_classified(sim_dir):
    logs, _ = read_folder(sim_dir)
    kinds = set()
    for lg in logs:
        kinds |= set(lg.events["event_type"])
    assert {"defrost_start", "defrost_end", "alarm"} <= kinds
    # alarm clear rows must not be counted as new alarms
    inactive = sum(int((~lg.events["active"]).sum()) for lg in logs)
    assert inactive > 0


def test_dcx_gives_actionable_error(tmp_path):
    f = tmp_path / "trip.dcx"
    f.write_bytes(b"\x00\x01binary")
    with pytest.raises(UnsupportedFormatError, match="Save Report As"):
        read_log(f)


def test_spanish_headers_and_unknown_headers(tmp_path):
    f = tmp_path / "MSKU1234565.csv"
    f.write_text(
        "Fecha;Hora;Consigna;Suministro;Retorno;Ambiente\n"
        "09/12/2026;00:00:00;-18,0;-18,3;-14,9;29,5\n"
        "09/12/2026;01:00:00;-18,0;-18,1;-15,2;30,1\n"
        "09/12/2026;02:00:00;-18,0;-17,9;-15,0;30,6\n",
        encoding="utf-8",
    )
    lg = read_log(f)
    assert lg.container_id == "MSKU1234565"
    assert lg.readings["supply_temp"].iloc[0] == pytest.approx(-18.3)
    assert lg.readings.index[0] == pd.Timestamp("2026-12-09 00:00")

    g = tmp_path / "other.csv"
    g.write_text("Stamp,Clock,Tx,Ty,Tz\n2026-12-09,00:00,-18,-18.2,-15\n2026-12-09,01:00,-18,-18.0,-15.1\n")
    lg2 = read_log(g, header_row=0, column_map={"date": "Stamp", "time": "Clock", "setpoint": "Tx", "supply_temp": "Ty", "return_temp": "Tz"})
    assert list(lg2.readings.columns) == ["setpoint", "supply_temp", "return_temp"]
    assert len(lg2.readings) == 2


def test_day_month_order_is_resolved_from_the_data(tmp_path):
    f = tmp_path / "a.csv"
    # 25/03 can only be day-first; 03/04 must then be 3 April, not 4 March
    f.write_text("Date,Time,SetPt,SRS,RRS\n03/04/2026,00:00,2,2.1,4\n25/03/2026,00:00,2,2.0,4\n")
    lg = read_log(f, brand="carrier")
    assert lg.readings.index.min() == pd.Timestamp("2026-03-25")
    assert lg.readings.index.max() == pd.Timestamp("2026-04-03")


def test_merge_joins_files_of_one_container(sim_dir):
    logs, _ = read_folder(sim_dir)
    a = logs[0]
    half = len(a.readings) // 2
    from reefer_predict.schema import ContainerLog

    p1 = ContainerLog(a.container_id, a.brand, a.readings.iloc[: half + 5], a.events, "p1")
    p2 = ContainerLog(a.container_id, a.brand, a.readings.iloc[half - 5 :], a.events, "p2")
    merged = merge_logs([p1, p2])
    assert len(merged) == 1 and len(merged[0].readings) == len(a.readings)
