# Integracion del V0 en el cliente central

Preparada localmente el 23 de octubre de 2026. No publicada en Railway.
La pantalla conserva el acceso Google/correo y el historial por usuario;
recupera los controles laterales y las pestanas Mapa, Calidad, Eventos y Senal
del V0. `app.py` permanece disponible como interfaz Streamlit original.

## Motor y comportamiento

La API usa `TripAnalyzer`, `AnalysisConfig` y `build_trip_map`, los mismos
componentes que usa Streamlit. No se implemento otro detector en JavaScript.
Se recuperan umbral 2–8, segmentos 10–100 m en pasos de 5 m, calidad por sensor,
cortes, anotaciones, filtro de severidad, segmentos experimentales y eventos
en el mapa, senales de acelerometro y giroscopio en ventanas de ±5 s y descargas
CSV/HTML. La grafica permite consultar valores al mover el cursor.

Las capturas `capture-preview-2` mantienen la politica original: inspeccion,
sin deteccion ni clasificacion vial nativa. Las detecciones experimentales
solo se calculan para perfiles y datos admitidos por las reglas del V0.
Cambiar los parametros no modifica el original ni sobreescribe la inspeccion
guardada en PostgreSQL. Este espacio individual no publica observaciones.
El mapa comunitario tiene un analisis experimental independiente para posibles
baches, tambien en capturas nativas aptas; guarda una proyeccion separada y
mantiene los bloqueos de calidad. Ver [ROLES_MAPA_APK.md](ROLES_MAPA_APK.md).

## Contrato y recursos

El contrato `inspection-api-1` permanece sin cambios. Nuevas rutas autenticadas:

- `POST /v1/jobs/{job_id}/analysis`
- `POST /v1/jobs/{job_id}/analysis/events/{event_id}/signal`
- `POST /v1/jobs/{job_id}/analysis/events.csv`
- `POST /v1/jobs/{job_id}/analysis/map.html`

Todas reciben JSON `{ "threshold": 3.5, "segment_meters": 20 }`.
El resultado usa `v0-workspace-1`. La ampliacion de permisos se describe en
[ROLES_MAPA_APK.md](ROLES_MAPA_APK.md): las herramientas requieren analista y
este puede consultar tambien cargas ajenas. Usuarios normales conservan sus
resultados y ZIP privados; reciben 403 en herramientas V0. Se comprueba estado
completado y disponibilidad del original incluso con cache. Un original
retenido ya eliminado devuelve 410.

Analisis e inspecciones comparten el unico trabajador y el limite de pendientes;
al saturarse devuelve 429. Se reutiliza un solo analisis en memoria durante
hasta cinco minutos, identificado por propietario, trabajo, original y
parametros. No hay cache de exportaciones compartida ni archivos derivados
persistentes; al reiniciar se recalcula desde el ZIP. La inspeccion y sus
metadatos siguen en la base. No requiere migracion.

La tabla y los puntos de eventos muestran hasta 5.000 detecciones, con aviso
si hay mas; el CSV incluye todas. Una ventana de senal muestra hasta 10.000
puntos por sensor e informa cuando la vista se reduce. Se conservan los cortes
de la senal. El mapa descargado usa Folium y recursos externos como en V0.
Las cadenas de CSV que podrian interpretarse como formulas se neutralizan.

Se agrego SciPy 1.18.0 al runtime con hashes; las demas versiones del lockfile
se mantuvieron. Falta volver a construir la imagen en Linux/Actions y medir
memoria/tiempo con los archivos grandes reales antes del despliegue Hobby.

## Validacion

- Suite Python local: 133 aprobadas y 8 omitidas (comprobaciones optativas de
  PostgreSQL/PostGIS que requieren su entorno dedicado).
- Suite del cliente: 14 aprobadas; compilacion web aprobada.
- Navegador Edge contra API real y SQLite descartable: sesion Google simulada
  con JWT firmado de prueba, historial, cambio de umbral, cuatro pestanas,
  filtro, senales, descargas, captura nativa sin detecciones, ancho movil y
  limpieza al cerrar sesion. No utilizo cuentas ni datos productivos.
- Reporte privado: `.api_local/deploy/v0-browser-report.json`.

La aceptacion con el usuario y sus recorridos reales sigue pendiente. El
resultado no acredita validacion cientifica del detector ni despliegue remoto.

## Fondo OpenStreetMap

La pagina conserva `Referrer-Policy: no-referrer` para sus solicitudes generales.
Las imagenes Leaflet de OpenStreetMap usan `referrerPolicy: origin` de forma
explicita: el proveedor recibe el origen de la web, sin ruta, parametros,
codigos OAuth ni tokens. La atribucion visible enlaza a la licencia de OSM.
La prueba de navegador comprueba el encabezado real de esas solicitudes.
Ver [politica de teselas](https://operations.osmfoundation.org/policies/tiles/)
y [opcion de Leaflet](https://leafletjs.com/reference.html#tilelayer-referrerpolicy).
