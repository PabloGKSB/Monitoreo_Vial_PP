import hashlib
import json
from concurrent.futures import ThreadPoolExecutor
from threading import Event
from zipfile import ZipFile

import numpy as np
import pandas as pd
import pytest
from fastapi.testclient import TestClient

from src.analyzer import TripAnalyzer
from src.central_api import create_central_app
from src.shared_detection import analyze_shared_detection
from src.shared_map import map_features
from test_api import await_job
from test_central_api import central


def native_candidate_archive(tmp_path, *, invalid_gps=False, gps_gap=False, duration=12, model_sensors=False):
    """Native sensor units/clocks with a synthetic impulse at six seconds."""
    path = tmp_path / 'candidate-native.zip'
    origin, epoch = 242845000000000, 1790614908000
    sample_hz = 100 if model_sensors else 50
    elapsed = np.arange(duration * sample_hz) / sample_hz
    rng = np.random.default_rng(7)
    axes = rng.normal(0, .05, (len(elapsed), 3))
    axes[np.abs(elapsed - 6) < .06, 2] += 6

    def clock(seconds):
        delta = np.rint(seconds * 1e9).astype('int64')
        return {'sensor_timestamp_ns': origin + delta, 'seconds_elapsed': seconds,
                'epoch_ms_derived': epoch + delta // 1000000}

    gps_seconds = np.r_[np.arange(4), np.arange(9, duration+1)] if gps_gap else np.arange(duration+1)
    metadata = {'schema_version': 'capture-preview-2', 'origin_monotonic_ns': str(origin),
                'origin_epoch_ms': epoch, 'annotation_origin_monotonic_ms': origin // 1000000,
                'annotations_file': 'marks.csv', 'state': 'COMPLETED', 'queue_dropped': 0}
    with ZipFile(path, 'w') as archive:
        archive.writestr('metadata.json', json.dumps(metadata))
        archive.writestr('linear_acceleration.csv', pd.DataFrame({**clock(elapsed),
            **dict(zip(('x', 'y', 'z'), axes.T))}).to_csv(index=False))
        archive.writestr('gps.csv', pd.DataFrame({**clock(gps_seconds),
            'latitude': 100 if invalid_gps else -38.7 + gps_seconds * .00005,
            'longitude': -72.6, 'speed_mps': 5, 'horizontal_accuracy_m': 6}).to_csv(index=False))
        if model_sensors:
            archive.writestr('gyroscope.csv', pd.DataFrame({**clock(elapsed),
                'x': .01*np.sin(elapsed), 'y': .02*np.cos(elapsed), 'z': .01}).to_csv(index=False))
            archive.writestr('gravity.csv', pd.DataFrame({**clock(elapsed),
                'x': 0, 'y': 0, 'z': 9.80665}).to_csv(index=False))
        archive.writestr('marks.csv', 'trip_id,epoch_ms,elapsed_ms,event_type\n')
    return path


def test_native_candidates_are_explicitly_experimental_and_default_v0_stays_inspection(tmp_path):
    path = native_candidate_archive(tmp_path)
    original_hash = hashlib.sha256(path.read_bytes()).digest()
    assert TripAnalyzer().analyze(path).summary['detection_status'] == 'NOT_EVALUATED'
    snapshot = analyze_shared_detection(path)
    assert snapshot['status'] == 'EVALUATED' and snapshot['event_count'] > 0
    assert snapshot['processing_policy']['native_experimental'] is True
    assert snapshot['scientific_status'] == 'EXPERIMENTAL'
    assert snapshot['parameters']['threshold'] == 3.5
    assert snapshot['events'][0]['latitude'] == pytest.approx(-38.6997)
    assert hashlib.sha256(path.read_bytes()).digest() == original_hash


def test_native_candidate_mode_never_bypasses_invalid_required_data(tmp_path):
    snapshot = analyze_shared_detection(native_candidate_archive(tmp_path, invalid_gps=True))
    assert snapshot['status'] == 'BLOCKED_INVALID'
    assert snapshot['events'] == [] and snapshot['event_count'] is None
    assert snapshot['processing_policy']['detection_allowed'] is False


def test_unfinished_native_capture_is_not_scored(tmp_path, monkeypatch):
    from src.loader import load_trip
    path = native_candidate_archive(tmp_path)
    trip = load_trip(path)
    trip.metadata['state'] = 'INCOMPLETE'
    monkeypatch.setattr('src.analyzer.load_trip', lambda _: trip)
    snapshot = analyze_shared_detection(path)
    assert snapshot['event_count'] is None and snapshot['events'] == []
    assert 'INCOMPLETE_NATIVE_CAPTURE' in snapshot['processing_policy']['reasons']


def test_no_candidates_can_be_placed_inside_a_gps_interruption(tmp_path):
    snapshot = analyze_shared_detection(native_candidate_archive(tmp_path, gps_gap=True))
    assert snapshot['status'] == 'EVALUATED'
    assert not any(3 < event['seconds_elapsed'] < 9 for event in snapshot['events'])


def test_public_projection_filters_invalid_locations_and_blocked_candidates():
    valid = {'event_id': 'EVT-1', 'latitude': -38.7, 'longitude': -72.6,
             'severity': 'MEDIA', 'event_score': 4, 'email': 'never-public@example.invalid'}
    snapshot = {'status': 'EVALUATED', 'processing_policy': {'detection_allowed': True},
                'events': [valid, {**valid, 'latitude': float('nan')}, {**valid, 'longitude': 200}]}
    features, _ = map_features('trip', {'shared_detection': snapshot})
    assert len(features) == 1
    properties = features[0]['properties']
    assert properties['kind'] == 'candidate' and properties['status'] == 'PENDING_REVIEW'
    assert properties['scientific_status'] == 'EXPERIMENTAL'
    assert 'email' not in properties
    snapshot['status'] = 'BLOCKED_INVALID'
    assert map_features('trip', {'shared_detection': snapshot})[0] == []


def test_upload_publishes_candidates_for_all_accounts_and_refresh_replaces_them(central, tmp_path):
    app, store, token, analyst, viewer, storage = central
    path = native_candidate_archive(tmp_path)
    with TestClient(app, headers={'Authorization': f'Bearer {token(viewer)}'}) as client:
        job = client.post('/v1/jobs', files={'file': (path.name, path.read_bytes(), 'application/zip')}).json()['job_id']
        assert await_job(client, job)['status'] == 'COMPLETED'
        inspection = client.get(f'/v1/jobs/{job}/result').json()
        assert inspection['detection']['status'] == 'NOT_EVALUATED'
        shared = client.get('/v1/map').json()
        candidates = [f for f in shared['features'] if f['properties']['kind'] == 'candidate']
        assert candidates and shared['detection_summary']['evaluated_trips'] == 1
        assert client.post(f'/v1/jobs/{job}/shared-detections').status_code == 403
        client.headers['Authorization'] = f'Bearer {token(analyst)}'
        assert client.get('/v1/map').json()['features'] == shared['features']
        assert client.get(f'/v1/jobs/{job}/archive').status_code == 404
        for _ in range(2):
            response = client.post(f'/v1/jobs/{job}/shared-detections')
            assert response.status_code == 200 and response.json()['status'] == 'EVALUATED'
        assert client.get('/v1/map').json()['features'] == shared['features']
        assert client.get(f'/v1/jobs/{job}/result').json() == inspection
        (storage / job / 'input.zip').unlink()
        assert client.post(f'/v1/jobs/{job}/shared-detections').status_code == 410
        assert client.get('/v1/map').json()['features'] == shared['features']
    with TestClient(app, headers={'Authorization': f'Bearer {token(viewer)}'}) as client:
        assert client.get('/v1/map').json()['features'] == shared['features']


def test_failed_candidate_analysis_does_not_discard_a_valid_inspection(central, tmp_path, monkeypatch):
    app, _, token, _, viewer, _ = central
    path = native_candidate_archive(tmp_path)
    def failed(_):
        raise RuntimeError('synthetic failure')
    monkeypatch.setattr('src.central_api.analyze_shared_detection', failed)
    with TestClient(app, headers={'Authorization': f'Bearer {token(viewer)}'}) as client:
        job = client.post('/v1/jobs', files={'file': (path.name, path.read_bytes(), 'application/zip')}).json()['job_id']
        assert await_job(client, job)['status'] == 'COMPLETED'
        assert client.get(f'/v1/jobs/{job}/result').status_code == 200
        shared = client.get('/v1/map').json()
        assert shared['detection_summary']['failed_trips'] == 1
        assert not any(f['properties']['kind'] == 'candidate' for f in shared['features'])


def test_candidate_refresh_uses_the_same_bounded_worker_as_uploads(central, identities, tmp_path, monkeypatch):
    _, store, token, _, _, storage = central
    verifier, *_ = identities
    app = create_central_app(store, verifier, storage, max_pending=1)
    entered, release = Event(), Event()
    path = native_candidate_archive(tmp_path)
    with TestClient(app, headers={'Authorization': f'Bearer {token()}'}) as client:
        job = client.post('/v1/jobs', files={'file': (path.name, path.read_bytes(), 'application/zip')}).json()['job_id']
        assert await_job(client, job)['status'] == 'COMPLETED'
        def slow_analysis(_):
            entered.set()
            assert release.wait(10)
            return {'status': 'NOT_EVALUATED'}
        monkeypatch.setattr('src.central_api.analyze_shared_detection', slow_analysis)
        with ThreadPoolExecutor(max_workers=1) as requests:
            future = requests.submit(client.post, f'/v1/jobs/{job}/shared-detections')
            try:
                assert entered.wait(5)
                assert client.post(f'/v1/jobs/{job}/shared-detections').status_code == 429
                replay = client.post('/v1/jobs', files={'file': ('trip.zip', path.read_bytes(), 'application/zip')})
                assert replay.status_code == 200 and replay.json()['job_id'] == job
                from test_api import capture_bytes
                assert client.post('/v1/jobs', files={'file': ('new.zip', capture_bytes(), 'application/zip')}).status_code == 429
            finally:
                release.set()
            assert future.result().status_code == 200
