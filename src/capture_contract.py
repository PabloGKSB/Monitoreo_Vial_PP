"""Verify the additive native export contract without changing immutable RAW."""
import hashlib
import json
from pathlib import PurePosixPath
import re

from .loader import TripLoadError

CONTRACT = "vial-capture-min-1"
CHECKSUM_CONTRACT = "vial-checksums-1"
MAX_MANIFEST_BYTES = 65536


def verify_capture_contract(archive, root, metadata):
    """Historic preview-2 remains readable; an advertised extension must verify."""
    names = archive.namelist()
    session_name, sums_name = str(root / 'session.json'), str(root / 'checksums.json')
    if session_name not in names and sums_name not in names:
        return None
    try:
        def document(name):
            if names.count(name) != 1 or archive.getinfo(name).file_size > MAX_MANIFEST_BYTES:
                raise ValueError('Missing, duplicate or oversized contract manifest')
            value = json.loads(archive.read(name))
            if not isinstance(value, dict):
                raise ValueError('Contract manifest must be an object')
            return value

        session, sums = document(session_name), document(sums_name)
        if session.get('contract_version') != CONTRACT or sums.get('contract_version') != CHECKSUM_CONTRACT:
            raise ValueError('Unsupported export contract version')
        if (session.get('capture_profile') != 'capture-preview-2'
                or session.get('metadata_file') != 'metadata.json'
                or session.get('annotations_file') != metadata.get('annotations_file')):
            raise ValueError('Export contract does not match capture metadata')
        files = sums.get('files')
        if not isinstance(files, list) or not 1 <= len(files) <= 1000:
            raise ValueError('Invalid checksum file list')
        covered = set()
        for item in files:
            if not isinstance(item, dict):
                raise ValueError('Invalid checksum record')
            name, size, digest = item.get('path'), item.get('bytes'), item.get('sha256')
            if (not isinstance(name, str) or not name or name in {'.', '..', 'checksums.json'}
                    or PurePosixPath(name).name != name or any(c in name for c in '\\/:')
                    or name in covered or type(size) is not int or size < 0
                    or not isinstance(digest, str) or not re.fullmatch('[0-9a-f]{64}', digest)):
                raise ValueError('Unsafe or invalid checksum record')
            path = str(root / name)
            if names.count(path) != 1 or archive.getinfo(path).file_size != size:
                raise ValueError('Missing, duplicate or wrong-sized contract file')
            actual = hashlib.sha256()
            with archive.open(path) as source:
                for block in iter(lambda: source.read(65536), b''):
                    actual.update(block)
            if actual.hexdigest() != digest:
                raise ValueError('Capture checksum mismatch')
            covered.add(name)
        actual_names = {name for name in names if not name.endswith('/') and name != sums_name}
        if actual_names != {str(root / name) for name in covered} or not {'session.json', 'metadata.json', metadata['annotations_file']} <= covered:
            raise ValueError('Checksum manifest does not cover the complete archive')
        return {'version': CONTRACT, 'verified_files': len(covered), 'sha256_verified': True}
    except (KeyError, ValueError, TypeError, UnicodeDecodeError) as exc:
        raise TripLoadError(f'Invalid native export contract: {exc}') from exc
