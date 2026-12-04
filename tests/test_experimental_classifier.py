import json

import numpy as np
import pytest
from fastapi.testclient import TestClient

from src.experimental_classifier import CandidateClassifier, WindowUnavailable, load_model
from src.gps import prepare_gps
from src.loader import load_trip
from src.shared_detection import analyze_shared_detection
from src.shared_map import classification_properties, map_features
from test_shared_detection import native_candidate_archive
from test_api import await_job
from test_central_api import central


@pytest.fixture
def model_capture(tmp_path):
    return native_candidate_archive(tmp_path, duration=20, model_sensors=True)


def test_health_reports_default_active_model_without_exposing_weights(central,monkeypatch):
    monkeypatch.delenv('VIAL_EXPERIMENTAL_CLASSIFIER',raising=False)
    with TestClient(central[0]) as client:
        response=client.get('/health')
        assert response.status_code==200
        assert response.json()['prediction_model']=={'enabled':True,'version':'mv-event-context-20261202-r1'}
        assert 'support_vectors' not in response.text and 'features' not in response.text


def test_model_runs_by_default_and_does_not_replace_v0_candidates(model_capture, monkeypatch):
    monkeypatch.delenv('VIAL_EXPERIMENTAL_CLASSIFIER', raising=False)
    snapshot = analyze_shared_detection(model_capture)
    assert snapshot['classification']['status'] == 'EVALUATED'
    assert snapshot['classification']['classified_count'] >= 1
    assert snapshot['parameters']['threshold'] == 3.5
    classified = [event for event in snapshot['events'] if event.get('classification', {}).get('status') == 'CLASSIFIED']
    assert classified and classified[0]['classification']['proposed_event_type'] in {'BACHE', 'LOMO_DE_TORO'}
    assert classified[0]['classification']['reference_center_seconds'] == pytest.approx(classified[0]['seconds_elapsed']+2)
    assert classified[0]['classification']['event_presence_confirmed'] is False
    monkeypatch.setenv('VIAL_EXPERIMENTAL_CLASSIFIER', '0')
    baseline = analyze_shared_detection(model_capture)
    assert snapshot['event_count'] == baseline['event_count']
    assert [{k:v for k,v in e.items() if k!='classification'} for e in snapshot['events']] == baseline['events']


def test_incomplete_sensors_leave_the_original_candidate_visible(tmp_path, monkeypatch):
    monkeypatch.delenv('VIAL_EXPERIMENTAL_CLASSIFIER', raising=False)
    snapshot = analyze_shared_detection(native_candidate_archive(tmp_path))
    assert snapshot['classification']['reason'] == 'MISSING_REQUIRED_SENSORS'
    assert snapshot['events'] and snapshot['classification']['classified_count'] == 0
    features, _ = map_features('trip', {'shared_detection': snapshot})
    assert features and all(f['properties']['event_type']=='POSSIBLE_POTHOLE' for f in features)


def test_classification_does_not_read_human_labels(model_capture):
    trip = load_trip(model_capture); gps = prepare_gps(trip.sensors['gps'])
    a = CandidateClassifier(trip, gps).classify(6)
    trip.sensors['annotation']['event_type'] = 'arbitrary-human-label'
    b = CandidateClassifier(trip, gps).classify(6)
    assert a == b
    assert 'arbitrary' not in json.dumps(b)


def test_invalid_quality_never_runs_model(tmp_path, monkeypatch):
    def unexpected(*_):
        raise AssertionError('model must not see invalid capture')
    monkeypatch.setattr('src.shared_detection.classify_candidates', unexpected)
    snapshot = analyze_shared_detection(native_candidate_archive(tmp_path, invalid_gps=True))
    assert snapshot['status']=='BLOCKED_INVALID' and snapshot['events']==[]


def test_clock_translation_cannot_cross_sensor_gap_or_end(model_capture):
    trip=load_trip(model_capture);gps=prepare_gps(trip.sensors['gps'])
    with pytest.raises(WindowUnavailable,match='INCOMPLETE_SENSOR_WINDOW'):
        CandidateClassifier(trip,gps).classify(18)
    frame=trip.sensors['gyroscope']
    trip.sensors['gyroscope']=frame[~frame.seconds_elapsed.between(7,9)]
    with pytest.raises(WindowUnavailable,match='INCOMPLETE_SENSOR_WINDOW'):
        CandidateClassifier(trip,gps).classify(6)


def test_missing_measured_speed_or_gps_gap_is_not_imputed(model_capture):
    trip=load_trip(model_capture);gps=prepare_gps(trip.sensors['gps'])
    gps=gps[~gps.seconds_elapsed.between(7,9)]
    with pytest.raises(WindowUnavailable,match='INCOMPLETE_GPS_WINDOW'):
        CandidateClassifier(trip,gps).classify(6)


def test_model_integrity_failure_preserves_inspection_and_candidates(model_capture,tmp_path,monkeypatch):
    broken=tmp_path/'model.json';broken.write_text('{}')
    monkeypatch.setattr('src.experimental_classifier.MODEL_PATH',broken)
    load_model.cache_clear()
    try:
        snapshot=analyze_shared_detection(model_capture)
        assert snapshot['classification']['status']=='UNAVAILABLE'
        assert snapshot['event_count']>0 and snapshot['events']
        assert snapshot['status']=='EVALUATED'
    finally:
        load_model.cache_clear()


def test_legacy_input_cannot_be_guessed_as_native_linear_acceleration(model_capture):
    trip=load_trip(model_capture);trip.metadata['schema_version']='legacy'
    with pytest.raises(WindowUnavailable,match='UNSUPPORTED_CAPTURE_PROFILE'):
        CandidateClassifier(trip,prepare_gps(trip.sensors['gps']))


def test_projection_keeps_only_coarse_validated_fields():
    prediction={'status':'CLASSIFIED','proposed_event_type':'LOMO_DE_TORO','model_version':'mv-event-context-20261202-r1',
                'signal_context':'TRANQUILA_PROVISIONAL','email':'not-shared@example.invalid',
                'score':.98,'event_presence_confirmed':True,'private_signal':[1,2,3]}
    projected=classification_properties(prediction)
    assert projected['proposed_event_type']=='LOMO_DE_TORO' and projected['event_presence_confirmed'] is False
    assert not {'email','score','private_signal'} & set(projected)
    assert classification_properties({**prediction,'model_version':'<invalid>'})['status']=='NOT_EVALUATED'
    assert classification_properties({**prediction,'proposed_event_type':'NORMAL'})['status']=='NOT_EVALUATED'


def test_authenticated_upload_and_refresh_expose_predictions_without_changing_inspection(central,model_capture,monkeypatch):
    monkeypatch.delenv('VIAL_EXPERIMENTAL_CLASSIFIER', raising=False)
    app,store,token,analyst,viewer,_=central
    with TestClient(app,headers={'Authorization':f'Bearer {token(viewer)}'}) as client:
        response=client.post('/v1/jobs',files={'file':(model_capture.name,model_capture.read_bytes(),'application/zip')})
        assert response.status_code==202
        job=response.json()['job_id'];assert await_job(client,job)['status']=='COMPLETED'
        inspection=client.get(f'/v1/jobs/{job}/result').json()
        data=client.get(f'/v1/jobs/{job}/predictions').json()
        assert data['classification']['classified_count']>=1
        assert 'gps_fixes' not in data and 'sensors' not in data
        features=client.get('/v1/map').json()['features']
        classified=[f for f in features if f['properties'].get('classification',{}).get('status')=='CLASSIFIED']
        assert classified and classified[0]['properties']['status']=='PENDING_REVIEW'
        assert client.post(f'/v1/jobs/{job}/shared-detections').status_code==403
        client.headers['Authorization']=f'Bearer {token(analyst)}'
        assert client.get(f'/v1/jobs/{job}/predictions').status_code==200
        client.headers['Authorization']=f'Bearer {token(analyst, app_metadata={})}'
        assert client.get(f'/v1/jobs/{job}/predictions').status_code==404
        client.headers['Authorization']=f'Bearer {token(analyst)}'
        assert client.post(f'/v1/jobs/{job}/shared-detections').status_code==200
        assert client.get(f'/v1/jobs/{job}/result').json()==inspection
        client.headers.clear();assert client.get(f'/v1/jobs/{job}/predictions').status_code==401
