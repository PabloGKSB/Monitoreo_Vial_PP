# Evidencias de inicio de Etapa 3

Corte inicial: **2026-10-09**. Actualizacion documental: **2026-10-30**; EV-24 a EV-26 el **2026-11-14**.
Este registro distingue inspeccion actual, resultados historicos y trabajo
planificado. EV-01 a EV-16 conservan el alcance de sus fechas. EV-17 a EV-23
registran los incrementos posteriores; no se interpretan sus resultados como
si se hubieran obtenido en los cortes antiguos. Los RAW se conservan intactos.

## Fuentes verificadas

| ID | Fuente | Evidencia y limite |
|---|---|---|
| EV-01 | [Backlog heredado](../etapa2/BACKLOG.md), [contexto Etapa 2](../../CONTEXTO_ETAPA_2.md) | 26 HU, 18 T y 10 D; identificadores, titulos y vinculos de referencia. Estados fechados el 27/09; actualizar con fuentes posteriores. |
| EV-02 | [Android A1](../etapa2/IMPLEMENTACION_ANDROID_A1.md), [A2](../etapa2/IMPLEMENTACION_ANDROID_A2.md), [A3](../etapa2/IMPLEMENTACION_ANDROID_A3.md), [B1](../etapa2/IMPLEMENTACION_ANDROID_B1.md) | Implementacion, compilaciones y pruebas historicas. A3 registra 27 pruebas JVM y Lint sin errores. No se ejecuto Gradle en esta revision. |
| EV-03 | [Captura corta](../etapa2/REVISION_CAPTURA_PROPIA_20260927_204012.md) y [prolongada](../etapa2/REVISION_CAPTURA_PROPIA_20260928_140148.md) | Cinco flujos inerciales y GPS exportados. Prueba de 20 min: 603.097 muestras escritas, 2.315 descartes y huecos; no acredita continuidad sin perdidas. |
| EV-04 | [Adaptador](../etapa2/ADAPTADOR_NATIVO_V0.md), [codigo](../../src/native_loader.py), [pruebas](../../tests/test_native_loader.py), [analizador](../../src/analyzer.py) | capture-preview-2 selecciona inspeccion nativa: relojes, sensores separados, GPS, calidad y marcas. Las detecciones automaticas nativas no estan habilitadas. |
| EV-05 | [Campana local](../CAMPANA_PILOTO_2026_09_25.md), [revision](../REVISION_CAMPANA_2026_09_26.md), [retraso](../PRUEBA_RETRASO_2_5_SEGUNDOS.md), [dataset](../../src/pilot/dataset.py), [evaluacion](../../src/pilot/evaluation.py), [pruebas](../../tests/test_pilot.py) | Features y comparacion umbral/RF ejecutadas; LOCO agrupa ida/vuelta y aplica purga. Etiquetas normales candidatas, marcas retrospectivas y montaje confundido con ruta limitan conclusiones. |
| EV-06 | [RoadSens](../etapa2/EXPERIMENTO_ROADSENS4M.md), [codigo](../../src/pilot/roadsens.py), [pruebas](../../tests/test_roadsens.py) | Auditoria, ventanas, folds por archivo y transferencia implementados. RF externo F1 macro 0,695; transferencia local precision BACHE 0,299, F1 0,458. No es validacion de deteccion continua. |
| EV-07 | [Calidad](../../src/quality.py), [GPS](../../src/gps.py), [mapas](../../src/maps.py), [app](../../app.py) | Reportes y mapa locales; huecos GPS separan polilineas. Falta bloqueo general por calidad INVALID y mapa alimentado por endpoints centrales. |
| EV-08 | [Informe de Etapa 2](../etapa2/entrega/Informe_Etapa2_Monitoreo_Vial_Pablo_Gomez.docx), [registro de entrega](../etapa2/entrega/LEEME_ENTREGA.md) | Ocho capturas reales de distintas sesiones y vista logica nativa. Evidencia visual; no sustituye prueba integrada de nueva marca, deshacer y lectura de ZIP. Pablo informo envio el 02/10. |
| EV-09 | [run_tests.py](../../run_tests.py) y [tests](../../tests) | Ejecucion del 09/10: **38 passed in 12.74s**, exit code 0. No reentrena modelos ni repite campanas fisicas. |
| EV-10 | Inspeccion local de Git y archivos, 09/10, previa al incremento API | Cambios de V0 y archivos nativos/RoadSens aun modificados o sin seguimiento. En ese corte inicial no habia API; EV-12 registra su implementacion posterior. Migraciones centrales y despliegue siguen pendientes. No se hizo commit ni push. |
| EV-11 | Fuente Android actual inspeccionada, 09/10 | Proyecto y modulos presentes; SensorManager registra sensores; GPS usa LocationManager; escritor usa ArrayBlockingQueue y cuenta offer fallidos. FusedLocationProviderClient y Room no se acreditan. |
| EV-12 | [API](../../src/api.py), [pruebas](../../tests/test_api.py), [contrato](CONTRATO_API.md), [revision](REVISION_API_LOCAL.md) | Carga ZIP, trabajo local acotado, estados/resultados, mapa y errores implementados; ZIP real del 28/09 inspeccionado. Ver resultados reproducibles y limites en la revision. Sin usuarios, base central, despliegue ni detector. |
| EV-13 | [Politica](POLITICA_CALIDAD.md), [codigo](../../src/processing_policy.py), [pruebas](../../tests/test_processing_policy.py), [estados UI](../../tests/test_app_quality.py) | INVALID bloquea procesamiento/deteccion; bloques y ventanas no cruzan huecos, falta de observaciones no se presenta como BUENO y no evaluado no es cero. ZIP real mantiene avisos. T-10 verificada tecnicamente, no detector validado. |
| EV-14 | [Integracion](INTEGRACION_SUPABASE.md), [autenticacion](../../src/auth.py), [repositorio](../../src/database.py), [API central](../../src/central_api.py), [migracion](../../migrations/versions/0001_central.py) | Supabase JWT, consultas privadas, historial y persistencia probados con tokens EC sinteticos y SQLite. Revision PostgreSQL compila y prueba PostGIS real queda omitida. Suite: 87 passed, 1 skipped, 1 warning in 6.72s. No conexion ni cuentas Supabase reales, despliegue o cambio Android. |
| EV-15 | [Conexion real y limites](INTEGRACION_SUPABASE.md), [rol backend](../../migrations/versions/0002_backend_role.py), [pruebas runtime](../../tests/test_backend_postgres_live.py) | 16/10: proyecto monitoreo-vial conectado, revisiones 0001/0002 aplicadas, PostGIS/RLS/FK comprobados, rol sin BYPASSRLS y TLS cliente-pooler verify-full. Siete pruebas runtime aprobadas con rollback y arranque central 200/401. Cero cuentas Auth; login real y TLS pooler-Postgres pendientes. Sin despliegue ni cambios Android. |
| EV-16 | [Validacion de cuentas/cliente](VALIDACION_CUENTAS_CLIENTE.md), [cliente](../../web/client.js), [prueba integrada](../../scripts/validate_accounts.py), [despliegue preparado](../../deploy/README.md) | 16/10: dos correos confirmados por Pablo, dos cuentas con ZIP real completado, mapas/resultados/originales y ocho accesos cruzados 404. Renovacion y cierre reales; cliente probado en Edge sin errores JS o tokens persistentes. 106 pruebas Python aprobadas y siete JS. Respaldo local verificado y retencion simulada. Docker sin ejecutar; Railway, TLS upstream, respaldo externo/restauracion y APK pendientes. |

## Incrementos posteriores al corte del 16 de octubre

| ID | Fecha y fuente | Evidencia y limite |
|---|---|---|
| EV-17 | 18/10: [TLS y contenedor](../../deploy/VALIDACION.md), [recuperacion](../../deploy/RECUPERACION.md), [Actions 39156129313](https://github.com/PabloGKSB/Monitoreo_Vial_PP/actions/runs/39156129313) | Ambos tramos TLS verificados. Commit 78f1ac9: build Linux y restauracion sintetica PostGIS aprobados, hashes/SRID/aislamiento comprobados. El registro privado recovery-run-39156129313.json conserva resultado y limites: no se recuperaron Auth ni copia externa real ni se desplego Railway. |
| EV-18 | 23/10: [roles/mapa/APK](../../deploy/ROLES_MAPA_APK.md), [integracion V0](../../deploy/INTEGRACION_V0.md), [Google](../../deploy/ACCESO_GOOGLE.md) | Google PKCE, permisos firmados de usuario/analista y V0 integrado en web/Android. El titular autorizo compartir recorridos completos entre autenticados y analisis de cargas ajenas por el analista; originales descargables limitados a su propietario. No hay mapa anonimo. Nueva captura propia seguida de carga sigue pendiente de aceptacion. |
| EV-19 | 23/10: [detector compartido](../../src/shared_detection.py), [pruebas](../../tests/test_shared_detection.py), registros privados shared-detection-backfill-report.json y shared-detection-phone-report.json | Seis trabajos EVALUATED, 53 candidatos y 53 marcadores rojos en telefono. Inspeccion/originales conservados, sin cambios de esquema. Proyeccion experimental con bloqueo por calidad/cortes, no confirmacion de baches ni precision/recall por evento. |
| EV-20 | 23/10: [diseno Android](../../deploy/DISENO_APK.md), registro privado design-review/report.json | Interfaz reorganizada, APK compilada y 30 pruebas unitarias historicas aprobadas. Revision visual directa de navegacion y temas en telefono; cero capturas iniciadas/cargas durante esa revision. Instrumentacion no termino y no cuenta como aprobada. |
| EV-21 | 25/10: [infraestructura Railway](../../deploy/DESPLIEGUE_RAILWAY.md), lectura/comparacion privada de variables | CLI autenticada, Hobby activo, servicio privado, volumen 5 GB, dominio y 14 variables verificados; una replica, limites 1 CPU/1 GB. Cero despliegues activos en ese corte. Respaldo PostgreSQL/Auth y copia externa de originales pendientes; no se reinicio API local. |
| EV-22 | 30/10: revision para entrega; borrador Word, fuente y agenda conservados localmente fuera de Git | Ejecuciones nuevas: pytest 147 aprobadas/8 omitidas/2 avisos en 17,62 s; cliente web 14 aprobadas; APK compilada y Android 30 unitarias aprobadas con --rerun-tasks, XML de las 12:22 UTC. Rubrica 2026 contrastada y plantilla Word del autor identificada. Retroalimentacion etapa 2 transcrita por Pablo: nota 7.0, sin correcciones especificas. Ensayo fisico del dia y version final de informe pendientes al crear este registro. |
| EV-23 | 30/10: [resultado del ensayo real](RESULTADO_ANOTACION_2026_10_30.md), [protocolo](ENSAYO_ANOTACION_2026_10_30.md), informes privados e3-annotation/report.json y e3-annotation-gps/report.json | UI y burbuja: dos marcas, deshacer segunda, cerrar y exportar desde APK; snapshots intermedios, ID, relojes, CRC/SHA y lectura V0 comprobados. Guardia sin marcas conserva inicio y muestra aviso. Duraciones 74,853/223,639 s, cero descartes y pendientes. GPS no recibio fijaciones; V0 INVALID/BLOCKED_INVALID, evento null. T-09/E3-02 verificadas; T-07 sigue parcial por V1. Dos ensayos locales conservados, cero subidas; preferencias restauradas. |
| EV-24 | 14/11: [T-12 matching](T12_MATCHING.md), [codigo](../../src/matching.py), [pruebas](../../tests/test_matching.py), [script](../../scripts/evaluate_matching.py), resultados en outputs/reports/matching | 17 pruebas de matching y suite completa 164 aprobadas/8 omitidas (pytest con --basetemp local por permisos de %TEMP%). Tabla reproducida: Monte Oscuro 28/21/12, Las Mariposas 18/16/7, total 46 referencias/37 detecciones/19 pares; recall 41,3 % (IC Wilson 95 % 28,3-55,7), 2,70 alertas/km, desfase mediano 2,36 s. CSV identicos salvo ruido de 1e-15 en score. Datos de exploracion con parametros mirados sobre ellos; detecciones sin marca son sin referencia, no FP. FP/km y recorrido reservado pendientes. |
| EV-25 | 14/11: [T-11 sensibilidad](T11_SENSIBILIDAD.md), [barrido](../../src/sensitivity.py), [grafico](../../src/sensitivity_plot.py), [script](../../scripts/sensitivity_sweep.py), [pruebas](../../tests/test_sensitivity.py), [configuracion congelada](../../configs/v0_candidata_2026-11-14.json); resultados en outputs/reports/sensibilidad | Protocolo y regla de decision (presupuesto 5 alertas/km, maximo recall, desempate, consistencia por recorrido, ganancia minima 3 marcas) escritos antes del barrido. 90 configuraciones evaluadas; la base reproduce T-12 (46/37/19). Elegida: componente vertical (sensor de gravedad), ventana 0,5 s, umbral 3,25: 30/46, recall 65,2 % (IC 50,8-77,3), 4,53 alertas/km, 2,34 sin referencia/km. Ganancia +11 = +7 por bajar umbral y +4 por la senal vertical al mismo presupuesto. 13 pruebas sinteticas. Datos de exploracion: recall sesgado hacia arriba; ventana elegida inestable entre recorridos; validacion en recorrido reservado pendiente. |
| EV-26 | 14/11: [decisiones](DECISIONES_ETAPA4.md), [plan Etapa 4](PLAN_ETAPA4.md), [filtros](../../src/shared_map.py), [pruebas](../../tests/test_map_filters.py), [contrato del mapa](../../deploy/ROLES_MAPA_APK.md) | GET /v1/map acepta since/until (fecha de carga, SQL), kind, event_type y bbox; 11 pruebas incluyen entradas invalidas (422). Inspeccion Android: GPS_PROVIDER sin Play Services, CSV en flujo sin Room; desviaciones T-03/T-05 propuestas con motivos e impacto, sin aprobar. Idempotencia T-17 disenada, no implementada. Sin ensayos en telefono ni despliegue en este corte. |

Proyecto Android actual:
`App_apk/AnotadorVial`, dentro de este repositorio.
Archivos comprobados bajo `app/src/main/java/com/monitoreovial/anotador/`:
`MainActivity.kt`, `OverlayService.kt`, `ui/MonitoringApp.kt`,
`session/SessionClock.kt`, `storage/AnnotationCsvStore.kt`,
`capture/RecordingService.kt`, `capture/ImuSessionWriter.kt`,
`capture/GpsCollector.kt`, `capture/ImuArchive.kt` e `history/TripHistory.kt`.

## Verificacion reproducible

Desde la raiz del V0:

```powershell
.\.venv\Scripts\python.exe run_tests.py
git status --short
```

Los informes de campanas identifican sus entradas y ejecuciones. Los RAW y
outputs pueden estar excluidos de Git; conservar sus hashes y el paquete
experimental para reproducirlos sin publicar trayectorias privadas.

## Restricciones vigentes al actualizar el registro

- La captura prolongada tiene huecos y descartes. Su causa no esta aislada.
- La lectura nativa esta resuelta y hay deteccion compartida experimental;
  no equivale a un detector nativo validado ni al contrato V1 completo.
- Los tests de software no miden error GPS real, bateria o repetibilidad fisica.
- Los experimentos por ventanas no ofrecen FP/km ni matching de episodios.
- Railway y Hobby fueron verificados el 25/10; la infraestructura no acredita
  URL operativa ni despliegue terminado. Los cambios posteriores a 78f1ac9
  permanecen locales segun la revision de Git del 30/10.

## Retroalimentacion de Etapa 2

El 30/10 Pablo transcribio la respuesta del profesor a Etapa 2: «Hola Pablo.
Muy buen Informe Etapa 2. Te he calificado con Nota 7.0». No comunico
correcciones especificas. La fecha exacta y encabezado del correo no se han
adjuntado; el 30/10 corresponde a su registro en esta revision.

| ID | Comentario y origen | Fecha | Cambio asociado | Evidencia de comprobacion | Estado |
|---|---|---|---|---|---|
| FB-01 | Informe de Etapa 2 valorado positivamente, nota 7.0; transcripcion del autor | Correo: fecha no registrada; comunicado 30/10 | Se mantiene la linea base; no se derivan correcciones especificas. Mejoras internas documentadas en EV-17/22 y cambios de alcance en EV-18. | Transcripcion del usuario; cabecera original pendiente si se requiere | REGISTRADA; sin correcciones especificas |

La nota de Etapa 2 no sustituye la evaluacion de Etapa 3. Si se comunica alguna
observacion adicional, agregarla con su fuente y enlazar accion/comprobacion;
no atribuir las mejoras tecnicas internas a correcciones docentes inexistentes.
