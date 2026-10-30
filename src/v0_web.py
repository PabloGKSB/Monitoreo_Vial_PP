"""Adapt the original V0 analyzer to an owner-scoped web workspace.

The central inspection contract stays unchanged. A single worker calls this
adapter; its one-entry, five-minute memory cache never writes shared exports.
"""

from dataclasses import asdict
import json
import math
from pathlib import Path
from time import monotonic

import numpy as np
import pandas as pd
from pydantic import BaseModel, ConfigDict, Field

from .analyzer import TripAnalyzer
from .config import AnalysisConfig
from .maps import build_trip_map


class AnalysisParameters(BaseModel):
    model_config = ConfigDict(extra="forbid")
    threshold: float = Field(default=3.5, ge=2, le=8, allow_inf_nan=False)
    segment_meters: int = Field(default=20, ge=10, le=100, multiple_of=5, strict=True)


def records(frame):
    return json.loads(frame.to_json(orient="records", date_format="iso"))


def finite_json(value):
    if isinstance(value, dict):
        return {key: finite_json(item) for key, item in value.items()}
    if isinstance(value, (list, tuple)):
        return [finite_json(item) for item in value]
    if isinstance(value, (float, np.floating)):
        return float(value) if math.isfinite(value) else None
    if isinstance(value, np.integer):
        return int(value)
    return value


EVENT_COLUMNS = ["event_id", "trip_id", "timestamp", "seconds_elapsed", "event_score", "severity",
                 "latitude", "longitude", "speed_kmh", "gps_accuracy_m", "peak_acceleration",
                 "rms", "std", "jerk_max", "energy", "gps_status"]


class V0Workspace:
    def __init__(self):
        self.cached_key = None
        self.cached_result = None
        self.expires = 0

    def execute(self, owner, job_id, path: Path, parameters, kind="result", event_id=None, filename=None):
        stat = path.stat()
        key = (str(owner), str(job_id), stat.st_mtime_ns, stat.st_size,
               parameters.threshold, parameters.segment_meters)
        if key != self.cached_key or monotonic() >= self.expires:
            # Release the previous trip before loading another large capture.
            self.cached_result, self.cached_key = None, None
            result = TripAnalyzer(AnalysisConfig(detector_threshold=parameters.threshold,
                                                road_segment_meters=parameters.segment_meters)).analyze(path)
            if not result.trip.metadata and filename:
                result.trip.trip_id = Path(filename).stem
                result.summary["trip_id"] = result.trip.trip_id
                result.events["trip_id"] = result.trip.trip_id
            self.cached_result, self.cached_key = result, key
            self.expires = monotonic() + 300
        result = self.cached_result
        if kind == "csv":
            frame = result.events.reindex(columns=EVENT_COLUMNS).copy()
            # Spreadsheet formulas from source-derived string columns are inert.
            for column in ("trip_id", "timestamp", "event_id", "gps_status", "severity"):
                frame[column] = frame[column].map(lambda value: "'" + value if isinstance(value, str)
                                                and value.lstrip().startswith(("=", "+", "-", "@")) else value)
            return frame.to_csv(index=False)
        if kind == "map":
            return build_trip_map(result).get_root().render()
        if kind == "signal":
            event = result.events[result.events.event_id == event_id]
            if event.empty:
                raise LookupError("Evento no encontrado")
            center = float(event.iloc[0].seconds_elapsed)
            acceleration = result.processed_accelerometer
            view = acceleration[acceleration.seconds_elapsed.between(center - 5, center + 5)].copy()
            view["continuous_block"] = view.get("signal_block", 0)
            columns = ["seconds_elapsed", "dynamic_magnitude", "smoothed_magnitude", "continuous_block"]
            gyro = result.trip.sensors.get("gyroscope", pd.DataFrame())
            if not gyro.empty:
                gyro = gyro.loc[gyro.seconds_elapsed.between(center - 5, center + 5)].copy()
                gyro["magnitude"] = np.linalg.norm(gyro[["x", "y", "z"]].to_numpy(float), axis=1)
                # Never join points across an observed sensor interruption.
                gyro["continuous_block"] = (gyro.seconds_elapsed.diff() > 1).cumsum()
            sampled = len(view) > 10000 or len(gyro) > 10000
            def bounded(frame, columns):
                if len(frame) > 10000:
                    frame = frame.iloc[np.linspace(0, len(frame) - 1, 10000, dtype=int)]
                return records(frame.reindex(columns=columns))
            return {"event_id": event_id, "center_seconds": center, "sampled": sampled,
                    "acceleration": bounded(view, columns),
                    "gyroscope": bounded(gyro, ["seconds_elapsed", "magnitude", "continuous_block"])}
        gps_features = []
        for part, fixes in result.gps.groupby("route_part", sort=True):
            points = fixes[["longitude", "latitude"]].to_numpy().tolist()
            if points:
                gps_features.append({"type": "Feature", "properties": {"route_part": int(part)},
                                     "geometry": {"type": "LineString" if len(points) > 1 else "Point",
                                                  "coordinates": points if len(points) > 1 else points[0]}})
        return {"contract_version": "v0-workspace-1", "scientific_status": "EXPERIMENTAL",
                "summary": finite_json(result.summary),
                "parameters": parameters.model_dump(), "quality": finite_json(result.quality.to_dict()),
                "preprocessing": asdict(result.preprocessing_info), "warnings": result.trip.warnings,
                "trajectory": {"type": "FeatureCollection", "features": gps_features},
                "segments": records(result.segments), "events": records(result.events.head(5000)),
                "events_total": len(result.events), "events_truncated": len(result.events) > 5000,
                "annotations": records(result.trip.sensors.get("annotation", pd.DataFrame()))}
