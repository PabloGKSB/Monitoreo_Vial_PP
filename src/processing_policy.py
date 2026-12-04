"""Shared conservative eligibility rules; not a validated detector."""

from .loader import TripData
from .quality import QualityReport, QualityStatus


def processing_policy(trip: TripData, quality: QualityReport, *, inspection_only=False,
                      experimental_native=False) -> dict:
    reasons = []
    if quality.overall_status == QualityStatus.INVALID:
        reasons.append("INVALID_REQUIRED_DATA")
    native = trip.metadata.get("schema_version") == "capture-preview-2"
    if native and not experimental_native:
        reasons.append("NATIVE_DETECTOR_NOT_VALIDATED")
    if native and experimental_native and (trip.metadata.get('state') != 'COMPLETED'
            or trip.metadata.get('error') or trip.metadata.get('pending_unwritten', 0)):
        reasons.append('INCOMPLETE_NATIVE_CAPTURE')
    if inspection_only:
        reasons.append("INSPECTION_ONLY")
    return {"version": "quality-policy-1", "detection_allowed": not reasons,
            "reasons": reasons, "gap_handling": "CONTINUOUS_BLOCKS_ONLY",
            "required_sensors": ["accelerometer", "gps"],
            **({"native_experimental": True, "scientific_status": "EXPERIMENTAL"}
               if native and experimental_native else {})}
