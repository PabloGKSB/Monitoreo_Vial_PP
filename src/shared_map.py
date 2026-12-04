"""Build the pilot's shared map without exposing ZIPs, accounts or sensor data."""
from bisect import bisect_left
import math
import re


def classification_properties(value):
    """Only coarse experimental outputs are shared; never features or diagnostics."""
    if not isinstance(value, dict):
        return None
    if (value.get('status') == 'CLASSIFIED'
            and value.get('proposed_event_type') in {'BACHE', 'LOMO_DE_TORO'}
            and re.fullmatch(r'mv-event-context-\d{8}-r\d+', str(value.get('model_version', '')))):
        result = {'status': 'CLASSIFIED', 'proposed_event_type': value['proposed_event_type'],
                  'model_version': value['model_version'], 'scientific_status': 'EXPERIMENTAL',
                  'event_presence_confirmed': False, 'alignment_status': 'EXPLORATORY'}
        if value.get('signal_context') in {'CAMINO_MALO_REFERENCIADO', 'TRANQUILA_PROVISIONAL'}:
            result['signal_context'] = value['signal_context']
        return result
    return {'status': 'NOT_EVALUATED', 'scientific_status': 'EXPERIMENTAL',
            'event_presence_confirmed': False}


def finite(value):
    return isinstance(value, (int, float)) and not isinstance(value, bool) and math.isfinite(value)


def map_features(job_id, result):
    features, omitted = [], 0
    for index, feature in enumerate(result.get('trajectory', {}).get('features', [])):
        features.append({'type': 'Feature', 'geometry': feature['geometry'],
                         'properties': {'kind': 'route', 'trip_ref': str(job_id), 'part': index}})
    fixes = sorted((fix for fix in result.get('gps_fixes', [])
                    if all(finite(fix.get(key)) for key in ('seconds_elapsed', 'latitude', 'longitude'))),
                   key=lambda fix: fix['seconds_elapsed'])
    times = [fix['seconds_elapsed'] for fix in fixes]
    for index, annotation in enumerate(result.get('annotations', [])):
        if annotation.get('event_type') in {'MONITOREO_INICIO', 'MONITOREO_FIN'}:
            continue
        elapsed = annotation.get('seconds_elapsed')
        if not finite(elapsed) or not fixes:
            omitted += 1
            continue
        position = bisect_left(times, elapsed)
        candidates = [fixes[candidate] for candidate in (position-1, position) if 0 <= candidate < len(fixes)]
        fix = min(candidates, key=lambda row: abs(row['seconds_elapsed']-elapsed))
        if abs(fix['seconds_elapsed']-elapsed) > 2 or not (-90 <= fix['latitude'] <= 90 and -180 <= fix['longitude'] <= 180):
            omitted += 1
            continue
        event_type = str(annotation.get('event_type') or annotation.get('label') or 'EVENTO')[:64]
        # Explicit reports remain reports: they are not validated detector output.
        features.append({'type': 'Feature', 'geometry': {'type': 'Point', 'coordinates': [fix['longitude'], fix['latitude']]},
                         'properties': {'kind': 'report', 'event_type': event_type, 'status': 'REPORTED',
                                        'source': 'MANUAL', 'trip_ref': str(job_id), 'report_index': index}})
    detection = result.get('shared_detection') or {}
    if (detection.get('status') == 'EVALUATED'
            and detection.get('processing_policy', {}).get('detection_allowed') is True):
        for event in detection.get('events', []):
            lat, lon = event.get('latitude'), event.get('longitude')
            if not (finite(lat) and finite(lon) and -90 <= lat <= 90 and -180 <= lon <= 180):
                continue
            properties = {'kind': 'candidate', 'event_type': 'POSSIBLE_POTHOLE',
                          'status': 'PENDING_REVIEW', 'source': 'AUTOMATIC',
                          'scientific_status': 'EXPERIMENTAL', 'trip_ref': str(job_id),
                          'event_id': str(event.get('event_id', ''))[:64],
                          'severity': event.get('severity') if event.get('severity') in {'LEVE', 'MEDIA', 'ALTA'} else None,
                          'event_score': event.get('event_score') if finite(event.get('event_score')) else None}
            classification = classification_properties(event.get('classification'))
            if classification is not None:
                properties['classification'] = classification
            features.append({'type': 'Feature', 'geometry': {'type': 'Point', 'coordinates': [lon, lat]},
                             'properties': properties})
    return features, omitted


FEATURE_KINDS = ('route', 'report', 'candidate')


def _inside(coordinate, bbox):
    lon, lat = coordinate[:2]
    return bbox[0] <= lon <= bbox[2] and bbox[1] <= lat <= bbox[3]


def _coordinates(geometry):
    kind, coords = geometry.get('type'), geometry.get('coordinates') or []
    if kind == 'Point':
        return [coords]
    if kind == 'LineString':
        return coords
    if kind == 'MultiLineString':
        return [point for line in coords for point in line]
    return []


def filter_features(features, *, kinds=None, event_types=None, bbox=None):
    """Keep features by kind, event type and area.

    ``bbox`` is ``(min_lon, min_lat, max_lon, max_lat)``. A point must lie inside
    it; a route is kept whole when at least one of its vertices lies inside (it
    is not clipped). ``event_types`` applies to reports and candidates; routes
    have no event type and are only filtered by ``kinds`` and ``bbox``.
    """
    kinds = set(kinds) if kinds else None
    event_types = set(event_types) if event_types else None
    kept = []
    for feature in features:
        properties = feature.get('properties', {})
        if kinds is not None and properties.get('kind') not in kinds:
            continue
        if event_types is not None and properties.get('kind') != 'route' and properties.get('event_type') not in event_types:
            continue
        if bbox is not None and not any(_inside(point, bbox) for point in _coordinates(feature.get('geometry', {}))):
            continue
        kept.append(feature)
    return kept
