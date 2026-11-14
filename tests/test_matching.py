from itertools import permutations

import numpy as np
import pandas as pd
import pytest

from src.matching import (
    EXCLUDED, MATCHED, NO_DETECTION, UNREFERENCED, MatchingConfig,
    event_metrics, match_by_group, match_events, summarize_groups, wilson_interval,
)

CONFIG = MatchingConfig(min_lag_s=1.0, max_lag_s=4.5, expected_lag_s=2.5)


def refs(*times, labels=None):
    frame = pd.DataFrame({"seconds_elapsed": list(times)})
    if labels is not None:
        frame["label"] = labels
    return frame


def dets(*times):
    return pd.DataFrame({"seconds_elapsed": list(times),
                         "event_id": [f"E{i}" for i in range(len(times))]})


def test_perfect_one_to_one_matches_all():
    result = match_events(refs(12.5, 52.5, 92.5), dets(10.0, 50.0, 90.0), CONFIG)
    assert list(result.references["match_status"]) == [MATCHED] * 3
    assert list(result.detections["match_status"]) == [MATCHED] * 3
    assert np.allclose(result.pairs["lag_s"], 2.5)
    metrics = event_metrics(result, distance_km=1.0)
    assert metrics["recall"] == 1.0
    assert metrics["precision_lower_bound"] == 1.0
    assert metrics["alerts_per_km"] == 3.0


def test_two_detections_cannot_share_one_reference():
    # Both detections are valid for the single mark; only the closest to the
    # expected lag is used, the other is reported as unreferenced.
    result = match_events(refs(12.5), dets(10.0, 9.0), CONFIG)
    assert (result.references["match_status"] == MATCHED).sum() == 1
    assert result.detections["match_status"].tolist() == [MATCHED, UNREFERENCED]
    assert result.pairs.iloc[0]["event_id"] == "E0"


def test_two_references_cannot_share_one_detection():
    result = match_events(refs(12.5, 13.0), dets(10.0), CONFIG)
    assert (result.references["match_status"] == MATCHED).sum() == 1
    assert (result.references["match_status"] == NO_DETECTION).sum() == 1
    assert result.references.loc[0, "match_status"] == MATCHED  # lag 2.5 beats 3.0


def test_reference_before_detection_is_not_matched():
    # The annotator taps after the impact: a detection later than the mark is not a match.
    result = match_events(refs(10.0), dets(12.0), CONFIG)
    assert result.pairs.empty
    assert result.references.loc[0, "match_status"] == NO_DETECTION
    assert result.detections.loc[0, "match_status"] == UNREFERENCED


@pytest.mark.parametrize("lag, expected", [(0.9, False), (1.0, True), (4.5, True), (4.6, False)])
def test_lag_window_is_inclusive_and_bounded(lag, expected):
    result = match_events(refs(10.0 + lag), dets(10.0), CONFIG)
    assert (len(result.pairs) == 1) is expected


def test_close_events_prefer_more_matches_over_nearest_lag():
    # R0 is valid with E0 (lag 2.5, perfect) and E1 (lag 2.7); R1 is valid only
    # with E0 (lag 4.4; with E1 it would be 4.6, outside the window). A greedy
    # nearest-first rule gives E0 to R0 and leaves R1 unmatched; the optimal
    # assignment pairs both references.
    result = match_events(refs(12.5, 14.4), dets(10.0, 9.8), CONFIG)
    assert len(result.pairs) == 2
    matched = dict(zip(result.pairs["reference_id"], result.pairs["event_id"]))
    assert matched == {"REF-0001": "E1", "REF-0002": "E0"}


def test_assignment_is_optimal_against_brute_force():
    rng = np.random.default_rng(7)
    for _ in range(60):
        n_ref, n_det = rng.integers(1, 5), rng.integers(1, 5)
        ref_t = np.sort(rng.uniform(0, 15, n_ref))
        det_t = np.sort(rng.uniform(0, 15, n_det))
        result = match_events(refs(*ref_t), dets(*det_t), CONFIG)
        lag = ref_t[:, None] - det_t[None, :]
        valid = (lag >= CONFIG.min_lag_s) & (lag <= CONFIG.max_lag_s)
        cost = np.abs(lag - CONFIG.expected_lag_s)
        best_count, best_cost = 0, 0.0
        small, large = (range(n_ref), n_det) if n_ref <= n_det else (range(n_det), n_ref)
        for chosen in permutations(range(large), len(small)):
            pairs = [(i, j) if n_ref <= n_det else (j, i) for i, j in zip(small, chosen)]
            ok = [(r, d) for r, d in pairs if valid[r, d]]
            total = sum(cost[r, d] for r, d in ok)
            if len(ok) > best_count or (len(ok) == best_count and total < best_cost - 1e-12):
                best_count, best_cost = len(ok), total
        assert len(result.pairs) == best_count
        assert result.pairs["lag_s"].sub(CONFIG.expected_lag_s).abs().sum() == pytest.approx(best_cost)


def test_no_detections_and_no_references_do_not_divide_by_zero():
    none_detected = match_events(refs(10.0, 20.0), dets(), CONFIG)
    metrics = event_metrics(none_detected, distance_km=2.0)
    assert metrics["recall"] == 0.0 and metrics["precision_lower_bound"] is None
    assert metrics["alerts_per_km"] == 0.0 and metrics["lag_median_s"] is None
    none_referenced = match_events(refs(), dets(5.0, 9.0), CONFIG)
    metrics = event_metrics(none_referenced, distance_km=2.0)
    assert metrics["recall"] is None and metrics["recall_ci95_low"] is None
    assert metrics["unreferenced_detections"] == 2


def test_fp_per_km_only_when_reference_is_complete():
    result = match_events(refs(12.5), dets(10.0, 30.0, 50.0), CONFIG)
    partial = event_metrics(result, distance_km=2.0)
    assert partial["unreferenced_per_km"] == 1.0 and partial["fp_per_km"] is None
    complete = event_metrics(result, distance_km=2.0, reference_complete=True)
    assert complete["fp_per_km"] == 1.0
    assert event_metrics(result, distance_km=None, reference_complete=True)["fp_per_km"] is None
    assert event_metrics(result, distance_km=0.0)["alerts_per_km"] is None


def test_label_filter_excludes_other_events_from_metrics():
    result = match_events(refs(12.5, 52.5, 92.5, labels=["BACHE", "GIRO", "CAMINO_MALO"]),
                          dets(10.0, 50.0), CONFIG, include_labels={"BACHE", "CAMINO_MALO"})
    assert result.references["match_status"].tolist() == [MATCHED, EXCLUDED, NO_DETECTION]
    assert result.detections["match_status"].tolist() == [MATCHED, UNREFERENCED]
    metrics = event_metrics(result)
    assert metrics["references"] == 2 and metrics["recall"] == 0.5
    with pytest.raises(ValueError):
        match_events(refs(1.0), dets(0.0), CONFIG, include_labels={"BACHE"})


def test_invalid_input_and_config_are_rejected():
    with pytest.raises(ValueError):
        match_events(pd.DataFrame({"t": [1.0]}), dets(1.0))
    with pytest.raises(ValueError):
        match_events(refs(float("nan")), dets(1.0))
    with pytest.raises(ValueError):
        MatchingConfig(min_lag_s=3.0, max_lag_s=2.0)
    with pytest.raises(ValueError):
        MatchingConfig(min_lag_s=1.0, max_lag_s=4.0, expected_lag_s=5.0)


def test_inputs_are_not_modified():
    reference, detection = refs(12.5), dets(10.0)
    before = reference.copy(), detection.copy()
    match_events(reference, detection, CONFIG)
    pd.testing.assert_frame_equal(reference, before[0])
    pd.testing.assert_frame_equal(detection, before[1])


def test_wilson_interval_known_values():
    low, high = wilson_interval(8, 10)
    assert low == pytest.approx(0.4902, abs=1e-3) and high == pytest.approx(0.9433, abs=1e-3)
    assert wilson_interval(0, 5)[0] == 0.0
    assert wilson_interval(5, 5)[1] == 1.0
    assert wilson_interval(0, 0) == (None, None)


def test_group_matching_and_pooled_summary():
    references = pd.DataFrame({"trip_id": ["A", "A", "B"], "seconds_elapsed": [12.5, 52.5, 12.5]})
    detections = pd.DataFrame({"trip_id": ["A", "B", "B"], "seconds_elapsed": [10.0, 10.0, 80.0]})
    results = match_by_group(references, detections, "trip_id", CONFIG)
    table = summarize_groups(results, {"A": 1.0, "B": 3.0})
    assert table["group"].tolist() == ["A", "B", "TOTAL"]
    total = table.iloc[-1]
    assert (total["references"], total["detections"], total["matched"]) == (3, 3, 2)
    assert total["distance_km"] == 4.0 and total["alerts_per_km"] == pytest.approx(0.75)
    with pytest.raises(ValueError):
        match_by_group(references.drop(columns="trip_id"), detections, "trip_id")
