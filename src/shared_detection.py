"""Persist a small, reproducible projection of experimental road candidates.

The inspection result and original V0 defaults stay conservative. Only this
explicit community-map analysis opts native captures into experimental scoring.
"""

import json

from .analyzer import TripAnalyzer
from .config import AnalysisConfig
from .experimental_classifier import classify_candidates

ALGORITHM = "v0-community-1"
MAX_MAPPED_EVENTS = 5000


def unavailable_detection(status="ANALYSIS_FAILED"):
    return {"version": ALGORITHM, "scientific_status": "EXPERIMENTAL", "status": status,
            "event_count": None, "unlocated_count": 0, "events": [], "truncated": False}


def analyze_shared_detection(path):
    config = AnalysisConfig()
    result = TripAnalyzer(config).analyze(path, experimental_native=True)
    summary = result.summary
    policy = summary["processing_policy"]
    snapshot = {**unavailable_detection(summary["detection_status"]),
                "parameters": {"threshold": config.detector_threshold,
                               "segment_meters": config.road_segment_meters},
                "processing_policy": policy}
    if summary["detection_status"] != "EVALUATED" or not policy["detection_allowed"]:
        return snapshot
    events = result.events
    located = events.loc[events.gps_status == "OK"]
    columns = ["event_id", "seconds_elapsed", "latitude", "longitude", "severity", "event_score"]
    mapped = located.head(MAX_MAPPED_EVENTS)
    classification, proposed = classify_candidates(result.trip, result.gps, mapped)
    records = json.loads(mapped.reindex(columns=columns).to_json(orient="records"))
    for record in records:
        if record['event_id'] in proposed:
            record['classification'] = proposed[record['event_id']]
    snapshot.update(event_count=len(events), unlocated_count=len(events) - len(located),
                    events=records, classification=classification,
                    truncated=len(located) > MAX_MAPPED_EVENTS)
    return snapshot
