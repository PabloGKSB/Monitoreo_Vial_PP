"""Temporary storage-only startup: no database, API worker or file-serving routes."""
import json
import os
from pathlib import Path
import re
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from uuid import uuid4


def prepare_probe(mount: Path):
    if mount.is_symlink() or not mount.is_dir():
        raise ValueError('Storage mount must be an existing directory, not a symlink')
    probe = mount / '.vial-volume-probe'
    if probe.is_symlink():
        raise ValueError('Storage probe must not be a symlink')
    existed = probe.exists()
    if not existed:
        with probe.open('x', encoding='ascii') as stream:
            stream.write(uuid4().hex)
            stream.flush()
            os.fsync(stream.fileno())
    if not re.fullmatch(r'[a-f0-9]{32}', probe.read_text(encoding='ascii')):
        raise ValueError('Existing storage probe is invalid; it was not replaced')
    return {'existing_probe': existed, 'probe_readable': True, 'mode': 'storage_maintenance'}


class MaintenanceHandler(BaseHTTPRequestHandler):
    def respond(self, status):
        payload = json.dumps({'status': 'maintenance', 'mode': 'storage_maintenance'}).encode()
        self.send_response(status)
        self.send_header('Content-Type', 'application/json')
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Content-Length', str(len(payload)))
        self.end_headers()
        self.wfile.write(payload)

    def do_GET(self):
        self.respond(200 if self.path == '/health' else 503)

    def do_POST(self):
        self.respond(503)

    def log_message(self, *_):
        pass


def main():
    from run_server import drop_volume_bootstrap_privileges
    mount = os.environ.get('RAILWAY_VOLUME_MOUNT_PATH')
    if mount != '/data':
        raise ValueError('The storage-only startup requires the Railway /data mount')
    drop_volume_bootstrap_privileges()
    result = prepare_probe(Path(mount))
    print('STORAGE_BOOTSTRAP ' + json.dumps(result), flush=True)
    port = int(os.environ.get('PORT', '8080'))
    if not 1 <= port <= 65535:
        raise ValueError('Invalid port')
    ThreadingHTTPServer(('0.0.0.0', port), MaintenanceHandler).serve_forever()


if __name__ == '__main__':
    main()
