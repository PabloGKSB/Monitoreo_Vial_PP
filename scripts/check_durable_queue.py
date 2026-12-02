"""Synthetic loopback-only crash/restart acceptance; never loads production env."""
import argparse
import hashlib
import json
from pathlib import Path
import socket
import subprocess
import sys
import time
from uuid import uuid4

ROOT=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(ROOT))


def child(folder,port,slow):
    import uvicorn
    import src.central_api as api
    from src.auth import SupabaseVerifier
    from src.database import CentralStore,database_engine,metadata
    config=json.loads((folder/'public-fixture.json').read_text(encoding='utf-8'))
    engine=database_engine(f'sqlite:///{folder / "synthetic.db"}',test_backend=True);metadata.create_all(engine)
    verifier=SupabaseVerifier('https://durable-fixture.invalid')
    verifier.keys.fetch_data=lambda:{'keys':[config['jwk']]}
    if slow:
        original=api.inspect_archive
        def pause(*args,**kwargs):
            (folder/'processing.marker').touch();time.sleep(120);return original(*args,**kwargs)
        api.inspect_archive=pause
    app=api.create_central_app(CentralStore(engine),verifier,folder/'archives')
    uvicorn.run(app,host='127.0.0.1',port=port,log_level='error',access_log=False)


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--child',action='store_true');parser.add_argument('--slow',action='store_true')
    parser.add_argument('--directory',type=Path);parser.add_argument('--port',type=int)
    args=parser.parse_args()
    if args.child:
        folder=args.directory.resolve()
        if not folder.is_relative_to(ROOT/'.api_local') or not folder.name.startswith('durable-'):
            raise SystemExit('Only a local disposable durable-* fixture directory is allowed')
        child(folder,args.port,args.slow);return
    import httpx
    import jwt
    from cryptography.hazmat.primitives.asymmetric import ec
    sys.path.insert(0,str(ROOT/'tests'))
    from test_api import capture_bytes
    folder=ROOT/'.api_local/backlog-20261130'/('durable-'+uuid4().hex[:10]);folder.mkdir(parents=True)
    key=ec.generate_private_key(ec.SECP256R1());public=json.loads(jwt.algorithms.ECAlgorithm.to_jwk(key.public_key()))
    public.update(kid='durable-fixture',alg='ES256',use='sig')
    (folder/'public-fixture.json').write_text(json.dumps({'jwk':public}),encoding='utf-8')
    now=int(time.time());owner=uuid4()
    token=jwt.encode({'sub':str(owner),'iss':'https://durable-fixture.invalid/auth/v1','aud':'authenticated',
        'role':'authenticated','iat':now,'exp':now+600},key,algorithm='ES256',headers={'kid':'durable-fixture'})
    with socket.socket() as s:
        s.bind(('127.0.0.1',0));port=s.getsockname()[1]
    origin=f'http://127.0.0.1:{port}';process=None;log=None
    def launch(slow):
        nonlocal process,log
        log=(folder/'server.log').open('a',encoding='utf-8')
        command=[sys.executable,'-m','scripts.check_durable_queue','--child','--directory',str(folder),'--port',str(port)]
        if slow:command.append('--slow')
        process=subprocess.Popen(command,cwd=ROOT,stdout=log,stderr=subprocess.STDOUT,
            creationflags=subprocess.CREATE_NO_WINDOW if sys.platform=='win32' else 0)
        for _ in range(200):
            try:
                if httpx.get(origin+'/health',timeout=1).status_code==200:return
            except httpx.HTTPError:pass
            if process.poll() is not None:raise RuntimeError('Synthetic API failed to start; inspect server.log')
            time.sleep(.05)
        raise RuntimeError('Synthetic API startup timed out')
    def stop():
        if process is not None and process.poll() is None:process.kill();process.wait(timeout=10)
        if log is not None:log.close()
    try:
        launch(True);payload=capture_bytes()
        with httpx.Client(base_url=origin,headers={'Authorization':'Bearer '+token},timeout=15) as client:
            response=client.post('/v1/jobs',files={'file':('synthetic.zip',payload)})
            assert response.status_code==202
            identifier=response.json()['job_id']
            for _ in range(200):
                if (folder/'processing.marker').exists():break
                time.sleep(.05)
            assert (folder/'processing.marker').exists()
            assert client.get(f'/v1/jobs/{identifier}').json()['status']=='PROCESSING'
        stop()  # Abruptly kill the process after 202 and persisted PROCESSING.
        launch(False)
        with httpx.Client(base_url=origin,headers={'Authorization':'Bearer '+token},timeout=15) as client:
            for _ in range(300):
                record=client.get(f'/v1/jobs/{identifier}').json()
                if record['status'] in {'COMPLETED','FAILED'}:break
                time.sleep(.05)
            assert record['status']=='COMPLETED' and record['job_id']==identifier
            assert client.get(f'/v1/jobs/{identifier}/archive').content==payload
            replay=client.post('/v1/jobs',files={'file':('again.zip',payload)})
            assert replay.status_code==200 and replay.json()['job_id']==identifier
            assert len(client.get('/v1/jobs').json())==1
        result={'synthetic_only':True,'loopback_only':True,'accepted_202_before_crash':True,
            'processing_interrupted_by_real_process_kill':True,'same_job_completed_after_restart':True,
            'archive_sha256':hashlib.sha256(payload).hexdigest(),'replay_200_same_job':True,'retained_job_count':1,
            'production_access':False}
        (folder/'report.json').write_text(json.dumps(result,indent=2),encoding='utf-8')
        print(json.dumps({'report':str(folder/'report.json'),**result}))
    finally:stop()


if __name__=='__main__':main()
