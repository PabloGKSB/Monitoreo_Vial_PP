"""T-11 sensitivity sweep of the V0 detector (threshold x window x signal).

Example (exploration data only, never the reserved campaign route):
    python scripts/sensitivity_sweep.py \
        Data/processed/uploads/Monte_Oscuro-....zip Data/processed/uploads/Las_Mariposas-....zip \
        --annotations outputs/reports/campana_2026_09_25/<run>/annotations.csv \
        --output-dir outputs/reports/sensibilidad \
        --freeze configs/v0_candidata_2026-11-14.json

The decision rule is declared in docs/etapa3/T11_SENSIBILIDAD.md (section 5).
Unmatched detections are reported as unreferenced, never as false positives.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import sys
from dataclasses import replace
from datetime import datetime, timezone
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.config import AnalysisConfig  # noqa: E402
from src.matching import MatchingConfig  # noqa: E402
from src.sensitivity import (TOTAL, DecisionRule, SweepGrid, cross_route_check,  # noqa: E402
                             select_configuration, summarize_sweep, sweep_routes)
from src.sensitivity_plot import render_tradeoff_svg  # noqa: E402

BUDGET_ALTERNATIVES = (4.0, 6.0)


def sha256(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1 << 20), b""):
            digest.update(chunk)
    return digest.hexdigest()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("zips", nargs="+", type=Path)
    parser.add_argument("--annotations", required=True, type=Path)
    parser.add_argument("--route-column", default="route_id")
    parser.add_argument("--label-column", default="event_type")
    parser.add_argument("--labels", nargs="+", default=["BACHE", "CAMINO_MALO"])
    parser.add_argument("--output-dir", type=Path, default=Path("outputs/reports/sensibilidad"))
    parser.add_argument("--freeze", type=Path, help="Write the chosen configuration to this JSON (refuses to overwrite)")
    args = parser.parse_args()

    if args.freeze and args.freeze.exists():
        print(f"{args.freeze} already exists; a frozen configuration is never overwritten.", file=sys.stderr)
        return 2

    grid, rule, matching = SweepGrid(), DecisionRule(), MatchingConfig()
    annotations = pd.read_csv(args.annotations)
    routes = {}
    for zip_path in args.zips:
        route = zip_path.name.split("-")[0]
        routes[route] = (zip_path, annotations[annotations[args.route_column] == route])

    per_route = sweep_routes(routes, grid, AnalysisConfig(), matching,
                             label_column=args.label_column, include_labels=args.labels)
    not_evaluated = per_route[per_route["status"] != "EVALUATED"]
    if not not_evaluated.empty:
        print("[warn] configurations not evaluated:\n" + not_evaluated.drop_duplicates(
            ["route", "signal_component", "window_seconds", "status"]).to_string(index=False), file=sys.stderr)
    summary = summarize_sweep(per_route)
    totals = summary[summary["route"] == TOTAL]
    selection = select_configuration(summary, rule)
    alternatives = {str(b): select_configuration(summary, replace(rule, max_alerts_per_km=b))
                    for b in BUDGET_ALTERNATIVES}
    cross = cross_route_check(per_route, rule)

    out = args.output_dir
    out.mkdir(parents=True, exist_ok=True)
    per_route.to_csv(out / "barrido_conteos.csv", index=False)
    summary.to_csv(out / "barrido_por_recorrido.csv", index=False)
    totals.to_csv(out / "barrido_total.csv", index=False)
    cross.to_csv(out / "control_cruzado.csv", index=False)
    (out / "recall_vs_alertas.svg").write_text(
        render_tradeoff_svg(totals, budget=rule.max_alerts_per_km, baseline=selection["baseline"],
                            chosen=selection["chosen"]), encoding="utf-8")
    inputs = {str(p): sha256(p) for p in [*args.zips, args.annotations]}
    record = {"selection": selection, "budget_alternatives": alternatives, "grid": grid.to_dict(),
              "matching": matching.to_dict(), "labels": args.labels, "inputs_sha256": inputs,
              "data_role": "exploration", "generated_utc": datetime.now(timezone.utc).isoformat()}
    (out / "decision.json").write_text(json.dumps(record, indent=2, ensure_ascii=False), encoding="utf-8")

    if args.freeze:
        chosen = selection["chosen"]
        frozen_config = replace(AnalysisConfig(), detector_threshold=float(chosen["threshold"]),
                                window_seconds=float(chosen["window_seconds"]),
                                signal_component=str(chosen["signal_component"]))
        args.freeze.parent.mkdir(parents=True, exist_ok=True)
        args.freeze.write_text(json.dumps({
            "frozen_on": datetime.now().date().isoformat(),
            "task": "T-11", "protocol": "docs/etapa3/T11_SENSIBILIDAD.md",
            "statement": ("Configuracion elegida con datos de exploracion (Monte Oscuro y Las Mariposas, "
                          "25/09/2026) antes de abrir el recorrido reservado. No modificar: si cambia, "
                          "crear un archivo nuevo con fecha y motivo."),
            "decision": selection["decision"], "gain_matches": selection["gain_matches"],
            "analysis_config": frozen_config.to_dict(), "matching": matching.to_dict(),
            "labels": args.labels, "rule": rule.to_dict(), "grid": grid.to_dict(),
            "exploration_metrics": {"chosen": chosen, "baseline": selection["baseline"]},
            "inputs_sha256": inputs,
        }, indent=2, ensure_ascii=False), encoding="utf-8")

    shown = ["signal_component", "window_seconds", "threshold", "matched", "references", "recall",
             "recall_ci95_low", "recall_ci95_high", "alerts_per_km"]
    print(totals.sort_values(["signal_component", "window_seconds", "threshold"])[shown].round(3).to_string(index=False))
    print(f"\ndecision: {selection['decision']}  gain: {selection['gain_matches']}")
    print("chosen:", {k: selection["chosen"][k] for k in shown})
    for budget, alt in alternatives.items():
        print(f"budget {budget}: {alt['decision']}", {k: alt["chosen"][k] for k in shown[:4]})
    print(cross.round(3).to_string(index=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
