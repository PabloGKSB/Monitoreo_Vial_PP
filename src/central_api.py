"""Authenticated inspection API with central records and a single local worker."""

from concurrent.futures import ThreadPoolExecutor
import asyncio
from contextlib import asynccontextmanager
from datetime import datetime, timezone
from hashlib import sha256
import logging
import math
import os
import shutil
from pathlib import Path
from threading import BoundedSemaphore, Event, Lock, Thread
from typing import Annotated
from uuid import UUID, uuid4

from fastapi import Depends, FastAPI, HTTPException, Query, Response, UploadFile
from fastapi.responses import FileResponse, HTMLResponse
from fastapi.responses import JSONResponse
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer

from .api import InspectionResult, JobView, inspect_archive, render_map, validate_container
from .auth import Identity, SupabaseVerifier
from .database import CentralStore, UploadQuotaExceeded, PendingCapacityExceeded, database_engine
from .loader import TripLoadError
from .upload_guard import UploadGuard
from .web_client import mount_client
from .deployment import public_origin
from .v0_web import AnalysisParameters, V0Workspace
from .shared_detection import analyze_shared_detection, unavailable_detection
from .shared_map import FEATURE_KINDS
from .experimental_classifier import load_model

LOGGER = logging.getLogger(__name__)
bearer = HTTPBearer(auto_error=False)


def create_central_app(store: CentralStore, verifier: SupabaseVerifier, storage_dir: Path,
                       *, max_pending=4, max_upload=64*1024*1024,
                       max_unpacked=256*1024*1024, max_entries=1000,
                       publishable_key=None, max_jobs_24h=20, max_bytes_24h=256*1024*1024,
                       min_free_storage=256*1024*1024, origin=None) -> FastAPI:
    root = storage_dir.resolve()
    slots = BoundedSemaphore(max_pending)
    workspace = V0Workspace()
    dispatch_lock = Lock()
    leased_jobs = set()
    wake, stopping = Event(), Event()

    def release_job(job_id):
        with dispatch_lock:
            if job_id in leased_jobs:
                leased_jobs.remove(job_id)
                slots.release()
        wake.set()

    def process(job_id: UUID, owner_id: UUID, filename: str, expected_hash: str, expected_size: int):
        try:
            path = root / str(job_id) / 'input.zip'
            digest = sha256()
            with path.open('rb') as source:
                for block in iter(lambda: source.read(1024*1024), b''):
                    digest.update(block)
            if path.stat().st_size != expected_size or digest.hexdigest() != expected_hash:
                raise TripLoadError('Accepted archive integrity mismatch')
            result = inspect_archive(path, filename)
            payload = result.model_dump(mode="json")
            try:
                payload['shared_detection'] = analyze_shared_detection(root / str(job_id) / 'input.zip')
            except Exception:
                LOGGER.exception('Community detection failed for job %s', job_id)
                payload['shared_detection'] = unavailable_detection()
            store.complete(job_id, owner_id, payload)
        except TripLoadError:
            # Do not expose source paths/CSV internals in the central error response.
            store.fail(job_id, owner_id, {"code": "INVALID_TRIP", "message": "Perfil o datos del ZIP no admitidos"})
        except Exception:
            LOGGER.exception("Central inspection failed for job %s", job_id)
            try:
                store.fail(job_id, owner_id, {"code": "INSPECTION_FAILED", "message": "No se pudo inspeccionar el recorrido"})
            except Exception:
                LOGGER.exception("Could not persist failed status for job %s", job_id)
        finally:
            release_job(job_id)

    def dispatch(application):
        while not stopping.is_set():
            try:
                with dispatch_lock:
                    for row in store.queued_jobs(max_pending):
                        job_id = row['id']
                        if job_id not in leased_jobs:
                            if not slots.acquire(blocking=False):
                                break
                            leased_jobs.add(job_id)
                        if store.mark_processing(job_id, row['owner_id']):
                            try:
                                application.state.worker.submit(process, job_id, row['owner_id'], row['filename'], row['sha256'], row['upload_bytes'])
                            except Exception:
                                leased_jobs.remove(job_id); slots.release()
                                store.requeue_job(job_id, row['owner_id'])
                                raise
                        else:
                            leased_jobs.remove(job_id); slots.release()
            except Exception:
                LOGGER.exception('Durable inspection dispatcher unavailable; queued jobs preserved')
            wake.wait(.2); wake.clear()

    @asynccontextmanager
    async def lifespan(application: FastAPI):
        store.check_schema()
        store.requeue_interrupted()
        root.mkdir(parents=True, exist_ok=True)
        application.state.worker = ThreadPoolExecutor(max_workers=1, thread_name_prefix="central-inspection")
        stopping.clear()
        dispatcher = Thread(target=dispatch, args=(application,), name='durable-dispatch', daemon=True)
        dispatcher.start()
        try:
            yield
        finally:
            stopping.set(); wake.set(); dispatcher.join()
            application.state.worker.shutdown(wait=True)
            # A stopped instance must not retain reservations when TestClient restarts it.
            for job_id in list(leased_jobs):
                release_job(job_id)

    application = FastAPI(title="Monitoreo Vial - API central", version="0.2.0", lifespan=lifespan,
                          description="Supabase JWT requerido. Inspeccion, no detector nativo validado. Un proceso/trabajador.")
    # Receiving a retry must remain possible even with one processing slot.
    ingress_parallel = max(2, max_pending)
    application.add_middleware(UploadGuard, max_body_bytes=max_upload + 2*1024*1024, max_parallel=ingress_parallel)
    client_csp = mount_client(application, verifier, publishable_key, max_upload)
    origin = public_origin(origin) if origin else None

    @application.middleware("http")
    async def private_responses(request, call_next):
        if origin and request.url.path != "/health":
            from urllib.parse import urlparse
            if request.url.netloc != urlparse(origin).netloc:
                return JSONResponse({"detail": "Host no admitido"}, status_code=400)
            if request.url.scheme != "https":
                return JSONResponse({"detail": "Se requiere HTTPS"}, status_code=400)
        response = await call_next(request)
        response.headers["Cache-Control"] = "private, no-store"
        response.headers["Referrer-Policy"] = "no-referrer"
        response.headers["X-Content-Type-Options"] = "nosniff"
        if origin and request.url.scheme == "https":
            response.headers["Strict-Transport-Security"] = "max-age=86400"
        if request.url.path == "/" or request.url.path.startswith("/assets/"):
            response.headers["Content-Security-Policy"] = client_csp
        return response

    def current_user(credentials: Annotated[HTTPAuthorizationCredentials | None, Depends(bearer)]) -> Identity:
        if credentials is None:
            raise HTTPException(401, "Iniciar sesion en Supabase", headers={"WWW-Authenticate": "Bearer"})
        return verifier.verify(credentials.credentials)

    User = Annotated[Identity, Depends(current_user)]

    def owned_job(job_id: UUID, user: Identity):
        record = store.get_job(job_id, user.user_id)
        if record is None:
            raise HTTPException(404, "Trabajo no encontrado")
        return record

    def owned_result(job_id: UUID, user: Identity):
        record = visible_job(job_id, user)
        if record["status"] != "COMPLETED":
            raise HTTPException(409, {"status": record["status"], "error": record["error"]})
        return store.analyst_result(job_id) if user.can_analyze else store.get_result(job_id, user.user_id)

    def visible_job(job_id, user):
        if not user.can_analyze:
            return owned_job(job_id, user)
        record = store.analyst_job(job_id, user.user_id)
        if record is None:
            raise HTTPException(404, "Trabajo no encontrado")
        return record

    @application.get("/health")
    def health():
        try:
            store.check_schema()
        except Exception as exc:
            raise HTTPException(503, "Persistencia no disponible") from exc
        enabled = os.environ.get('VIAL_EXPERIMENTAL_CLASSIFIER', '1') != '0'
        try:
            prediction_model = load_model()['version'] if enabled else None
        except Exception as exc:
            raise HTTPException(503, 'Modelo predictivo no disponible') from exc
        return {"status": "ok", "mode": "central_inspection", "authentication": "supabase_jwt",
                "max_upload_bytes": max_upload, "max_pending_jobs": max_pending,
                "prediction_model": {"enabled": enabled, "version": prediction_model}}

    @application.get("/v1/me")
    def me(user: User):
        return {"user_id": str(user.user_id), "app_role": user.app_role,
                "permissions": {"analyze_v0": user.can_analyze, "upload": True, "shared_map": True}}

    @application.get("/v1/map")
    def shared_map(user: User, limit: Annotated[int, Query(ge=1, le=50)] = 20,
                   offset: Annotated[int, Query(ge=0, le=100000)] = 0,
                   since: datetime | None = None, until: datetime | None = None,
                   kind: Annotated[list[str] | None, Query(max_length=3)] = None,
                   event_type: Annotated[list[str] | None, Query(max_length=10)] = None,
                   bbox: Annotated[str | None, Query(max_length=100)] = None):
        since, until = (_utc(value) for value in (since, until))
        if since and until and since >= until:
            raise HTTPException(422, "since debe ser anterior a until")
        if kind and not set(kind) <= set(FEATURE_KINDS):
            raise HTTPException(422, "kind admite: " + ", ".join(FEATURE_KINDS))
        if event_type and any(not value or len(value) > 64 for value in event_type):
            raise HTTPException(422, "event_type invalido")
        return store.shared_map_page(limit, offset, since=since, until=until, kinds=kind,
                                     event_types=event_type, bbox=_bbox(bbox))

    @application.get("/v1/jobs", response_model=list[JobView])
    def history(user: User, limit: Annotated[int, Query(ge=1, le=100)] = 20,
                offset: Annotated[int, Query(ge=0)] = 0):
        return store.analyst_jobs(user.user_id, limit, offset) if user.can_analyze else store.list_jobs(user.user_id, limit, offset)

    @application.post("/v1/jobs", response_model=JobView, status_code=202,
                      responses={200: {'model': JobView, 'description': 'Repeticion de una carga propia ya aceptada'}})
    async def upload(file: UploadFile, response: Response, user: User):
        filename = (file.filename or "").replace("\\", "/").rsplit("/", 1)[-1][:200]
        if not filename.lower().endswith(".zip"):
            await file.close()
            raise HTTPException(415, "Se requiere un archivo .zip")
        if shutil.disk_usage(root).free < max_upload*ingress_parallel + min_free_storage:
            await file.close()
            raise HTTPException(507, "Almacenamiento temporalmente insuficiente")
        job_id = uuid4()
        directory = root / str(job_id)
        acquired, registered = False, False
        try:
            directory.mkdir()
            size, digest = 0, sha256()
            with (directory / "input.zip").open("xb") as output:
                while chunk := await file.read(1024*1024):
                    size += len(chunk)
                    if size > max_upload:
                        raise HTTPException(413, "ZIP supera el limite de carga")
                    output.write(chunk)
                    digest.update(chunk)
                output.flush(); os.fsync(output.fileno())
            validate_container(directory / "input.zip", max_unpacked, max_entries)
            now = datetime.now(timezone.utc).isoformat()
            record = {"job_id": str(job_id), "status": "QUEUED", "created_at": now, "updated_at": now,
                      "filename": filename, "upload_bytes": size, "sha256": digest.hexdigest(), "error": None}
            with dispatch_lock:
                existing = store.find_replay(user, record['sha256'])
                if existing is None:
                    if not slots.acquire(blocking=False):
                        raise HTTPException(429, 'Capacidad de trabajos alcanzada', headers={'Retry-After':'5'})
                    acquired = True
                    try:
                        existing, replay = store.create_job(user, record, max_jobs_24h=max_jobs_24h,
                            max_bytes_24h=max_bytes_24h, max_pending=max_pending)
                    except UploadQuotaExceeded as exc:
                        raise HTTPException(429, str(exc), headers={'Retry-After':'3600'}) from exc
                    except PendingCapacityExceeded as exc:
                        raise HTTPException(429, str(exc), headers={'Retry-After':'5'}) from exc
                    if not replay:
                        leased_jobs.add(job_id)
                        registered = True
                if not registered:
                    # Re-uploading a retained result can restore its expired original,
                    # but never replaces a file that is already present.
                    original = root / existing['job_id'] / 'input.zip'
                    original.parent.mkdir(exist_ok=True)
                    if not original.exists():
                        os.replace(directory / 'input.zip', original)
                    response.status_code = 200
                    response.headers['Idempotent-Replay'] = 'true'
                    record = existing
            wake.set()
            response.headers["Location"] = f"/v1/jobs/{record['job_id']}"
            return record
        finally:
            await file.close()
            if not registered:
                try:
                    if directory.exists():
                        for path in directory.iterdir():
                            path.unlink()
                        directory.rmdir()
                finally:
                    if acquired:
                        slots.release()

    @application.get("/v1/jobs/{job_id}", response_model=JobView)
    def status(job_id: UUID, user: User):
        return visible_job(job_id, user)

    @application.get("/v1/jobs/{job_id}/result", response_model=InspectionResult)
    def result(job_id: UUID, user: User):
        return owned_result(job_id, user)

    @application.get("/v1/jobs/{job_id}/map", response_class=HTMLResponse)
    def trip_map(job_id: UUID, user: User):
        return render_map(owned_result(job_id, user))

    @application.get('/v1/jobs/{job_id}/predictions')
    def predictions(job_id: UUID, user: User):
        payload = owned_result(job_id, user)
        detection = payload.get('shared_detection') or {}
        return {'scientific_status': 'EXPERIMENTAL',
                'classification': detection.get('classification') or {'status': 'PENDING_REANALYSIS'},
                'events': [{'event_id': event.get('event_id'), 'seconds_elapsed': event.get('seconds_elapsed'),
                            'classification': event.get('classification')}
                           for event in detection.get('events', [])]}

    @application.get("/v1/jobs/{job_id}/archive")
    def archive(job_id: UUID, user: User):
        record = owned_job(job_id, user)
        path = root / str(job_id) / "input.zip"
        if not path.is_file():
            raise HTTPException(404, "Archivo original no disponible")
        return FileResponse(path, media_type="application/zip", filename=record["filename"])

    @application.post('/v1/jobs/{job_id}/shared-detections')
    async def refresh_shared_detection(job_id: UUID, user: User):
        if not user.can_analyze:
            raise HTTPException(403, 'Esta herramienta requiere permiso de analista')
        record = visible_job(job_id, user)
        if record['status'] != 'COMPLETED':
            raise HTTPException(409, 'El recorrido todavía no está disponible')
        path = root / str(job_id) / 'input.zip'
        if not path.is_file():
            raise HTTPException(410, 'El original ya no está disponible. Puedes volver a subir el ZIP.')
        if not slots.acquire(blocking=False):
            raise HTTPException(429, 'Capacidad de trabajos alcanzada', headers={'Retry-After': '5'})

        def calculate():
            snapshot = analyze_shared_detection(path)
            store.save_shared_detection(job_id, snapshot)
            return snapshot

        try:
            future = application.state.worker.submit(calculate)
        except Exception:
            slots.release()
            raise
        future.add_done_callback(lambda _future: slots.release())
        try:
            return await asyncio.wrap_future(future)
        except FileNotFoundError as exc:
            raise HTTPException(410, 'El original ya no está disponible') from exc
        except (TripLoadError, ValueError) as exc:
            raise HTTPException(422, 'No se pudo evaluar el recorrido') from exc

    async def analyze_v0(job_id, parameters, user, kind="result", event_id=None):
        if not user.can_analyze:
            raise HTTPException(403, "Esta herramienta requiere permiso de analista")
        # Ownership and original availability are checked even on cache hits.
        record = visible_job(job_id, user)
        if record["status"] != "COMPLETED":
            raise HTTPException(409, "El recorrido todavía no está disponible para analizar")
        path = root / str(job_id) / "input.zip"
        if not path.is_file():
            raise HTTPException(410, "El original ya no está disponible para analizar. Puedes volver a subir tu ZIP.")
        if not slots.acquire(blocking=False):
            raise HTTPException(429, "Capacidad de trabajos alcanzada", headers={"Retry-After": "5"})
        try:
            future = application.state.worker.submit(workspace.execute, user.user_id, job_id,
                                                     path, parameters, kind, event_id, record["filename"])
        except Exception:
            slots.release()
            raise
        # A disconnected browser must not free capacity while its task still runs.
        future.add_done_callback(lambda _future: slots.release())
        try:
            return await asyncio.wrap_future(future)
        except FileNotFoundError as exc:
            raise HTTPException(410, "El original ya no está disponible") from exc
        except LookupError as exc:
            raise HTTPException(404, "Evento no encontrado") from exc
        except (TripLoadError, ValueError) as exc:
            raise HTTPException(422, "El recorrido no permite completar el análisis V0 con estos parámetros") from exc

    @application.post("/v1/jobs/{job_id}/analysis")
    async def v0_analysis(job_id: UUID, parameters: AnalysisParameters, user: User):
        return await analyze_v0(job_id, parameters, user)

    @application.post("/v1/jobs/{job_id}/analysis/events/{event_id}/signal")
    async def v0_signal(job_id: UUID, event_id: str, parameters: AnalysisParameters, user: User):
        return await analyze_v0(job_id, parameters, user, "signal", event_id)

    @application.post("/v1/jobs/{job_id}/analysis/events.csv")
    async def v0_csv(job_id: UUID, parameters: AnalysisParameters, user: User):
        text = await analyze_v0(job_id, parameters, user, "csv")
        return Response(text, media_type="text/csv", headers={
            "Content-Disposition": 'attachment; filename="eventos_detectados.csv"'})

    @application.post("/v1/jobs/{job_id}/analysis/map.html")
    async def v0_map(job_id: UUID, parameters: AnalysisParameters, user: User):
        text = await analyze_v0(job_id, parameters, user, "map")
        return Response(text, media_type="text/html", headers={
            "Content-Disposition": 'attachment; filename="mapa_v0.html"',
            "Content-Security-Policy": "sandbox"})

    return application


def _utc(value: datetime | None) -> datetime | None:
    if value is None:
        return None
    if value.tzinfo is None:
        raise HTTPException(422, "Las fechas requieren zona horaria (por ejemplo 2026-11-14T00:00:00Z)")
    return value.astimezone(timezone.utc)


def _bbox(text: str | None):
    """Parse ``min_lon,min_lat,max_lon,max_lat`` (WGS84) or reject it with 422."""
    if text is None:
        return None
    try:
        values = tuple(float(part) for part in text.split(","))
    except ValueError:
        values = ()
    if (len(values) != 4 or not all(math.isfinite(v) for v in values)
            or not (-180 <= values[0] < values[2] <= 180 and -90 <= values[1] < values[3] <= 90)):
        raise HTTPException(422, "bbox debe ser min_lon,min_lat,max_lon,max_lat con minimos menores que maximos")
    return values


def app_from_env() -> FastAPI:
    project_url = os.environ.get("SUPABASE_URL")
    database_url = os.environ.get("VIAL_DATABASE_URL")
    if not project_url or not database_url:
        raise RuntimeError("Modo central requiere SUPABASE_URL y VIAL_DATABASE_URL; no se habilita acceso anonimo")
    engine = database_engine(database_url)
    return create_central_app(CentralStore(engine), SupabaseVerifier(project_url,
                              clock_skew_seconds=int(os.environ.get("VIAL_JWT_LEEWAY_SECONDS", 90))),
                              Path(os.environ.get("VIAL_API_STORAGE", ".api_local/central")),
                              publishable_key=os.environ.get("SUPABASE_PUBLISHABLE_KEY"),
                              origin=os.environ.get("VIAL_PUBLIC_ORIGIN"),
                              max_jobs_24h=_positive_env("VIAL_MAX_JOBS_24H", 20),
                              max_bytes_24h=_positive_env("VIAL_MAX_UPLOAD_MB_24H", 256)*1024*1024,
                              min_free_storage=_positive_env("VIAL_MIN_FREE_STORAGE_MB", 256)*1024*1024)


def _positive_env(name, default):
    value = int(os.environ.get(name, default))
    if value <= 0:
        raise ValueError(f"{name} debe ser positivo")
    return value
