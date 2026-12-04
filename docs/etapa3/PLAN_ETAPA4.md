# Plan de Etapa 4 · Validación final y redacción del informe

Corte: sábado 14/11/2026. Entrega: **ver nota de fecha en la sección 6**.
Rúbrica: (1) retroalimentación 20 %, (2) 100 % del backlog 10 %, (3) pruebas exhaustivas y validación final 50 %, (4) informe final detallado 10 %, (5) conclusiones y recomendaciones 10 %.

## Decisión de cierre del 03/12/2026

El titular solicita priorizar el informe y dejar T-04 y T-06 pendientes, sin
continuar sus correcciones ni ensayos para esta entrega. Se conservan los
resultados negativos, las limitaciones y los estados P; no se presentan como
resueltas por decisión administrativa. T-08 espera los datos reales de vehículo
y montaje que el titular enviará posteriormente. El corte sigue siendo
15/18 tareas técnicas verificadas, no un porcentaje global de Etapa 4.

La candidata de recuperación de sensores fue descartada tras el ensayo físico
EV-64. Se restauró la APK estable. Código y guías esenciales quedaron publicados
en Git en f88db74; Actions 46976520641 verificó imagen Linux y recuperación en
PostGIS. El informe de trabajo se conserva en Word y HTML bajo
`.api_local/closure-20261202/report/`; se adaptará al formato que aporte el titular.

## Corte del 02/12: cierre operativo (antecedente)

EV-63: T-17 publicado/aceptado y T-03 verificado con desviacion documentada.
Corte15/18 tecnico, sin convertirlo en porcentaje global de Etapa4.

1. T-04/T-06: corregir/comprobar continuidad bloqueada y autonomia. EV-64
   identifica cortes de hasta575s en cuatro flujos, aun con servicio/lease
   activos. La candidata local no supero el ensayo fisico y fue descartada.
2. T-08: completar vehiculo/montaje cuando los comunique el titular; no inferir.
3. Consolidar informe y versionar fuente esencial; conservar limites del
   detector, sin volver a entrenar ni solicitar otra campana.
4. Operacion: respaldo posterior0003 de10 originales cifrado y verificado en
   Drive privado. Calendario externo y recuperacion Auth completa pendientes;
   no hay Drive Desktop/destino sincronizado local ni garantia RPO/RTO.

Los planes desde la seccion1 conservan su fecha historica14/11 y no sustituyen
este corte. [Detalle](CIERRE_SIN_TELEFONO_2026_12_02.md).

## 1. Estado del backlog al 14/11

| Estado | Tareas | Cantidad |
|---|---|---:|
| V (verificada) | T-01, 02, 09, 10, **11**, **12**, 13, 14, 15, 16 | 10 |
| P (parcial) | T-04, 06, 07, 08, 17, 18 | 6 |
| N (no evidenciada) | T-03, T-05 (desviación propuesta, ver `DECISIONES_ETAPA4.md`) | 2 |

Avance: 10 / 18 = 55,6 %. Qué falta para cada pendiente y de qué depende:

| T | Falta | Depende de | Cuándo |
|---|---|---|---|
| T-03 | Aprobar la desviación; ensayo de permiso denegado y GPS apagado | Profesor guía, teléfono | Semana de campaña |
| T-05 | Aprobar la desviación; ensayo de cierre forzado | Profesor guía, teléfono | Semana de campaña |
| T-04, T-06 | Ensayo pantalla encendida / bloqueada con descartes, huecos y batería (sección 2.2) | Teléfono | Semana de campaña |
| T-07 | Decidir V1 mínimo (sección 2.3) e implementarlo, o registrar la desviación | Pablo | Antes del 21/11 |
| T-08 | Ficha de sesión completa de la campaña | Campaña | Semana de campaña |
| T-17 | Decidir e implementar la idempotencia (diseño listo); cola durable y despliegue | Pablo, Supabase, Railway | Antes del 25/11 |
| T-18 | Controles de filtro en web/APK y aceptación integrada (API lista) | — | Antes del 25/11 |

## 2. Pendientes del bloque D

### 2.1 E3-20 · Validación integrada: qué cubren las pruebas actuales

| Punto de E3-20 | Prueba existente | Estado |
|---|---|---|
| Permisos de dos cuentas | `test_two_users_have_isolated_jobs_results_maps_and_archives`, `test_viewer_uploads_and_reads_shared_routes_but_cannot_use_v0`, `test_workspace_cache_never_bypasses_owner_or_archive_checks` | Cubierto (local, SQLite) y con cuentas reales en EV-16 |
| ZIP inválido | `test_bad_upload_cleanup`, `test_zip_paths_rejected_without_extracting`, `test_container_limits`, `test_container_rejection_cleanup_and_invalid_profile` | Cubierto |
| Reintentos | — | **Pendiente**: depende de la idempotencia T-17 |
| Dos cargas simultáneas | `test_pending_capacity_and_status_response`, `test_analysis_and_uploads_share_bounded_worker_capacity`, `test_quota_is_private_and_rejected_upload_is_removed` | Cubierto el límite de capacidad; falta el caso «mismo ZIP dos veces» (T-17) |
| Reinicio | `test_interrupted_job_on_restart`, `test_central_recovery_of_interrupted_work` | Cubierto |
| Latencia y memoria con entorno documentado | — | **Pendiente**: medir tiempo de carga a resultado y memoria máxima del proceso con los dos ZIP de exploración, en local y en Railway si se despliega |

E3-20 queda **parcial** hasta cubrir reintentos y medir latencia y memoria.

### 2.2 T-04 / T-06 · Protocolo de continuidad para la semana de campaña

Mismo teléfono, mismo montaje, auto detenido o en un tramo fijo, 4 capturas de 10 min:

| Captura | Pantalla | Qué registrar |
|---|---|---|
| 1, 3 | Encendida | `queue_dropped` del ZIP, huecos por flujo (reporte de calidad V0), batería inicial y final (%) |
| 2, 4 | Bloqueada | Lo mismo |

Resultado: tabla con descartes por cada 1.000 muestras, número y duración total de huecos, y batería por hora, por condición. Criterio: la diferencia entre pantalla encendida y bloqueada se informa con sus valores; no se declara «sin pérdidas» si hay descartes. La batería se lee a mano desde Ajustes (no está instrumentada).

**Ejecutado el 22/11:** [EV-27, ensayo de continuidad](ENSAYO_CONTINUIDAD_2026_11_22.md).
Dos capturas encendidas con calidad OK y dos bloqueadas con WARNING; se
reproducen interrupciones de sensores/GPS aunque el servicio permanezca activo.
E3-12 queda verificada para diagnostico estacionario. Proximo paso: corregir
y repetir antes/despues (E3-13); autonomia pendiente porque el telefono estuvo
conectado a alimentacion. T-04/T-06 siguen parciales.

### 2.3 T-07 · Contrato de exportación V1

El V1 propuesto en Etapa 2 (`docs/etapa2/CONTRATO_DATOS.md`, sección 3) es un formato nuevo con `session.json`, carpetas `streams/`, `checksums.json` e identificadores por fila. La APK produce `capture-preview-2`. Implementar V1 completo exige un escritor Android y un lector Python nuevos y su batería de pruebas: no cabe con seguridad antes de la campaña.

Propuesta para decidir con Pablo: **V1 mínimo** = `capture-preview-2` + `checksums.json` (ruta, bytes, SHA-256 de cada archivo) + los campos de la ficha de sesión que hoy faltan (vehículo, montaje, corredor, sentido, pasada, versión de la app). El lector Python rechaza el paquete si un hash no coincide. Lo demás del V1 (estructura de carpetas, `sequence_no` por fila) se registra como desviación. Pruebas de contrato: paquete válido, hash alterado, archivo faltante, versión mayor desconocida.

### 2.4 E3-21 · Commits

Los incrementos posteriores a `78f1ac9` ya están en `0d4d1a8`. Lo pendiente es el trabajo del 14/11 (ver propuesta de commits en la sección 7).

## 3. Retroalimentación → cambio → evidencia (criterio 1, 20 %)

| ID | Retroalimentación (fuente, fecha) | Cambio realizado | Evidencia | Estado |
|---|---|---|---|---|
| FB-01 | Informe Etapa 2 valorado, nota 7,0, sin correcciones (correo, transcrito 30/10) | Se mantiene la línea base | EVIDENCIAS.md, FB-01 | Registrada |
| FB-02 | **Reunión del 05/11: pendiente de que Pablo la transcriba** | — | — | Pendiente |
| FB-03 | Retroalimentación de Etapa 3 (si llega) | — | — | Pendiente |

Regla: cada fila cita la fuente con fecha; las mejoras internas no se atribuyen al profesor si él no las pidió.

## 4. Índice del informe de Etapa 4

| Sección | Criterio | Evidencia que la alimenta |
|---|---|---|
| 1. Introducción: problema, objetivos y alcance de la etapa | — | Informe de Etapa 3 |
| 2. Incorporación de la retroalimentación | 1 (20 %) | Tabla de la sección 3 |
| 3. Estado del backlog: 18 tareas, estado, evidencia y desviaciones aprobadas | 2 (10 %) | BACKLOG.md, EVIDENCIAS.md, DECISIONES_ETAPA4.md |
| 4. Pruebas y validación | 3 (50 %) | |
| 4.1 Pruebas automatizadas (suite Python, cliente web, Android JVM) | | Ejecución final con conteos y fecha |
| 4.2 Método de evaluación por eventos: matching uno a uno | | T12_MATCHING.md, EV-24 |
| 4.3 Estudio de sensibilidad y configuración congelada | | T11_SENSIBILIDAD.md, EV-25 |
| 4.4 Validación final en el recorrido reservado: V0 frente a congelada | | Plantilla de la sección 5 |
| 4.5 Bache frente a camino malo (duración) | | Análisis exploratorio + recorrido reservado |
| 4.6 Plataforma: permisos, carga, mapa, filtros, recuperación | | E3-20, EV-16/18/19, T-18 |
| 4.7 App: continuidad de captura, GPS y almacenamiento | | T-04/T-06, T-03/T-05 |
| 5. Discusión y límites | 4 (10 %) | Límites de cada documento |
| 6. Conclusiones ligadas a cada objetivo específico | 5 (10 %) | Resultados 4.x |
| 7. Recomendaciones y trabajo futuro | 5 | Desviaciones, pendientes, tamaño de muestra |
| Anexos: reproducibilidad (comandos, hashes, versiones) | 4 | Scripts y `configs/` |

## 5. Plantilla de resultados de la campaña (vacía)

Antes de abrir los datos: fijar qué ZIP forman el recorrido reservado y registrar sus hashes. Usar `configs/v0_candidata_2026-11-14.json` sin cambios y el matching de T-12 con sus parámetros por defecto.

**Tabla R1 · Detección por eventos en el recorrido reservado**

| Configuración | Recorrido | Marcas (R) | Detecciones (D) | Emparejadas (M) | Recall (IC 95 %) | Alertas/km | FP/km (ref. completa) | Desfase mediano (s) |
|---|---|---:|---:|---:|---|---:|---:|---:|
| V0 actual (magnitud, 0,5 s, 3,5) | | | | | | | | |
| Congelada (vertical, 0,5 s, 3,25) | | | | | | | | |

**Tabla R2 · Por condición** (misma estructura que R1; filas por sentido, rango de velocidad y montaje).

**Tabla R3 · Bache frente a camino malo**

| Variable | n bache | n camino malo | AUC (IC 95 %) | Exploración (AUC) |
|---|---:|---:|---|---|
| Duración del evento | | | | 0,74 a 0,79 dentro de sesión; 0,72 entre sesiones |
| Amplitud | | | | ≈ 0,5 |

Nota: si la campaña va a evaluar una regla de clasificación por duración (no solo el AUC), el umbral de duración también debe congelarse antes con datos de exploración. Hoy no está congelado.

**Tabla R4 · Reestimación del desfase de las marcas** (mediana, p10, p90; comparar con 2,5 s y 1,4 a 4,8 s).

**Gráficos**
- G1: recall frente a alertas/km en el recorrido reservado, con los dos puntos (V0 y congelada) sobre la curva de exploración.
- G2: histograma del desfase marca − detección de los pares emparejados.
- G3: mapa con marcas emparejadas, marcas sin detección y detecciones sin marca.
- G4: recall y alertas/km por condición (pequeños múltiplos, un panel por métrica).

## 6. Calendario de redacción

| Fecha | Hito |
|---|---|
| 16 al 22/11 | Campaña de campo, ficha de sesión, ensayos T-03/T-04/T-05/T-06 |
| 23 al 27/11 | Validación final (R1 a R4), decisiones T-07/T-17, controles T-18 |
| Lunes 30/11 | Borrador completo |
| 1 y 2/12 | Revisión |
| Jueves 3/12 | Entrega (un día de margen) |

**Nota de fecha:** en 2026 el 4 de diciembre es **viernes**, no jueves. Si la entrega es el viernes 4/12, el plan deja un día de margen entregando el jueves 3/12; si la entrega es el jueves 3/12, no hay margen y el borrador debe adelantarse. Confirmar la fecha con la rúbrica.

## 7. Commits propuestos del 14/11 (sin ejecutar)

1. `Agregar matching uno a uno entre detecciones y marcas (T-12)`: `src/matching.py`, `tests/test_matching.py`, `scripts/evaluate_matching.py`, `docs/etapa3/T12_MATCHING.md`, línea de `.gitignore` de T12.
2. `Agregar componente vertical opcional al V0 y estudio de sensibilidad (T-11)`: `src/config.py`, `src/preprocessing.py`, `src/analyzer.py`, `src/sensitivity.py`, `src/sensitivity_plot.py`, `scripts/sensitivity_sweep.py`, `tests/test_sensitivity.py`, `docs/etapa3/T11_SENSIBILIDAD.md`, `configs/v0_candidata_2026-11-14.json`, línea de `.gitignore` de T11.
3. `Agregar filtros por fecha, tipo y area al mapa compartido (T-18)`: `src/shared_map.py`, `src/database.py`, `src/central_api.py`, `tests/test_map_filters.py`, `deploy/ROLES_MAPA_APK.md`.
4. `Registrar evidencias y decisiones de Etapa 4`: `docs/etapa3/BACKLOG.md`, `docs/etapa3/EVIDENCIAS.md`, `docs/etapa3/DECISIONES_ETAPA4.md`, `docs/etapa3/PLAN_ETAPA4.md`, líneas restantes de `.gitignore`.

Los resultados en `outputs/` quedan fuera de Git (contienen trayectorias); se citan por ruta y por los hashes de entrada guardados en `configs/v0_candidata_2026-11-14.json`.
