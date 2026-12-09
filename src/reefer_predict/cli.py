"""Línea de comandos / command line: ``reefer-predict simulate | inspect | train | score``.

Idioma por defecto: español. English: ``reefer-predict --lang en ...`` o ``REEFER_LANG=en``.
"""
from __future__ import annotations

import argparse
import json
import os
import sys
from gettext import gettext as _gt
from pathlib import Path

import pandas as pd

from . import i18n
from .features import FeatureConfig
from .i18n import localize_report, localize_summary, t
from .models import ReeferRiskModel
from .pipeline import load_logs, to_csv, train
from .readers import read_folder, read_log


# argparse's own fixed phrases come from the standard library (English); translate the common ones.
_ARGPARSE_ES = {
    "usage: ": "uso: ",
    "positional arguments": "argumentos posicionales",
    "options": "opciones",
    "show this help message and exit": "muestra esta ayuda y termina",
    "the following arguments are required: %s": "se requieren los argumentos: %s",
    "unrecognized arguments: %s": "argumentos no reconocidos: %s",
    "invalid choice: %(value)r (choose from %(choices)s)": "opción no válida: %(value)r (elija entre %(choices)s)",
}


def _argparse_gettext(msg):
    return _ARGPARSE_ES.get(msg, msg) if i18n.get_language() == "es" else _gt(msg)


argparse._ = _argparse_gettext


def _reader_kwargs(a) -> dict:
    kw: dict = {}
    if getattr(a, "brand", None):
        kw["brand"] = a.brand
    if getattr(a, "temp_unit", None):
        kw["temp_unit"] = a.temp_unit
    if getattr(a, "map", None):
        kw["column_map"] = json.loads(Path(a.map).read_text(encoding="utf-8"))
    if getattr(a, "header_row", None) is not None:
        kw["header_row"] = a.header_row
    return kw


def _add_reader_args(p):
    p.add_argument("--brand", choices=["carrier", "starcool", "generic"], help=t("cli.a.brand"))
    p.add_argument("--temp-unit", choices=["C", "F"], help=t("cli.a.unit"))
    p.add_argument("--map", help=t("cli.a.map"))
    p.add_argument("--header-row", type=int, help=t("cli.a.header_row"))


def _skipped(items):
    for what, why in items:
        print(t("cli.skipped", what=what, why=why), file=sys.stderr)


def cmd_simulate(a):
    from .simulate import simulate_dataset

    gt = simulate_dataset(a.out, n_containers=a.n, seed=a.seed, climate=a.climate)
    print(t("cli.sim_done", n=len(gt), out=a.out, climate=a.climate))
    print(gt["fault"].value_counts().to_string())
    return 0


def cmd_inspect(a):
    p = Path(a.path)
    kw = _reader_kwargs(a)
    if p.is_dir():
        logs, errors = read_folder(p, **kw)
    else:
        logs, errors = [read_log(p, **kw)], []
    for lg in logs:
        s = lg.summary()
        print(f"{s['container_id']:<14} {s['brand']:<9} filas={s['rows']:<6} {t('cli.insp_line', m=s['interval_min'])}  "
              f"{s['start']} -> {s['end']}")
        print(t("cli.insp_cols", v=", ".join(s["columns"])))
        print(t("cli.insp_events", v=s["events"] or t("cli.none")))
        for w in s["warnings"]:
            print(t("cli.warning", w=w))
    _skipped(errors)
    return 0 if logs else 1


def cmd_train(a):
    cfg = FeatureConfig(step_minutes=a.step_minutes, tol_chilled_c=a.tol_chilled, tol_frozen_c=a.tol_frozen)
    logs, errors = load_logs(a.logs, **_reader_kwargs(a))
    _skipped(errors)
    print(t("cli.read_n", n=len(logs)))
    model, ferr = train(logs, cfg, seed=a.seed)
    _skipped(ferr)
    model.save(a.out)
    rep = localize_report(model.report_table())
    pd.set_option("display.width", 220)
    print(rep.to_string(index=False))
    if model.skipped:
        print(t("cli.not_trained", d=model.skipped))
    if a.report:
        rep.to_csv(a.report, index=False)
    print(t("cli.model_saved", path=a.out))
    return 0


def cmd_score(a):
    model = ReeferRiskModel.load(a.model)
    logs, errors = load_logs(a.logs, **_reader_kwargs(a))
    _skipped(errors)
    summary, timelines = model.score_logs(logs)
    shown = localize_summary(summary)
    to_csv(shown, a.out)
    if a.timelines:
        d = Path(a.timelines)
        d.mkdir(parents=True, exist_ok=True)
        for cid, tl in timelines.items():
            tl.to_csv(d / f"{cid}_linea_de_tiempo_riesgo.csv")
    pd.set_option("display.width", 220)
    pd.set_option("display.max_colwidth", 90)
    want = [c for c in ("container_id", "brand", "level", "risk_exc_12", "risk_alarm_12", "anomaly", "reasons") if c in summary]
    counts = summary["level"].value_counts() if "level" in summary else {}
    print(t("cli.fleet_header", n_high=int(counts.get("HIGH", 0)), n_med=int(counts.get("MEDIUM", 0)), n_low=int(counts.get("LOW", 0))))
    print(localize_summary(summary[want]).to_string(index=False))
    print(t("cli.report_saved", path=a.out))
    return 0


def build_parser(lang: str | None = None) -> argparse.ArgumentParser:
    if lang:
        i18n.set_language(lang)
    ap = argparse.ArgumentParser(prog="reefer-predict", description=t("cli.desc"))
    ap.add_argument("--lang", choices=list(i18n.LANGS), default=i18n.get_language(), help=t("cli.a.lang"))
    sub = ap.add_subparsers(dest="cmd", required=True)

    s = sub.add_parser("simulate", help=t("cli.h.simulate"))
    s.add_argument("--out", required=True, help=t("cli.a.out_sim"))
    s.add_argument("--n", type=int, default=60, help=t("cli.a.n"))
    s.add_argument("--seed", type=int, default=0, help=t("cli.a.seed"))
    s.add_argument("--climate", choices=["guayaquil", "temperate"], default="guayaquil", help=t("cli.a.climate"))
    s.set_defaults(fn=cmd_simulate)

    i = sub.add_parser("inspect", help=t("cli.h.inspect"))
    i.add_argument("path", help=t("cli.a.path"))
    _add_reader_args(i)
    i.set_defaults(fn=cmd_inspect)

    tr = sub.add_parser("train", help=t("cli.h.train"))
    tr.add_argument("--logs", required=True, help=t("cli.a.logs"))
    tr.add_argument("--out", default="modelo_reefer.joblib", help=t("cli.a.model_out"))
    tr.add_argument("--report", help=t("cli.a.report"))
    tr.add_argument("--step-minutes", type=int, default=60, help=t("cli.a.step"))
    tr.add_argument("--tol-chilled", type=float, default=2.0, help=t("cli.a.tol_chilled"))
    tr.add_argument("--tol-frozen", type=float, default=3.0, help=t("cli.a.tol_frozen"))
    tr.add_argument("--seed", type=int, default=0, help=t("cli.a.seed"))
    _add_reader_args(tr)
    tr.set_defaults(fn=cmd_train)

    c = sub.add_parser("score", help=t("cli.h.score"))
    c.add_argument("--logs", required=True, help=t("cli.a.logs"))
    c.add_argument("--model", required=True, help=t("cli.a.model_in"))
    c.add_argument("--out", default="informe_de_riesgo.csv", help=t("cli.a.report_out"))
    c.add_argument("--timelines", help=t("cli.a.timelines"))
    _add_reader_args(c)
    c.set_defaults(fn=cmd_score)
    return ap


def main(argv=None) -> int:
    argv = list(sys.argv[1:] if argv is None else argv)
    # the language must be known before the help texts are built
    lang = None
    for k, a in enumerate(argv):
        if a == "--lang" and k + 1 < len(argv):
            lang = argv[k + 1]
        elif a.startswith("--lang="):
            lang = a.split("=", 1)[1]
    if lang not in i18n.LANGS:
        lang = os.environ.get("REEFER_LANG", "es").lower()
    i18n.set_language(lang if lang in i18n.LANGS else "es")
    args = build_parser().parse_args(argv)
    return args.fn(args)


if __name__ == "__main__":
    raise SystemExit(main())
