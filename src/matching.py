"""One-to-one matching between manual references and detected events (T-12).

The V0 helper ``annotations.compare_annotations`` pairs every annotation with the
nearest detection by absolute time distance. It is not one-to-one (one detection
can absorb several annotations) and it ignores that manual marks are made
*after* the impact. This module fixes both points:

* each reference and each detection is used at most once;
* a detection may only match a reference that comes ``min_lag_s`` to
  ``max_lag_s`` seconds after it, because the annotator taps after the bump;
* among all valid assignments it keeps the largest number of pairs and, among
  those, the one whose lags are closest to ``expected_lag_s``.

Unmatched detections are reported as ``UNREFERENCED`` (not "false positives"):
an unmarked peak may be a real irregularity nobody annotated. They only count as
false positives when the reference was reviewed over the whole route.
"""

from __future__ import annotations

from collections.abc import Iterable, Mapping
from dataclasses import dataclass
from math import sqrt

import numpy as np
import pandas as pd
from scipy.optimize import linear_sum_assignment

MATCHED = "MATCHED"
NO_DETECTION = "NO_DETECTION"
EXCLUDED = "EXCLUDED"
UNREFERENCED = "UNREFERENCED"


@dataclass(frozen=True, slots=True)
class MatchingConfig:
    """Tolerances for pairing a detection with a manual reference.

    ``lag = reference time - detection time`` in seconds. A pair is valid when
    ``min_lag_s <= lag <= max_lag_s``. The defaults come from the Etapa 3
    exploratory analysis (marks tapped about 2.5 s after the impact, 10th-90th
    percentile 1.4-4.8 s); they are experimental and should be re-estimated
    with the reserved evaluation route.
    """

    min_lag_s: float = 1.0
    max_lag_s: float = 4.5
    expected_lag_s: float = 2.5

    def __post_init__(self) -> None:
        if not self.min_lag_s < self.max_lag_s:
            raise ValueError("min_lag_s must be smaller than max_lag_s")
        if not self.min_lag_s <= self.expected_lag_s <= self.max_lag_s:
            raise ValueError("expected_lag_s must lie between min_lag_s and max_lag_s")

    def to_dict(self) -> dict[str, float]:
        return {"min_lag_s": self.min_lag_s, "max_lag_s": self.max_lag_s,
                "expected_lag_s": self.expected_lag_s}


@dataclass(slots=True)
class MatchResult:
    """Outcome of one matching run.

    ``references`` and ``detections`` are copies of the inputs with extra
    columns (``match_status``, ids and ``lag_s``); ``pairs`` lists the matches.
    """

    references: pd.DataFrame
    detections: pd.DataFrame
    pairs: pd.DataFrame
    config: MatchingConfig


def _prepare(frame: pd.DataFrame, name: str, id_column: str, id_prefix: str) -> pd.DataFrame:
    if "seconds_elapsed" not in frame.columns:
        raise ValueError(f"{name} require a 'seconds_elapsed' column")
    result = frame.reset_index(drop=True).copy()
    times = pd.to_numeric(result["seconds_elapsed"], errors="coerce")
    if not np.isfinite(times.to_numpy(float)).all():
        raise ValueError(f"{name} contain missing or non-finite seconds_elapsed values")
    result["seconds_elapsed"] = times.astype(float)
    if id_column not in result.columns:
        result[id_column] = [f"{id_prefix}-{i + 1:04d}" for i in range(len(result))]
    return result


def match_events(
    references: pd.DataFrame,
    detections: pd.DataFrame,
    config: MatchingConfig | None = None,
    *,
    label_column: str = "label",
    include_labels: Iterable[str] | None = None,
) -> MatchResult:
    """Pair manual references with detected events, at most once each.

    Parameters
    ----------
    references:
        Manual marks with ``seconds_elapsed`` (optional ``reference_id``, label).
    detections:
        Detected events with ``seconds_elapsed`` (optional ``event_id``).
    include_labels:
        If given, only references whose ``label_column`` is in this set are
        matched and counted; the rest are kept with status ``EXCLUDED`` (for
        example turns or speed bumps when evaluating potholes).
    """

    config = config or MatchingConfig()
    refs = _prepare(references, "references", "reference_id", "REF")
    dets = _prepare(detections, "detections", "event_id", "EVT")

    eligible = np.ones(len(refs), dtype=bool)
    if include_labels is not None:
        if label_column not in refs.columns:
            raise ValueError(f"references require a '{label_column}' column to filter labels")
        eligible = refs[label_column].isin(set(include_labels)).to_numpy()

    ref_rows = np.flatnonzero(eligible)
    matches: list[tuple[int, int, float]] = []
    if len(ref_rows) and len(dets):
        ref_time = refs["seconds_elapsed"].to_numpy(float)[ref_rows]
        det_time = dets["seconds_elapsed"].to_numpy(float)
        lag = ref_time[:, None] - det_time[None, :]
        valid = (lag >= config.min_lag_s) & (lag <= config.max_lag_s)
        cost = np.abs(lag - config.expected_lag_s)
        # A valid pair never costs more than the worst in-window lag deviation.
        # Invalid pairs get a cost so large that giving up one valid pair is
        # never cheaper than any change in lag deviations: this keeps the
        # largest possible number of matches first, then the smallest total cost.
        worst = max(abs(config.min_lag_s - config.expected_lag_s),
                    abs(config.max_lag_s - config.expected_lag_s))
        penalty = worst * (min(len(ref_rows), len(dets)) + 1) + 1.0
        rows, cols = linear_sum_assignment(np.where(valid, cost, penalty))
        matches = [(int(ref_rows[r]), int(c), float(lag[r, c]))
                   for r, c in zip(rows, cols) if valid[r, c]]

    refs["match_status"] = np.where(eligible, NO_DETECTION, EXCLUDED)
    refs["event_id"] = None
    refs["lag_s"] = np.nan
    dets["match_status"] = UNREFERENCED
    dets["reference_id"] = None
    dets["lag_s"] = np.nan
    pair_rows = []
    for r, c, value in matches:
        refs.loc[r, ["match_status", "event_id", "lag_s"]] = [MATCHED, dets.loc[c, "event_id"], value]
        dets.loc[c, ["match_status", "reference_id", "lag_s"]] = [MATCHED, refs.loc[r, "reference_id"], value]
        pair_rows.append({
            "reference_id": refs.loc[r, "reference_id"], "event_id": dets.loc[c, "event_id"],
            "reference_time_s": refs.loc[r, "seconds_elapsed"],
            "event_time_s": dets.loc[c, "seconds_elapsed"], "lag_s": value,
        })
    pairs = pd.DataFrame(pair_rows, columns=[
        "reference_id", "event_id", "reference_time_s", "event_time_s", "lag_s"])
    return MatchResult(refs, dets, pairs, config)


def wilson_interval(successes: int, total: int, z: float = 1.96) -> tuple[float | None, float | None]:
    """95 % Wilson score interval for a proportion.

    With ``k`` = successes, ``n`` = total, ``p = k / n`` and ``z`` = 1.96 (95 %)::

        centre = (p + z^2 / (2n)) / (1 + z^2 / n)
        half   = z * sqrt(p (1 - p) / n + z^2 / (4 n^2)) / (1 + z^2 / n)
        interval = [centre - half, centre + half]

    It behaves better than ``p +/- z*sqrt(p(1-p)/n)`` for small ``n`` or ``p``
    near 0 or 1, which is the usual case with few manual references.
    """

    if total <= 0:
        return None, None
    p = successes / total
    denominator = 1 + z * z / total
    centre = (p + z * z / (2 * total)) / denominator
    half = z * sqrt(p * (1 - p) / total + z * z / (4 * total * total)) / denominator
    return max(0.0, centre - half), min(1.0, centre + half)


def _metrics(references: int, detections: int, matched: int, lags: np.ndarray,
             distance_km: float | None, reference_complete: bool) -> dict[str, object]:
    km = distance_km if distance_km is not None and distance_km > 0 else None
    recall = matched / references if references else None
    low, high = wilson_interval(matched, references)
    unreferenced = detections - matched
    result: dict[str, object] = {
        "references": references,
        "detections": detections,
        "matched": matched,
        "missed_references": references - matched,
        "unreferenced_detections": unreferenced,
        "recall": recall,
        "recall_ci95_low": low,
        "recall_ci95_high": high,
        # matched / detections is only a lower bound of precision: unmarked
        # detections may be real irregularities that nobody annotated.
        "precision_lower_bound": matched / detections if detections else None,
        "lag_median_s": float(np.median(lags)) if len(lags) else None,
        "lag_p10_s": float(np.percentile(lags, 10)) if len(lags) else None,
        "lag_p90_s": float(np.percentile(lags, 90)) if len(lags) else None,
        "distance_km": km,
        "alerts_per_km": detections / km if km else None,
        "unreferenced_per_km": unreferenced / km if km else None,
        # Only a false-positive rate when the whole route was reviewed.
        "fp_per_km": unreferenced / km if (km and reference_complete) else None,
        "reference_complete": reference_complete,
    }
    return result


def event_metrics(result: MatchResult, *, distance_km: float | None = None,
                  reference_complete: bool = False) -> dict[str, object]:
    """Event-level metrics for one matching run.

    ``recall`` = matched references / evaluated references (excluded labels do
    not count). ``alerts_per_km`` = detections / route length in km.
    ``fp_per_km`` is reported only when ``reference_complete`` is true, that is,
    when every real irregularity on the route was reviewed and marked.
    """

    evaluated = int((result.references["match_status"] != EXCLUDED).sum())
    matched = int((result.references["match_status"] == MATCHED).sum())
    return _metrics(evaluated, len(result.detections), matched,
                    result.pairs["lag_s"].to_numpy(float), distance_km, reference_complete)


def match_by_group(
    references: pd.DataFrame, detections: pd.DataFrame, group_column: str = "trip_id",
    config: MatchingConfig | None = None, **kwargs: object,
) -> dict[str, MatchResult]:
    """Run :func:`match_events` independently for each trip (or other group)."""

    for name, frame in (("references", references), ("detections", detections)):
        if group_column not in frame.columns:
            raise ValueError(f"{name} require a '{group_column}' column")
    keys = sorted(set(references[group_column]) | set(detections[group_column]))
    return {
        str(key): match_events(references[references[group_column] == key],
                               detections[detections[group_column] == key], config, **kwargs)
        for key in keys
    }


def summarize_groups(
    results: Mapping[str, MatchResult], distance_km: Mapping[str, float] | None = None,
    *, reference_complete: bool = False,
) -> pd.DataFrame:
    """One row of metrics per group plus a pooled ``TOTAL`` row.

    The pooled row sums counts and kilometres (it is not an average of the
    per-trip rates) and recomputes the recall interval from the pooled counts.
    """

    distance_km = distance_km or {}
    rows = []
    total = {"references": 0, "detections": 0, "matched": 0, "km": 0.0, "km_known": True}
    all_lags: list[np.ndarray] = []
    for key, result in results.items():
        km = distance_km.get(key)
        metrics = event_metrics(result, distance_km=km, reference_complete=reference_complete)
        rows.append({"group": key, **metrics})
        total["references"] += metrics["references"]
        total["detections"] += metrics["detections"]
        total["matched"] += metrics["matched"]
        all_lags.append(result.pairs["lag_s"].to_numpy(float))
        if km and km > 0:
            total["km"] += km
        else:
            total["km_known"] = False
    pooled = _metrics(total["references"], total["detections"], total["matched"],
                      np.concatenate(all_lags) if all_lags else np.array([]),
                      total["km"] if total["km_known"] and total["km"] > 0 else None,
                      reference_complete)
    rows.append({"group": "TOTAL", **pooled})
    return pd.DataFrame(rows)
