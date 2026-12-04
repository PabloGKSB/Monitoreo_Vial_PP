import hashlib
import io
from concurrent.futures import ThreadPoolExecutor
from threading import Event
from zipfile import ZipFile

from fastapi.testclient import TestClient
import pandas as pd
import numpy as np
import pytest

from src.analyzer import TripAnalyzer
from src.config import AnalysisConfig
from src.central_api import create_central_app
from src.v0_web import V0Workspace
from test_analyzer import _trip_zip
from test_api import await_job
from test_central_api import central, upload

PARAMETERS = {"threshold": 2.5, "segment_meters": 20}


def legacy_job(client, tmp_path):
    path = tmp_path / "synthetic_trip.zip"
    _trip_zip(path)
    response = client.post('/v1/jobs', files={'file': (path.name, path.read_bytes(), 'application/zip')})
    assert response.status_code == 202
    job = response.json()['job_id']
    assert await_job(client, job)['status'] == 'COMPLETED'
    return job, path


def test_workspace_reuses_original_v0_and_preserves_original_and_inspection(central, tmp_path):
    app, store, token, owner, _, storage = central
    with TestClient(app, headers={'Authorization': f'Bearer {token(owner)}'}) as client:
        job, path = legacy_job(client, tmp_path)
        before = client.get(f'/v1/jobs/{job}/result').json()
        expected = TripAnalyzer(AnalysisConfig(detector_threshold=2.5)).analyze(path)
        response = client.post(f'/v1/jobs/{job}/analysis', json=PARAMETERS)
        assert response.status_code == 200, response.text
        data = response.json()
        assert data['summary'] == expected.summary
        assert data['parameters'] == PARAMETERS
        assert data['events_total'] == len(expected.events) > 0
        assert len(data['segments']) == len(expected.segments)
        assert data['events'][0]['event_id'] == expected.events.iloc[0].event_id
        assert client.get(f'/v1/jobs/{job}/result').json() == before
        assert hashlib.sha256((storage / job / 'input.zip').read_bytes()).digest() == hashlib.sha256(path.read_bytes()).digest()
        event = data['events'][0]
        signal = client.post(f'/v1/jobs/{job}/analysis/events/{event["event_id"]}/signal', json=PARAMETERS).json()
        assert signal['acceleration']
        assert signal['gyroscope'] == []
        assert all(abs(row['seconds_elapsed'] - event['seconds_elapsed']) <= 5 for row in signal['acceleration'])
        assert all(row['continuous_block'] is not None for row in signal['acceleration'])
        csv = client.post(f'/v1/jobs/{job}/analysis/events.csv', json=PARAMETERS)
        assert csv.status_code == 200
        assert len(pd.read_csv(io.StringIO(csv.text))) == len(expected.events)
        html = client.post(f'/v1/jobs/{job}/analysis/map.html', json=PARAMETERS)
        assert html.status_code == 200
        assert 'attachment' in html.headers['content-disposition']
        assert html.headers['content-security-policy'] == 'sandbox'
        assert 'openstreetmap.org' in html.text
        changed = client.post(f'/v1/jobs/{job}/analysis', json={'threshold': 8, 'segment_meters': 100}).json()
        assert changed['parameters'] == {'threshold': 8, 'segment_meters': 100}
        assert changed['events_total'] <= data['events_total']


def test_native_capture_keeps_annotations_and_never_enables_detection(central):
    app, _, token, owner, _, _ = central
    with TestClient(app, headers={'Authorization': f'Bearer {token(owner)}'}) as client:
        job = upload(client, token(owner)).json()['job_id']
        await_job(client, job)
        response = client.post(f'/v1/jobs/{job}/analysis', json=PARAMETERS)
        assert response.status_code == 200, response.text
        data = response.json()
        assert data['summary']['analysis_mode'] == 'native_inspection'
        assert data['summary']['event_count'] is None
        assert not data['summary']['processing_policy']['detection_allowed']
        assert data['events'] == [] and data['segments'] == []
        assert data['annotations']
        assert data['quality']['sensors']['accelerometer']['gaps']
        assert len(data['trajectory']['features']) == 2
        assert client.post(f'/v1/jobs/{job}/analysis/events/EVT-0001/signal', json=PARAMETERS).status_code == 404


def test_signal_includes_gyroscope_magnitude_and_preserves_sensor_interruptions(central, tmp_path):
    app, _, token, _, _, _ = central
    path = tmp_path / 'with_gyro.zip'
    _trip_zip(path)
    elapsed = np.r_[np.arange(1, 4, .1), np.arange(6, 11, .1)]
    gyro = pd.DataFrame({'seconds_elapsed': elapsed, 'x': 3., 'y': 4., 'z': 0.})
    with ZipFile(path, 'a') as archive:
        archive.writestr('Gyroscope.csv', gyro.to_csv(index=False))
    with TestClient(app, headers={'Authorization': f'Bearer {token()}'}) as client:
        job = client.post('/v1/jobs', files={'file': (path.name, path.read_bytes(), 'application/zip')}).json()['job_id']
        await_job(client, job)
        data = client.post(f'/v1/jobs/{job}/analysis', json=PARAMETERS).json()
        event = data['events'][0]['event_id']
        response = client.post(f'/v1/jobs/{job}/analysis/events/{event}/signal', json=PARAMETERS)
        assert response.status_code == 200
        rows = response.json()['gyroscope']
        assert rows and all(row['magnitude'] == 5 for row in rows)
        assert len({row['continuous_block'] for row in rows}) == 2


def test_workspace_cache_never_bypasses_owner_or_archive_checks(central, tmp_path, monkeypatch):
    app, _, token, owner, other, storage = central
    calls = []
    original = TripAnalyzer.analyze
    def analyze(self, path, **kwargs):
        if not kwargs.get('experimental_native'):
            calls.append(True)
        return original(self, path, **kwargs)
    monkeypatch.setattr(TripAnalyzer, 'analyze', analyze)
    with TestClient(app, headers={'Authorization': f'Bearer {token(owner)}'}) as client:
        job, _ = legacy_job(client, tmp_path)
        for suffix in ('', '/events.csv', '/map.html'):
            assert client.post(f'/v1/jobs/{job}/analysis{suffix}', json=PARAMETERS).status_code == 200
        assert len(calls) == 1
        client.headers['Authorization'] = f'Bearer {token(other)}'
        for suffix in ('', '/events.csv', '/map.html', '/events/EVT-0001/signal'):
            assert client.post(f'/v1/jobs/{job}/analysis{suffix}', json=PARAMETERS).status_code == 403
        assert len(calls) == 1
        client.headers.pop('Authorization')
        assert client.post(f'/v1/jobs/{job}/analysis', json=PARAMETERS).status_code == 401
        client.headers['Authorization'] = f'Bearer {token(owner)}'
        (storage / job / 'input.zip').unlink()
        assert client.post(f'/v1/jobs/{job}/analysis', json=PARAMETERS).status_code == 410
        assert len(calls) == 1


@pytest.mark.parametrize('parameters', [
    {'threshold': 1, 'segment_meters': 20}, {'threshold': 8.1, 'segment_meters': 20},
    {'threshold': 3.5, 'segment_meters': 9}, {'threshold': 3.5, 'segment_meters': 21},
    {'threshold': 3.5, 'segment_meters': 101}, {'threshold': 3.5, 'segment_meters': True},
    {'threshold': 3.5, 'segment_meters': 20, 'detection_allowed': True},
])
def test_analysis_parameters_are_bounded_and_cannot_override_processing_policy(central, parameters):
    app, _, token, _, _, _ = central
    with TestClient(app, headers={'Authorization': f'Bearer {token()}'}) as client:
        response = client.post('/v1/jobs/00000000-0000-4000-8000-000000000001/analysis', json=parameters)
        assert response.status_code == 422


def test_analysis_and_uploads_share_bounded_worker_capacity(central, identities, monkeypatch, tmp_path):
    _, store, token, _, _, storage = central
    verifier, _, _, _ = identities
    app = create_central_app(store, verifier, storage, max_pending=1)
    entered, release = Event(), Event()
    def slow_analysis(self, *args):
        entered.set()
        assert release.wait(10)
        return {'finished': True}
    with TestClient(app, headers={'Authorization': f'Bearer {token()}'}) as client:
        job, _ = legacy_job(client, tmp_path)
        monkeypatch.setattr(V0Workspace, 'execute', slow_analysis)
        with ThreadPoolExecutor(max_workers=1) as requests:
            pending = requests.submit(client.post, f'/v1/jobs/{job}/analysis', json=PARAMETERS)
            try:
                assert entered.wait(5)
                assert client.post(f'/v1/jobs/{job}/analysis', json=PARAMETERS).status_code == 429
                assert upload(client, token()).status_code == 429
            finally:
                release.set()
            assert pending.result().status_code == 200
