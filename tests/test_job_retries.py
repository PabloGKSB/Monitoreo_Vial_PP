from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timezone
import hashlib
from threading import Event
from uuid import UUID, uuid4

from fastapi.testclient import TestClient
import pytest
from sqlalchemy import func, select
from sqlalchemy.exc import IntegrityError

from src.auth import Identity
from src.central_api import create_central_app
from src.database import CentralStore, database_engine, jobs, metadata, trips
from test_api import await_job, capture_bytes


@pytest.fixture
def retry_store(tmp_path):
    engine=database_engine(f'sqlite:///{tmp_path / "retry.db"}',test_backend=True)
    metadata.create_all(engine)
    yield CentralStore(engine)
    engine.dispose()


def test_same_owner_repeat_does_not_consume_quota_or_duplicate_files(retry_store,tmp_path,identities):
    verifier,token,a,b=identities;root=tmp_path/'files';payload=capture_bytes()
    with TestClient(create_central_app(retry_store,verifier,root,max_jobs_24h=1)) as client:
        client.headers['Authorization']=f'Bearer {token(a)}'
        first=client.post('/v1/jobs',files={'file':('one.zip',payload)})
        assert first.status_code==202
        job=first.json()['job_id'];await_job(client,job)
        for _ in range(2):
            replay=client.post('/v1/jobs',files={'file':('renamed.zip',payload)})
            assert replay.status_code==200 and replay.headers['Idempotent-Replay']=='true'
            assert replay.json()['job_id']==job and replay.headers['Location']==f'/v1/jobs/{job}'
        assert len(client.get('/v1/jobs').json())==1 and len(list(root.glob('*/input.zip')))==1
        client.headers['Authorization']=f'Bearer {token(b)}'
        other=client.post('/v1/jobs',files={'file':('same.zip',payload)})
        assert other.status_code==202 and other.json()['job_id']!=job
        assert 'Idempotent-Replay' not in other.headers
        assert client.get(f'/v1/jobs/{job}/archive').status_code==404


def test_extended_export_is_verified_through_central_result(retry_store,tmp_path,identities):
    from test_capture_contract import extended_archive
    verifier,token,*_=identities
    payload=extended_archive(tmp_path).read_bytes()
    with TestClient(create_central_app(retry_store,verifier,tmp_path/'files')) as client:
        client.headers['Authorization']=f'Bearer {token()}'
        response=client.post('/v1/jobs',files={'file':('extended.zip',payload)})
        job=response.json()['job_id']
        assert await_job(client,job)['status']=='COMPLETED'
        result=client.get(f'/v1/jobs/{job}/result').json()
        assert result['summary']['verified_export_contract']['sha256_verified'] is True
        assert client.get(f'/v1/jobs/{job}/archive').content==payload


def test_concurrent_same_upload_and_pending_replay_use_one_capacity_slot(retry_store,tmp_path,identities,monkeypatch):
    import src.central_api as api
    verifier,token,a,_=identities;entered,release=Event(),Event();inspect=api.inspect_archive
    def slow(*args,**kwargs):
        entered.set();assert release.wait(10);return inspect(*args,**kwargs)
    monkeypatch.setattr(api,'inspect_archive',slow)
    app=create_central_app(retry_store,verifier,tmp_path/'files',max_pending=1)
    payload=capture_bytes()
    with TestClient(app) as client:
        client.headers['Authorization']=f'Bearer {token(a)}'
        try:
            with ThreadPoolExecutor(max_workers=2) as executor:
                responses=list(executor.map(lambda _:client.post('/v1/jobs',files={'file':('same.zip',payload)}),range(2)))
            assert sorted(r.status_code for r in responses)==[200,202]
            assert len({r.json()['job_id'] for r in responses})==1
            assert entered.wait(5)
            assert client.post('/v1/jobs',files={'file':('again.zip',payload)}).status_code==200
            assert client.post('/v1/jobs',files={'file':('different.zip',capture_bytes(invalid_gps=True))}).status_code==429
        finally:
            release.set()
        assert await_job(client,responses[0].json()['job_id'])['status']=='COMPLETED'
        assert len(list((tmp_path/'files').iterdir()))==1


def test_failed_job_can_be_retried_as_a_new_job(retry_store,tmp_path,identities):
    verifier,token,*_=identities;payload=capture_bytes(version='unsupported')
    with TestClient(create_central_app(retry_store,verifier,tmp_path/'files')) as client:
        client.headers['Authorization']=f'Bearer {token()}'
        a=client.post('/v1/jobs',files={'file':('bad.zip',payload)})
        assert await_job(client,a.json()['job_id'])['status']=='FAILED'
        b=client.post('/v1/jobs',files={'file':('bad.zip',payload)})
        assert b.status_code==202 and a.json()['job_id']!=b.json()['job_id']


def test_replay_restores_expired_original_without_reprocessing(retry_store,tmp_path,identities):
    verifier,token,*_=identities;root=tmp_path/'files';payload=capture_bytes()
    with TestClient(create_central_app(retry_store,verifier,root)) as client:
        client.headers['Authorization']=f'Bearer {token()}'
        a=client.post('/v1/jobs',files={'file':('one.zip',payload)});job=a.json()['job_id']
        await_job(client,job);(root/job/'input.zip').unlink()
        assert client.get(f'/v1/jobs/{job}/archive').status_code==404
        b=client.post('/v1/jobs',files={'file':('one.zip',payload)})
        assert b.status_code==200 and b.json()['job_id']==job
        assert client.get(f'/v1/jobs/{job}/archive').content==payload
        with retry_store.engine.connect() as c:
            assert c.scalar(select(func.count()).select_from(trips))==1


def test_corrupted_persisted_upload_is_not_processed_after_restart(retry_store,tmp_path,identities):
    verifier,token,a,_=identities;root=tmp_path/'files';job=uuid4();folder=root/str(job);folder.mkdir(parents=True)
    payload=capture_bytes();(folder/'input.zip').write_bytes(payload+b'changed')
    now=datetime.now(timezone.utc).isoformat()
    retry_store.create_job(Identity(a,verifier.issuer),{'job_id':str(job),'status':'PROCESSING','filename':'test.zip',
        'created_at':now,'updated_at':now,'upload_bytes':len(payload),'sha256':hashlib.sha256(payload).hexdigest()})
    with TestClient(create_central_app(retry_store,verifier,root)) as client:
        client.headers['Authorization']=f'Bearer {token()}'
        assert await_job(client,str(job))['status']=='FAILED'
        with retry_store.engine.connect() as c:
            assert c.scalar(select(func.count()).select_from(trips))==0


def test_unique_index_rejects_active_duplicates_and_allows_failed_history(retry_store,identities):
    verifier,_,a,_=identities;now=datetime.now(timezone.utc).isoformat()
    record={'job_id':str(uuid4()),'status':'QUEUED','filename':'one.zip','created_at':now,'updated_at':now,'upload_bytes':1,'sha256':'1'*64}
    retry_store.create_job(Identity(a,verifier.issuer),record)
    with pytest.raises(IntegrityError),retry_store.engine.begin() as c:
        c.execute(jobs.insert().values(id=uuid4(),owner_id=a,status='COMPLETED',filename='duplicate.zip',
            created_at=datetime.now(timezone.utc),updated_at=datetime.now(timezone.utc),upload_bytes=1,sha256='1'*64))
    retry_store.fail(UUID(record['job_id']),a,{'code':'test'})
    assert retry_store.create_job(Identity(a,verifier.issuer),{**record,'job_id':str(uuid4())})[1] is False
