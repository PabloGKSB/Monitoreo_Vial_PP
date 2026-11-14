from dataclasses import replace
from xml.etree import ElementTree
from zipfile import ZipFile

import numpy as np
import pandas as pd
import pytest

from src.analyzer import TripAnalyzer
from src.config import AnalysisConfig
from src.preprocessing import preprocess_accelerometer
from src.sensitivity import (TOTAL, DecisionRule, SweepGrid, select_configuration, summarize_sweep,
                             sweep_routes, sweep_thresholds)
from src.sensitivity_plot import render_tradeoff_svg

HZ = 50.0


def _accel(duration=60.0, vertical_at=(10.0, 25.0, 40.0), horizontal_at=(50.0,), gravity=True, seed=3):
    rng = np.random.default_rng(seed)
    t = np.arange(0, duration, 1 / HZ)
    x, y = rng.normal(0, 0.08, len(t)), rng.normal(0, 0.08, len(t))
    z = rng.normal(0, 0.08, len(t)) + (9.81 if gravity else 0.0)
    for centre in vertical_at:
        z[np.abs(t - centre) < 0.05] += 7.0
    for centre in horizontal_at:
        x[np.abs(t - centre) < 0.05] += 7.0
    return pd.DataFrame({"time": 1_767_225_600_000_000_000 + (t * 1e9).astype(int),
                         "seconds_elapsed": t, "x": x, "y": y, "z": z})


def _trip_zip(path, **kwargs):
    accel = _accel(**kwargs)
    g = np.arange(0, 62, 1.0)
    gps = pd.DataFrame({"seconds_elapsed": g, "latitude": -38.7 + g * 0.0001, "longitude": -72.6,
                        "speed": 11.0, "horizontalAccuracy": 5.0})
    with ZipFile(path, "w") as archive:
        archive.writestr("Accelerometer.csv", accel.to_csv(index=False))
        archive.writestr("Location.csv", gps.to_csv(index=False))
    return path


def _refs(times, label="BACHE"):
    return pd.DataFrame({"seconds_elapsed": times, "event_type": label})


def test_default_signal_is_magnitude_and_unknown_signal_rejected():
    assert AnalysisConfig().signal_component == "magnitude"
    with pytest.raises(ValueError):
        AnalysisConfig(signal_component="lateral")


def test_vertical_signal_ignores_horizontal_impulse_that_magnitude_sees():
    frame = _accel()
    mag, _ = preprocess_accelerometer(frame, AnalysisConfig())
    ver, info = preprocess_accelerometer(frame, AnalysisConfig(signal_component="vertical"))
    at = lambda data, c: data.loc[(data.seconds_elapsed - c).abs() < 0.05, "dynamic_magnitude"].max()  # noqa: E731
    assert at(mag, 50.0) > 5 and at(ver, 50.0) < 1.5
    assert at(ver, 25.0) > 5
    assert "vertical projection (low-pass gravity)" in info.gravity_compensation


def test_vertical_signal_requires_gravity_instead_of_silent_fallback():
    with pytest.raises(ValueError, match="gravity"):
        preprocess_accelerometer(_accel(gravity=False), AnalysisConfig(signal_component="vertical"))


def test_vertical_signal_uses_gravity_sensor_with_linear_acceleration():
    linear = _accel(gravity=False)
    # Phone tilted: gravity along y, so the vertical impulse is injected on y.
    tilted = linear.rename(columns={"y": "z", "z": "y"})
    gravity = pd.DataFrame({"seconds_elapsed": np.arange(0, 60, 0.02), "x": 0.0, "y": 9.81, "z": 0.0})
    ver, info = preprocess_accelerometer(tilted, AnalysisConfig(signal_component="vertical"), gravity)
    at = lambda c: ver.loc[(ver.seconds_elapsed - c).abs() < 0.05, "dynamic_magnitude"].max()  # noqa: E731
    assert at(25.0) > 5 and at(50.0) < 1.5
    assert "gravity sensor" in info.gravity_compensation
    with pytest.raises(ValueError, match="overlap"):
        preprocess_accelerometer(tilted, AnalysisConfig(signal_component="vertical"), gravity.assign(seconds_elapsed=gravity.seconds_elapsed + 500))


@pytest.mark.parametrize("signal", ["magnitude", "vertical"])
def test_threshold_sweep_matches_full_analysis(tmp_path, signal):
    path = _trip_zip(tmp_path / "Ruta-1.zip")
    config = AnalysisConfig(signal_component=signal)
    analysis = TripAnalyzer(config).analyze(path)
    rows = sweep_thresholds(analysis.window_features, _refs([12.5, 27.5]), [3.0, 4.0],
                            config, float(analysis.summary["distance_km"]))
    for row in rows:
        direct = TripAnalyzer(replace(config, detector_threshold=row["threshold"])).analyze(path)
        assert row["detections"] == len(direct.events)
    assert [r["references"] for r in rows] == [2, 2]


def test_sweep_routes_counts_matches_and_reports_every_configuration(tmp_path):
    path = _trip_zip(tmp_path / "Ruta-1.zip")
    grid = SweepGrid(thresholds=(3.0, 20.0), windows=(0.5,), signals=("magnitude", "vertical"))
    # Marks ~2.5 s after the three vertical impulses; a turn mark is excluded.
    refs = pd.concat([_refs([12.5, 27.5, 42.5]), _refs([5.0], "GIRO")])
    table = sweep_routes({"Ruta": (path, refs)}, grid)
    assert len(table) == grid.size and set(table.status) == {"EVALUATED"}
    assert set(table.references) == {3}
    low = table[(table.threshold == 3.0)]
    assert (low.matched == 3).all()
    # Score is clipped at 20, so a threshold above it detects nothing.
    assert (table[table.threshold == 20.0].detections == 0).all()


def _counts(rows):
    return pd.DataFrame([dict(zip(["route", "signal_component", "window_seconds", "threshold",
                                   "references", "detections", "matched"], r),
                              distance_km=10.0, status="EVALUATED") for r in rows])


BASE = ("magnitude", 0.5, 3.5)


def test_summary_pools_counts_and_kilometres():
    table = summarize_sweep(_counts([("A", *BASE, 20, 30, 8), ("B", *BASE, 10, 10, 4)]))
    total = table[table.route == TOTAL].iloc[0]
    assert (total.references, total.detections, total.matched) == (30, 40, 12)
    assert total.alerts_per_km == pytest.approx(2.0) and total.recall == pytest.approx(0.4)
    assert total.recall_ci95_low < 0.4 < total.recall_ci95_high


def test_configuration_missing_a_route_gets_no_total():
    counts = _counts([("A", *BASE, 20, 30, 8), ("B", *BASE, 10, 10, 4), ("A", "vertical", 0.5, 3.0, 20, 5, 5)])
    table = summarize_sweep(counts)
    assert len(table[(table.route == TOTAL) & (table.signal_component == "vertical")]) == 0


def test_rule_respects_budget_and_minimum_gain():
    counts = _counts([
        ("A", *BASE, 20, 20, 8), ("B", *BASE, 10, 10, 4),                         # baseline 12/30, 1.5/km
        ("A", "magnitude", 0.5, 2.5, 20, 90, 18), ("B", "magnitude", 0.5, 2.5, 10, 30, 9),  # over budget
        ("A", "magnitude", 0.5, 3.0, 20, 40, 10), ("B", "magnitude", 0.5, 3.0, 10, 20, 5),  # gain 3
    ])
    chosen = select_configuration(summarize_sweep(counts), DecisionRule())
    assert chosen["decision"] == "change_to_candidate"
    assert chosen["chosen"]["threshold"] == 3.0 and chosen["gain_matches"] == 3
    strict = select_configuration(summarize_sweep(counts), DecisionRule(min_gain_matches=4))
    assert strict["decision"] == "keep_baseline_gain_below_minimum"
    assert strict["chosen"]["threshold"] == 3.5


def test_rule_tie_break_prefers_fewer_alerts_then_fewer_changes():
    counts = _counts([
        ("A", *BASE, 20, 20, 8), ("B", *BASE, 10, 10, 4),
        ("A", "vertical", 1.0, 3.0, 20, 40, 12), ("B", "vertical", 1.0, 3.0, 10, 20, 6),    # 18, 3.0/km
        ("A", "vertical", 0.5, 3.0, 20, 30, 11), ("B", "vertical", 0.5, 3.0, 10, 10, 6),    # 17, 2.0/km
        ("A", "magnitude", 0.5, 3.0, 20, 20, 11), ("B", "magnitude", 0.5, 3.0, 10, 20, 6),  # 17, 2.0/km
    ])
    chosen = select_configuration(summarize_sweep(counts))["chosen"]
    assert (chosen["signal_component"], chosen["window_seconds"]) == ("magnitude", 0.5)


def test_rule_rejects_configuration_that_loses_matches_on_one_route():
    counts = _counts([
        ("A", *BASE, 20, 20, 8), ("B", *BASE, 10, 10, 6),
        ("A", "vertical", 0.5, 3.0, 20, 20, 16), ("B", "vertical", 0.5, 3.0, 10, 10, 5),  # 21 but B drops
        ("A", "magnitude", 0.5, 3.0, 20, 20, 12), ("B", "magnitude", 0.5, 3.0, 10, 10, 6),  # 18
    ])
    result = select_configuration(summarize_sweep(counts))
    assert result["chosen"]["signal_component"] == "magnitude" and result["chosen"]["threshold"] == 3.0
    assert result["rejected_for_consistency"][0]["signal_component"] == "vertical"


def test_svg_is_valid_and_labels_both_series():
    counts = _counts([("A", s, w, t, 20, int(40 / t), int(20 / t)) for s in ("magnitude", "vertical")
                      for w in (0.5, 1.0) for t in (2.5, 3.5, 5.0)])
    totals = summarize_sweep(counts)
    totals = totals[totals.route == TOTAL]
    base = totals[(totals.signal_component == "magnitude") & (totals.window_seconds == 0.5)
                  & (totals.threshold == 3.5)].iloc[0].to_dict()
    svg = render_tradeoff_svg(totals, budget=5.0, baseline=base, chosen=base)
    root = ElementTree.fromstring(svg)
    assert root.tag.endswith("svg")
    assert "Magnitud total" in svg and "Componente vertical" in svg and "Ventana 1,0 s" in svg
