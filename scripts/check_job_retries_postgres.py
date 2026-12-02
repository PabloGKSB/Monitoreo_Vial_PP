"""Synthetic migration/admission/claim checks, restricted to a fresh local test DB."""
import argparse
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime, timedelta, timezone
from importlib import import_module
import json
from pathlib import Path
from uuid import UUID, uuid4

from alembic.migration import MigrationContext
from alembic.operations import Operations
from sqlalchemy import func, inspect, select, text
from sqlalchemy.exc import IntegrityError

from src.auth import Identity
from src.database import CentralStore, PendingCapacityExceeded, UploadQuotaExceeded, database_engine, jobs, metadata, users


def check_store(engine):
    """Only a caller-owned empty disposable DB; never inspects production."""
    if inspect(engine).has_table('jobs',schema='vial' if engine.dialect.name=='postgresql' else None):
        raise ValueError('A fresh empty disposable database is required')
    if engine.dialect.name=='postgresql':
        with engine.begin() as c:
            c.execute(text('CREATE SCHEMA vial'))
    metadata.create_all(engine)
    store=CentralStore(engine)
    revision=import_module('migrations.versions.0003_job_retries')
    schema='vial' if engine.dialect.name=='postgresql' else None
    def migration(method):
        with engine.begin() as c,Operations.context(MigrationContext.configure(c)):
            getattr(revision,method)()
    def record(digest='1'*64):
        now=datetime.now(timezone.utc).isoformat()
        return {'job_id':str(uuid4()),'status':'QUEUED','filename':'synthetic.zip',
                'created_at':now,'updated_at':now,'upload_bytes':4,'sha256':digest}
    # Emulate the pre-0003 schema and prove duplicates are not deleted silently.
    migration('downgrade')
    seed=Identity(uuid4(),'https://queue-fixture.invalid/auth/v1');a,b=uuid4(),uuid4()
    with engine.begin() as c:
        c.execute(users.insert().values(id=seed.user_id,issuer=seed.issuer))
        now=datetime.now(timezone.utc)
        for number,identifier in enumerate([a,b]):
            c.execute(jobs.insert().values(id=identifier,owner_id=seed.user_id,status='COMPLETED',filename='synthetic.zip',
                created_at=now+timedelta(seconds=number),updated_at=now,upload_bytes=4,sha256='0'*64,
                result={'preserved':number}))
    # A pending job blocks migration before any column/index changes.
    with engine.begin() as c:
        c.execute(jobs.update().where(jobs.c.id==b).values(status='PROCESSING'))
    try:
        migration('upgrade')
        raise AssertionError('Migration accepted an undrained job')
    except RuntimeError as exc:
        assert 'Drain' in str(exc)
    with engine.begin() as c:
        assert c.scalar(select(func.count()).select_from(jobs))==2
        c.execute(jobs.update().where(jobs.c.id==b).values(status='COMPLETED'))
    migration('upgrade')
    assert {'uq_jobs_owner_sha_active','ix_jobs_queue'} <= {i['name'] for i in inspect(engine).get_indexes('jobs',schema=schema)}
    with engine.connect() as c:
        preserved=c.execute(select(jobs).order_by(jobs.c.created_at)).mappings().all()
        assert len(preserved)==2 and [r['id'] for r in preserved]==[a,b]
        assert [r['replay_canonical'] for r in preserved]==[True,False]
        assert all(r['status']=='COMPLETED' for r in preserved)
        assert [r['result'] for r in preserved]==[{'preserved':0},{'preserved':1}]
    assert store.find_replay(seed,'0'*64)['job_id']==str(a)
    assert len(store.list_jobs(seed.user_id,10,0))==2
    assert store.get_job(b,seed.user_id)['status']=='COMPLETED'
    owner=Identity(uuid4(),seed.issuer);other=Identity(uuid4(),seed.issuer)
    with ThreadPoolExecutor(max_workers=2) as pool:
        results=list(pool.map(lambda _:store.create_job(owner,record(),max_jobs_24h=1),range(2)))
    assert sorted(replay for _,replay in results)==[False,True]
    identifier=UUID(results[0][0]['job_id'])
    assert {r['job_id'] for r,_ in results}=={str(identifier)}
    try:
        store.create_job(owner,record('2'*64),max_jobs_24h=1)
        raise AssertionError('Quota not enforced')
    except UploadQuotaExceeded:
        pass
    other_record,replayed=store.create_job(other,record())
    assert not replayed and other_record['job_id']!=str(identifier)
    assert store.get_job(identifier,other.user_id) is None
    with ThreadPoolExecutor(max_workers=2) as pool:
        claims=list(pool.map(lambda _:store.mark_processing(identifier,owner.user_id),range(2)))
    assert sorted(claims)==[False,True]
    store.requeue_interrupted()
    assert store.get_job(identifier,owner.user_id)['status']=='QUEUED'
    store.fail(identifier,owner.user_id,{'code':'SYNTHETIC_FAILURE'})
    retried,replayed=store.create_job(owner,record())
    assert not replayed and retried['job_id']!=str(identifier)
    try:
        with engine.begin() as c:
            c.execute(jobs.insert().values(id=uuid4(),owner_id=other.user_id,status='QUEUED',filename='duplicate.zip',
                created_at=datetime.now(timezone.utc),updated_at=datetime.now(timezone.utc),upload_bytes=4,sha256='1'*64))
        raise AssertionError('Partial uniqueness absent')
    except IntegrityError:
        pass
    store.fail(UUID(retried['job_id']),owner.user_id,{'code':'SYNTHETIC_END'})
    store.fail(UUID(other_record['job_id']),other.user_id,{'code':'SYNTHETIC_END'})
    def admit(_):
        try:
            store.create_job(Identity(uuid4(),seed.issuer),record('3'*64),max_pending=1)
            return 'accepted'
        except PendingCapacityExceeded:
            return 'full'
    with ThreadPoolExecutor(max_workers=2) as pool:
        assert sorted(pool.map(admit,range(2)))==['accepted','full']
    return {'dialect':engine.dialect.name,'migration_preserves_completed_duplicates':True,
            'oldest_completed_is_canonical':True,'migration_requires_drained_jobs':True,
            'same_owner_concurrent_replay':True,'owner_isolation':True,'quota_not_charged_on_replay':True,
            'atomic_single_claim':True,'restart_requeues_same_job':True,'failed_retry_new_job':True,
            'partial_unique_index_enforced':True,'global_capacity_race_serialized':True,
            'scope':'Synthetic store/index/migration; no Auth, PostGIS or production validation'}


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--url-file',type=Path,required=True)
    parser.add_argument('--report',type=Path,required=True)
    args=parser.parse_args()
    engine=database_engine(args.url_file.read_text(encoding='utf-8').strip())
    if engine.url.host not in {'127.0.0.1','localhost'} or not engine.url.database.startswith('vial_queue_test_'):
        raise SystemExit('Only a loopback vial_queue_test_* disposable database is allowed')
    try:
        result=check_store(engine)
        args.report.write_text(json.dumps(result,indent=2),encoding='utf-8')
        print(json.dumps(result))
    finally:
        engine.dispose()


if __name__=='__main__':
    main()
