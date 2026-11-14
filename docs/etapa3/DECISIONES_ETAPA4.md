# Decisiones de arquitectura pendientes · Etapa 4

Fecha: 14/11/2026. Tareas: T-03 (FusedLocationProviderClient), T-05 (Room), T-17 (idempotencia de carga) y T-18 (filtros del mapa).
Estado de cada decisión: **propuesta** hasta que Pablo y el profesor guía la aprueben. Una desviación aprobada cierra la tarea solo si se cumplen las comprobaciones que aquí se listan.

## 1. T-03 · Ubicación: LocationManager (GPS) en lugar de FusedLocationProviderClient

**Estado actual (inspección 14/11).** La app usa `LocationManager.GPS_PROVIDER` a 1 Hz (`capture/GpsCollector.kt`) y comprueba permiso y proveedor antes de capturar (`capture/GpsAccess.kt`: «Sin permiso preciso», «GPS no disponible», «GPS desactivado»). Cada fix guarda `elapsedRealtimeNanos`, precisión horizontal, vertical, de velocidad y de rumbo, y si es simulado. No hay dependencia de Google Play Services. `minSdk` 26.

**Propuesta: desviación documentada; no implementar Fused.**

Motivos ligados al objetivo de la tesis:
1. **Procedencia de la posición.** La tesis mide dónde está una irregularidad y cuánto error tiene esa posición (HU-11, HU-18). Con `GPS_PROVIDER` toda posición viene del receptor GNSS. El proveedor fusionado puede combinar GNSS, Wi-Fi, red celular y sensores, y la posición entregada no indica cuánto aportó cada fuente. Para medir el error espacial conviene una sola fuente conocida.
2. **Bajo costo.** Fused exige Google Play Services; hay teléfonos económicos sin esos servicios. `LocationManager` es parte de Android.
3. **Alineación temporal.** El V0 alinea GPS e IMU por `elapsedRealtimeNanos`, el mismo reloj monótono de los sensores. Ese campo existe en ambos proveedores, así que Fused no aporta aquí.
4. **Energía.** La ventaja energética de Fused aparece en prioridades balanceadas o bajas. Una captura vial a 1 Hz necesita alta precisión, donde ambos usan el GNSS. No se midió; no se afirma un ahorro ni un costo.

Impacto aceptado:
- Sin posición en túneles, interiores o al inicio, mientras no haya fix. La política de calidad ya bloquea la detección sin GPS (T-10) y el ensayo EV-23 lo comprobó: sin fijaciones, el V0 queda `INVALID / BLOCKED_INVALID` y no inventa posiciones.
- El primer fix puede tardar más que con Fused.

Comprobaciones para cerrar T-03 como desviación (pendientes, requieren teléfono):
- [ ] Permiso de ubicación denegado → la app muestra «Sin permiso preciso», la captura IMU continúa y el ZIP queda sin GPS; el V0 bloquea la detección.
- [ ] GPS desactivado durante la captura → estado «GPS desactivado», hueco registrado en el ZIP, el V0 corta el recorrido en el hueco.
- [ ] Registrar en la ficha de sesión (T-08) el tiempo hasta el primer fix y la precisión horizontal mediana de la campaña.

## 2. T-05 · Almacenamiento: CSV en flujo + ZIP en lugar de Room

**Estado actual.** Las muestras IMU van a una cola acotada (`ArrayBlockingQueue`) y un hilo escritor las agrega a CSV con `BufferedWriter`, con `flush` y `fd.sync()` periódicos; los descartes por cola llena se cuentan (`capture/ImuSessionWriter.kt`). Las marcas van a CSV (`storage/AnnotationCsvStore.kt`); el historial se arma leyendo los archivos (`history/TripHistory.kt`). El ZIP final lleva CRC y SHA-256 verificados (EV-23). Pruebas JVM existentes: `ImuWriterTest`, `ImuArchiveTest`, `AnnotationCsvStoreTest`, `TripHistoryTest`.

**Propuesta: desviación documentada; no implementar Room.**

Motivos:
1. **Volumen y forma de los datos.** Una captura de 20 min escribió 603.097 muestras (EV-03), unas 500 por segundo. Son registros que solo se agregan y nunca se consultan en el teléfono. Un CSV en flujo es la estructura más simple para eso; Room aporta consultas, relaciones y migraciones que la app no usa.
2. **Formato de intercambio.** El V0, la API y el respaldo leen CSV dentro del ZIP. Con Room habría que exportar a CSV de todos modos: dos formatos y una conversión más que probar.
3. **Integridad comprobada.** CRC/SHA, snapshots intermedios y lectura del ZIP por el V0 ya están verificados (EV-23).

Impacto aceptado:
- Sin transacciones: si el proceso muere, se pierde lo que estaba en el búfer desde el último `flush`. Hay que medir cuánto.
- El historial se arma recorriendo archivos; suficiente para decenas de sesiones, no para miles.
- Los descartes de la cola (2.315 en la prueba de 20 min, EV-03) no dependen de Room: se tratan en T-06.

Comprobaciones para cerrar T-05 como desviación:
- [x] Escritura y lectura: pruebas JVM existentes (ver arriba) y ensayo EV-23.
- [ ] Recuperación: cerrar la app a la fuerza durante una captura y comprobar que los CSV hasta el último `flush` se leen y que el historial muestra la sesión como incompleta. Cuantificar la pérdida en segundos.

## 3. T-17 · Idempotencia de la carga (diseño; no implementado)

**Problema.** Si la APK sube un ZIP, la respuesta se pierde (red móvil) y reintenta, hoy se crea un segundo trabajo con los mismos datos: el recorrido aparece dos veces en el mapa compartido y gasta cupo. Por eso la APK no reintenta automáticamente (E3-09).

**Clave.** `(propietario, SHA-256 del ZIP)`. La API ya calcula el SHA-256 mientras recibe el archivo (`src/central_api.py`, `upload`) y lo guarda en `vial.jobs.sha256`. El identificador de viaje no hace falta en la clave: está dentro del ZIP, así que el mismo viaje con el mismo contenido da el mismo hash. Un ZIP regenerado con otro contenido (por ejemplo otra compresión) es otro hash y se trata como carga nueva; es aceptable y se documenta.

**Comportamiento propuesto.**

| Situación | Respuesta |
|---|---|
| Primera carga | 202, trabajo nuevo (como hoy). |
| Mismo propietario y hash, trabajo existente en `QUEUED`, `PROCESSING` o `COMPLETED` | 200 con el trabajo existente, cabecera `Idempotent-Replay: true` y `Location` al trabajo. No se crea otro, no consume cupo y se borra el archivo recibido. |
| Mismo propietario y hash, trabajo existente `FAILED` | 202, trabajo nuevo: es un reintento legítimo. |
| Otro propietario con el mismo hash | 202, trabajo propio: nunca se revela que otra cuenta subió lo mismo. |

**Carrera entre dos cargas simultáneas.** Además de buscar antes de insertar, una migración `0003` crea un índice único parcial `(owner_id, sha256) WHERE status <> 'FAILED'`. Si dos solicitudes llegan a la vez, la segunda falla al insertar y la API responde con el trabajo ganador. Antes de aplicar la migración en Supabase hay que verificar que no existan duplicados activos (consulta de conteo por `owner_id, sha256`); si existen, se deciden caso a caso.

**Casos de prueba.**
1. Misma cuenta sube el mismo ZIP dos veces → 202 y luego 200 con el mismo `job_id`; un solo trabajo en la base y un solo directorio de archivos.
2. Reintento tras `FAILED` → trabajo nuevo.
3. Otra cuenta con el mismo ZIP → trabajo distinto; la respuesta no menciona la otra cuenta.
4. Dos cargas simultáneas iguales → un solo trabajo; ambas respuestas tienen el mismo `job_id`.
5. La repetición no consume cupo de 24 h.
6. Migración 0003 en SQLite y en PostgreSQL de prueba; rechazo de duplicado activo por el índice.

**Por qué no se implementó hoy.** Cambia el contrato que usa la APK (200 en lugar de 202 en una repetición), exige una migración sobre la base en uso y obliga a cambiar las pruebas de cupos, que hoy suben el mismo ZIP varias veces con la misma cuenta. Requiere decisión de Pablo. El resto de T-17 (cola durable y despliegue aceptado) sigue pendiente.

## 4. T-18 · Filtros del mapa (implementado en la API)

`GET /v1/map` acepta `since`/`until` (fecha de carga, en SQL), `kind`, `event_type` y `bbox`; entradas inválidas responden 422. Detalle en `deploy/ROLES_MAPA_APK.md`. Código: `src/shared_map.py` (`filter_features`), `src/database.py` (`shared_map_page`), `src/central_api.py`. Pruebas: `tests/test_map_filters.py` (11 casos).

Falta para cerrar T-18: controles de filtro en la web y la APK, y una aceptación integrada con datos reales. La fecha filtrada es la de carga, no la de captura; si se necesita la de captura, hay que guardarla como columna.
