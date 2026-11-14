"""Sensitivity sweep of the V0 detector against manual references (T-11).

The sweep varies the detection threshold, the window length and the signal
component, matches every configuration one-to-one with the manual marks
(:mod:`src.matching`) and applies a decision rule declared before running it
(``docs/etapa3/T11_SENSIBILIDAD.md``, section 5).

Definitions used throughout, with ``R`` = evaluated references, ``D`` =
detections, ``M`` = one-to-one matched pairs and ``km`` = route length::

    recall              = M / R
    alerts_per_km       = D / km
    unreferenced_per_km = (D - M) / km

Unmatched detections are *unreferenced*, never false positives: the reference
was not reviewed over the whole route.
"""

from __future__ import annotations

from dataclasses import dataclass, replace
from pathlib import Path
from typing import Iterable, Mapping, Sequence

import numpy as np
import pandas as pd

from .analyzer import TripAnalyzer
from .config import AnalysisConfig
from .detector import detect_events
from .matching import MatchingConfig, event_metrics, match_events, wilson_interval

KEY = ["signal_component", "window_seconds", "threshold"]
TOTAL = "TOTAL"


@dataclass(frozen=True, slots=True)
class SweepGrid:
    """Configurations to evaluate: every threshold x window x signal."""

    thresholds: tuple[float, ...] = tuple(round(2.5 + 0.25 * i, 2) for i in range(15))
    windows: tuple[float, ...] = (0.25, 0.5, 1.0)
    signals: tuple[str, ...] = ("magnitude", "vertical")

    def __post_init__(self) -> None:
        if not (self.thresholds and self.windows and self.signals):
            raise ValueError("every grid axis needs at least one value")

    @property
    def size(self) -> int:
        return len(self.thresholds) * len(self.windows) * len(self.signals)

    def to_dict(self) -> dict[str, list]:
        return {"thresholds": list(self.thresholds), "windows": list(self.windows),
                "signals": list(self.signals)}


@dataclass(frozen=True, slots=True)
class DecisionRule:
    """Rule declared in T11_SENSIBILIDAD.md before looking at the results."""

    max_alerts_per_km: float = 5.0
    tie_matches: int = 1
    min_gain_matches: int = 3
    baseline_signal: str = "magnitude"
    baseline_window: float = 0.5
    baseline_threshold: float = 3.5

    def to_dict(self) -> dict[str, float | int | str]:
        return {name: getattr(self, name) for name in self.__slots__}


def sweep_thresholds(
    window_features: pd.DataFrame, references: pd.DataFrame, thresholds: Iterable[float],
    config: AnalysisConfig, distance_km: float, matching: MatchingConfig | None = None,
    *, label_column: str = "event_type", include_labels: Sequence[str] | None = ("BACHE", "CAMINO_MALO"),
) -> list[dict[str, object]]:
    """Counts for each threshold on already extracted window features.

    The anomaly score does not depend on the threshold, so the features are
    computed once and :func:`detect_events` is re-run per threshold. This gives
    exactly the events :meth:`TripAnalyzer.analyze` would return.
    """

    rows = []
    for threshold in thresholds:
        events = detect_events(window_features, replace(config, detector_threshold=float(threshold)))
        result = match_events(references, events, matching,
                              label_column=label_column, include_labels=include_labels)
        metrics = event_metrics(result, distance_km=distance_km)
        rows.append({"signal_component": config.signal_component,
                     "window_seconds": config.window_seconds, "threshold": float(threshold),
                     "references": metrics["references"], "detections": metrics["detections"],
                     "matched": metrics["matched"], "distance_km": distance_km,
                     "lag_median_s": metrics["lag_median_s"]})
    return rows


def sweep_routes(
    routes: Mapping[str, tuple[Path, pd.DataFrame]], grid: SweepGrid | None = None,
    base_config: AnalysisConfig | None = None, matching: MatchingConfig | None = None,
    **match_kwargs: object,
) -> pd.DataFrame:
    """One row per route and configuration with references, detections and matches.

    ``routes`` maps a route name to ``(zip_path, references)``. A route whose
    detection is not ``EVALUATED`` for a (signal, window) pair is reported with
    ``status`` set to that state and no counts; it is never silently dropped.
    """

    grid = grid or SweepGrid()
    base_config = base_config or AnalysisConfig()
    rows: list[dict[str, object]] = []
    for route, (zip_path, references) in routes.items():
        for signal in grid.signals:
            for window in grid.windows:
                config = replace(base_config, signal_component=signal, window_seconds=float(window))
                analysis = TripAnalyzer(config).analyze(zip_path)
                status = str(analysis.summary["detection_status"])
                if status != "EVALUATED":
                    rows += [{"route": route, "signal_component": signal, "window_seconds": float(window),
                              "threshold": float(t), "status": status} for t in grid.thresholds]
                    continue
                found = sweep_thresholds(analysis.window_features, references, grid.thresholds,
                                         config, float(analysis.summary["distance_km"]), matching,
                                         **match_kwargs)
                rows += [{"route": route, **row, "status": status} for row in found]
    return pd.DataFrame(rows)


def _rates(references: int, detections: int, matched: int, km: float) -> dict[str, float | None]:
    low, high = wilson_interval(matched, references)
    return {"recall": matched / references if references else None,
            "recall_ci95_low": low, "recall_ci95_high": high,
            "alerts_per_km": detections / km if km > 0 else None,
            "unreferenced_per_km": (detections - matched) / km if km > 0 else None}


def summarize_sweep(per_route: pd.DataFrame, routes: Sequence[str] | None = None) -> pd.DataFrame:
    """Metrics per route and a pooled ``TOTAL`` per configuration.

    The pooled row sums references, detections, matches and kilometres (it is
    not an average of per-route rates). Configurations where any requested
    route was not evaluated get no ``TOTAL`` row.
    """

    data = per_route if routes is None else per_route[per_route["route"].isin(routes)]
    data = data[data["status"] == "EVALUATED"]
    wanted = set(routes) if routes is not None else set(per_route["route"])
    rows = []
    for key, group in data.groupby(KEY, sort=True):
        for _, row in group.iterrows():
            rows.append({**dict(zip(KEY, key)), "route": row["route"],
                         **{c: int(row[c]) for c in ("references", "detections", "matched")},
                         "distance_km": float(row["distance_km"]),
                         **_rates(int(row["references"]), int(row["detections"]),
                                  int(row["matched"]), float(row["distance_km"]))})
        if set(group["route"]) == wanted:
            counts = {c: int(group[c].sum()) for c in ("references", "detections", "matched")}
            km = float(group["distance_km"].sum())
            rows.append({**dict(zip(KEY, key)), "route": TOTAL, **counts, "distance_km": km,
                         **_rates(counts["references"], counts["detections"], counts["matched"], km)})
    columns = KEY + ["route", "references", "detections", "matched", "distance_km", "recall",
                     "recall_ci95_low", "recall_ci95_high", "alerts_per_km", "unreferenced_per_km"]
    return pd.DataFrame(rows, columns=columns)


def _factors_changed(row: pd.Series, rule: DecisionRule) -> int:
    return int(row["signal_component"] != rule.baseline_signal) + int(
        not np.isclose(row["window_seconds"], rule.baseline_window))


def _row(table: pd.DataFrame, signal: str, window: float, threshold: float, route: str) -> pd.Series | None:
    found = table[(table["signal_component"] == signal) & np.isclose(table["window_seconds"], window)
                  & np.isclose(table["threshold"], threshold) & (table["route"] == route)]
    return None if found.empty else found.iloc[0]


def select_configuration(summary: pd.DataFrame, rule: DecisionRule | None = None) -> dict[str, object]:
    """Apply the declared decision rule to a :func:`summarize_sweep` table.

    1. Keep configurations with pooled ``alerts_per_km <= max_alerts_per_km``.
    2. Highest pooled matches; configurations within ``tie_matches`` of the best
       are ordered by fewer alerts/km, fewer factors changed from the baseline,
       then higher threshold.
    3. Consistency: no route may have fewer matches than the baseline there;
       otherwise try the next configuration in that order.
    4. If the candidate gains fewer than ``min_gain_matches`` over the baseline,
       keep the baseline.
    """

    rule = rule or DecisionRule()
    totals = summary[summary["route"] == TOTAL].copy()
    routes = sorted(set(summary["route"]) - {TOTAL})
    baseline = _row(summary, rule.baseline_signal, rule.baseline_window, rule.baseline_threshold, TOTAL)
    if baseline is None:
        raise ValueError("the baseline configuration is not in the sweep")
    base_by_route = {r: _row(summary, rule.baseline_signal, rule.baseline_window,
                             rule.baseline_threshold, r) for r in routes}

    def consistent(row: pd.Series) -> bool:
        for route in routes:
            current = _row(summary, row["signal_component"], row["window_seconds"], row["threshold"], route)
            base = base_by_route[route]
            if current is None or base is None or current["matched"] < base["matched"]:
                return False
        return True

    remaining = totals[totals["alerts_per_km"] <= rule.max_alerts_per_km].copy()
    remaining["factors_changed"] = remaining.apply(_factors_changed, axis=1, rule=rule)
    candidate, rejected = None, []
    while candidate is None and not remaining.empty:
        best = remaining["matched"].max()
        tied = remaining[remaining["matched"] >= best - rule.tie_matches]
        tied = tied.sort_values(["alerts_per_km", "factors_changed", "threshold"],
                                ascending=[True, True, False])
        for _, row in tied.iterrows():
            if consistent(row):
                candidate = row
                break
            rejected.append(dict(row[KEY]))
        remaining = remaining.drop(tied.index)

    gain = int(candidate["matched"] - baseline["matched"]) if candidate is not None else None
    if candidate is None:
        decision, chosen = "keep_baseline_no_candidate", baseline
    elif gain < rule.min_gain_matches:
        decision, chosen = "keep_baseline_gain_below_minimum", baseline
    else:
        decision, chosen = "change_to_candidate", candidate
    as_dict = lambda row: None if row is None else {  # noqa: E731
        k: (v.item() if hasattr(v, "item") else v) for k, v in row.drop(labels=["factors_changed"], errors="ignore").items()}
    return {"decision": decision, "gain_matches": gain, "chosen": as_dict(chosen),
            "candidate": as_dict(candidate), "baseline": as_dict(baseline),
            "rejected_for_consistency": rejected, "rule": rule.to_dict()}


def cross_route_check(per_route: pd.DataFrame, rule: DecisionRule | None = None) -> pd.DataFrame:
    """Descriptive check: choose on one route, look at the choice on the other.

    With few references per route this is not a validation; it only shows
    whether the choice depends on a single route.
    """

    rule = rule or DecisionRule()
    routes = sorted(per_route["route"].unique())
    rows = []
    for chosen_on in routes:
        selection = select_configuration(summarize_sweep(per_route, [chosen_on]), rule)
        pick = selection["chosen"]
        full = summarize_sweep(per_route)
        for other in routes:
            if other == chosen_on:
                continue
            seen = _row(full, pick["signal_component"], pick["window_seconds"], pick["threshold"], other)
            base = _row(full, rule.baseline_signal, rule.baseline_window, rule.baseline_threshold, other)
            rows.append({"chosen_on": chosen_on, "decision": selection["decision"], **{k: pick[k] for k in KEY},
                         "applied_to": other, "matched": seen["matched"], "references": seen["references"],
                         "recall": seen["recall"], "alerts_per_km": seen["alerts_per_km"],
                         "baseline_matched": base["matched"], "baseline_alerts_per_km": base["alerts_per_km"]})
    return pd.DataFrame(rows)
