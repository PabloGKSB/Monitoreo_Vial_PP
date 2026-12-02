from http.server import ThreadingHTTPServer
from threading import Thread
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import pytest

from src.storage_bootstrap import MaintenanceHandler, prepare_probe


def test_probe_survives_repeated_startup_without_replacing_its_contents(tmp_path):
    assert prepare_probe(tmp_path)['existing_probe'] is False
    before = (tmp_path / '.vial-volume-probe').read_bytes()
    assert prepare_probe(tmp_path)['existing_probe'] is True
    assert (tmp_path / '.vial-volume-probe').read_bytes() == before


def test_invalid_existing_probe_is_preserved_and_refuses_startup(tmp_path):
    probe = tmp_path / '.vial-volume-probe'
    probe.write_text('unexpected data')
    with pytest.raises(ValueError, match='not replaced'):
        prepare_probe(tmp_path)
    assert probe.read_text() == 'unexpected data'


def test_missing_mount_is_not_silently_created(tmp_path):
    missing = tmp_path / 'missing'
    with pytest.raises(ValueError):
        prepare_probe(missing)
    assert not missing.exists()


def test_maintenance_never_serves_files_or_api_routes(tmp_path, monkeypatch):
    (tmp_path / 'private.txt').write_text('private fixture data')
    monkeypatch.chdir(tmp_path)
    server = ThreadingHTTPServer(('127.0.0.1', 0), MaintenanceHandler)
    worker = Thread(target=server.serve_forever, daemon=True)
    worker.start()
    origin = f'http://127.0.0.1:{server.server_port}'
    try:
        with urlopen(origin + '/health') as response:
            assert response.status == 200
            assert b'storage_maintenance' in response.read()
        for request in [origin + '/', origin + '/private.txt', origin + '/v1/me',
                        Request(origin + '/v1/jobs', data=b'fixture', method='POST')]:
            with pytest.raises(HTTPError) as error:
                urlopen(request)
            assert error.value.code == 503
            assert b'private fixture data' not in error.value.read()
    finally:
        server.shutdown()
        server.server_close()
        worker.join(timeout=3)
