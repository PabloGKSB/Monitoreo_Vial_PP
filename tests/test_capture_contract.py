import hashlib
import io
import json
from zipfile import ZipFile

import pytest

from src.loader import TripLoadError, load_trip
from test_api import capture_bytes


def extended_archive(tmp_path, *, change=None):
    with ZipFile(io.BytesIO(capture_bytes())) as archive:
        files = {n:archive.read(n) for n in archive.namelist()}
    files['session.json'] = json.dumps({'contract_version':'vial-capture-min-1',
        'capture_profile':'capture-preview-2','metadata_file':'metadata.json','annotations_file':'marks.csv'}).encode()
    checksums = {'contract_version':'vial-checksums-1','files':[
        {'path':name,'bytes':len(raw),'sha256':hashlib.sha256(raw).hexdigest()} for name,raw in files.items()]}
    files['checksums.json'] = json.dumps(checksums).encode()
    if change:
        change(files)
    path = tmp_path/'extended.zip'
    with ZipFile(path,'w') as archive:
        for name,raw in files.items():
            archive.writestr(name,raw)
    return path


def test_additive_export_preserves_native_profile_and_verifies_all_files(tmp_path):
    path = extended_archive(tmp_path)
    trip = load_trip(path)
    assert trip.metadata['schema_version'] == 'capture-preview-2'
    assert trip.metadata['verified_export_contract'] == {'version':'vial-capture-min-1','verified_files':5,'sha256_verified':True}
    assert len(trip.sensors['accelerometer']) == 4


@pytest.mark.parametrize('change',[
    lambda f:f.update({'linear_acceleration.csv':f['linear_acceleration.csv'].replace(b'0.1',b'0.2')}),
    lambda f:f.pop('gps.csv'),
    lambda f:f.pop('checksums.json'),
    lambda f:f.pop('session.json'),
    lambda f:f.update({'unlisted.txt':b'not in contract'}),
    lambda f:f.update({'checksums.json':f['checksums.json'].replace(b'vial-checksums-1',b'vial-checksums-9')}),
    lambda f:f.update({'checksums.json':b'[]'}),
    lambda f:f.update({'checksums.json':b'X'*65537}),
])
def test_rejects_corruption_missing_unknown_and_unlisted_files(tmp_path,change):
    with pytest.raises(TripLoadError,match='export contract'):
        load_trip(extended_archive(tmp_path,change=change))


def test_historic_native_export_still_loads_without_fabricating_integrity(tmp_path):
    path=tmp_path/'historic.zip';path.write_bytes(capture_bytes())
    assert 'verified_export_contract' not in load_trip(path).metadata
