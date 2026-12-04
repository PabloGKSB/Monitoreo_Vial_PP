from fastapi.testclient import TestClient
import pytest

from test_api import await_job
from test_central_api import central, upload
from src.shared_map import map_features


def test_shared_marks_never_invent_locations_or_publish_system_events():
    result = {'gps_fixes': [{'seconds_elapsed': 1, 'latitude': -38.7, 'longitude': -72.6}],
              'annotations': [{'seconds_elapsed': 1, 'event_type': 'MONITOREO_INICIO'},
                              {'seconds_elapsed': 1, 'event_type': 'BACHE'},
                              {'seconds_elapsed': 20, 'event_type': 'BACHE'}]}
    features, omitted = map_features('capture', result)
    assert len(features) == 1 and omitted == 1
    assert features[0]['properties']['status'] == 'REPORTED'
    assert features[0]['geometry']['coordinates'] == [-72.6, -38.7]


@pytest.mark.parametrize('metadata', [None, {}, {'vial_role': 'admin'}, 'analyst'])
def test_untrusted_or_unknown_role_never_grants_analysis(identities, metadata):
    verifier, token, *_ = identities
    identity = verifier.verify(token(app_metadata=metadata, user_metadata={'vial_role': 'analyst'}))
    assert identity.app_role == 'user'
    assert not identity.can_analyze


def test_viewer_uploads_and_reads_shared_routes_but_cannot_use_v0(central):
    app, _, token, analyst, viewer, _ = central
    with TestClient(app) as client:
        assert client.get('/v1/map').status_code == 401
        client.headers['Authorization'] = f'Bearer {token(analyst)}'
        job = upload(client, token(analyst)).json()['job_id']
        await_job(client, job)
        client.headers['Authorization'] = f'Bearer {token(viewer)}'
        assert client.get('/v1/me').json()['permissions']['analyze_v0'] is False
        shared = client.get('/v1/map').json()
        assert any(feature['properties']['kind'] == 'route' for feature in shared['features'])
        assert any(feature['properties']['kind'] == 'report' for feature in shared['features'])
        assert 'owner_id' not in str(shared) and 'filename' not in str(shared) and 'email' not in str(shared)
        assert client.get(f'/v1/jobs/{job}/archive').status_code == 404
        assert client.get(f'/v1/jobs/{job}/result').status_code == 404
        for suffix in ('', '/events.csv', '/map.html', '/events/EVT-0001/signal'):
            assert client.post(f'/v1/jobs/{job}/analysis{suffix}', json={'threshold':3.5,'segment_meters':20}).status_code == 403
        other = upload(client, token(viewer)).json()['job_id']
        assert await_job(client, other)['status'] == 'COMPLETED'
        client.headers['Authorization'] = f'Bearer {token(analyst)}'
        assert client.get(f'/v1/jobs/{other}/result').status_code == 200
        assert client.post(f'/v1/jobs/{other}/analysis', json={'threshold':3.5,'segment_meters':20}).status_code == 200
        assert client.get(f'/v1/jobs/{other}').json()['archive_download_allowed'] is False
        assert client.get(f'/v1/jobs/{other}/archive').status_code == 404
        first = client.get('/v1/map?limit=1').json()
        second = client.get('/v1/map?limit=1&offset=1').json()
        assert first['next_offset'] == 1 and second['next_offset'] is None
        assert first['features'][0]['properties']['trip_ref'] != second['features'][0]['properties']['trip_ref']
