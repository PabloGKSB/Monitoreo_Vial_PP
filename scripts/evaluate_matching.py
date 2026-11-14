"""Evaluate V0 detections against manual annotations with one-to-one matching (T-12).

Example:
    python scripts/evaluate_matching.py \
        Data/processed/uploads/Monte_Oscuro-....zip Data/processed/uploads/Las_Mariposas-....zip \
        --annotations outputs/reports/campana_2026_09_25/<run>/annotations.csv \
        --output-dir outputs/reports/matching

The route key is the part of the ZIP name before the first '-' and must equal the
``route_id`` column of the annotations file. Every metric is exploratory: the marks
are tapped after the impact and the reference is not reviewed over the whole route,
so unmatched detections are reported as UNREFERENCED, never as false positives.
"""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from src.analyzer import TripAnalyzer  # noqa: E402
from src.matching import MatchingConfig, match_events, summarize_groups  # noqa: E402

DEFAULTS = MatchingConfig()


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("zips", nargs="+", type=Path, help="Capture ZIP files to analyze")
    parser.add_argument("--annotations", required=True, type=Path, help="CSV with route_id, event_type, seconds_elapsed")
    parser.add_argument("--route-column", default="route_id")
    parser.add_argument("--label-column", default="event_type")
    parser.add_argument("--labels", nargs="+", default=["BACHE", "CAMINO_MALO"], help="Labels to evaluate")
    parser.add_argument("--min-lag", type=float, default=DEFAULTS.min_lag_s)
    parser.add_argument("--max-lag", type=float, default=DEFAULTS.max_lag_s)
    parser.add_argument("--expected-lag", type=float, default=DEFAULTS.expected_lag_s)
    parser.add_argument("--reference-complete", action="store_true",
                        help="Declare that the whole route was reviewed (enables fp_per_km)")
    parser.add_argument("--output-dir", type=Path, default=Path("outputs/reports/matching"))
    args = parser.parse_args()

    config = MatchingConfig(args.min_lag, args.max_lag, args.expected_lag)
    annotations = pd.read_csv(args.annotations)
    results, distances, pair_tables = {}, {}, []
    for zip_path in args.zips:
        route = zip_path.name.split("-")[0]
        analysis = TripAnalyzer().analyze(zip_path)
        if analysis.summary["detection_status"] != "EVALUATED":
            print(f"[skip] {route}: detection {analysis.summary['detection_status']}", file=sys.stderr)
            continue
        marks = annotations[annotations[args.route_column] == route]
        results[route] = match_events(marks, analysis.events, config,
                                      label_column=args.label_column, include_labels=args.labels)
        distances[route] = float(analysis.summary["distance_km"])
        pair_tables.append(results[route].pairs.assign(route=route))
    if not results:
        print("No route could be evaluated.", file=sys.stderr)
        return 1

    table = summarize_groups(results, distances, reference_complete=args.reference_complete)
    args.output_dir.mkdir(parents=True, exist_ok=True)
    table.to_csv(args.output_dir / "metricas_por_evento.csv", index=False)
    pd.concat(pair_tables).to_csv(args.output_dir / "pares_coincidentes.csv", index=False)
    for route, result in results.items():
        result.references.to_csv(args.output_dir / f"{route}_referencias.csv", index=False)
        result.detections.to_csv(args.output_dir / f"{route}_detecciones.csv", index=False)
    (args.output_dir / "parametros.json").write_text(
        json.dumps({"matching": config.to_dict(), "labels": args.labels,
                    "reference_complete": args.reference_complete}, indent=2), encoding="utf-8")
    shown = ["group", "references", "detections", "matched", "recall", "recall_ci95_low",
             "recall_ci95_high", "precision_lower_bound", "lag_median_s", "alerts_per_km", "unreferenced_per_km"]
    print(table[shown].round(3).to_string(index=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
