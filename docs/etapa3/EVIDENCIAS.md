# Evidencias de inicio de Etapa 3

Corte inicial: **2026-10-09**. Actualizacion documental: **2026-12-02**; EV-24 a EV-26 el **2026-11-14**, EV-27 el **2026-11-22**, incrementos hasta EV-51 el **2026-11-30**, EV-52 a EV-57 el **2026-12-01** y EV-58 a EV-60 el **2026-12-02**.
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

**EV-27 (22/11, Etapa 4):** [ensayo de continuidad](ENSAYO_CONTINUIDAD_2026_11_22.md).
Cuatro capturas estacionarias, primeros 600 s comparados: encendidas 1/3 con
308.555/308.611 muestras IMU y 586/590 GPS, calidad OK; bloqueadas 2/4 con
115.892/107.563 IMU y 45/55 GPS, calidad WARNING. GPS se interrumpe cerca de
61 s y giroscopio/gravedad cerca de 181 s en ambas bloqueadas, con servicio
todavia en primer plano. Los cuatro ZIP pasan CRC/SHA, igualdad de metadatos/
anotaciones y lector nativo; cero descartes de cola no implica continuidad.
Mapa de la captura 2 separa tres tramos sin unir huecos. Supabase reactivado,
TLS en ambos tramos, dos cuentas reales y ocho comprobaciones segun roles,
sin trabajos nuevos; Google interactivo en APK comprobado con el titular:
rol Analista, historial/espacio de analisis y mapa con 53 candidatos, teselas
visibles y paginacion de cinco a seis recorridos. Python 188 aprobadas/
8 omitidas, web 14 y JVM 30 aprobadas. Con alimentacion y ADB: no mide autonomia
ni precision vial. E3-12 ejecutada para diagnostico estacionario; T-04/T-06
siguen parciales, 10/18 = 55,6 %. Datos y comprobadores privados en .api_local.

**EV-28 (25/11, Etapa 4):** [activacion Railway](../../deploy/DESPLIEGUE_RAILWAY.md).
API y web HTTPS operativas, despliegue SUCCESS de fuente revisada (136 archivos).
Seis originales trasladados al volumen privado con SHA-256 y permisos correctos;
persistencia de archivos/marcador comprobada entre despliegues. Trabajador local
detenido, unico proceso remoto uid 10001, preflight TLS/rol limitado aprobado.
Correccion de HOME tras bajar privilegios y 12 pruebas de arranque/despliegue
aprobadas. Dos cuentas reales, ocho controles cruzados, mapa/filtro/refresh,
descargas propias con hash y rechazo 422 sin trabajos nuevos comprobados.
Llave SSH temporal revocada. Respaldo externo cifrado del 22/11 descargado y
verificado; sin automatizacion ni recuperacion completa Auth ensayada.
Redirects confirmados por el titular, quien tambien confirma el 25/11 ingreso
con Google y mapa funcional en la web publica, y posteriormente el ingreso
con Google en la APK. Aceptacion manual reportada por el titular. No acredita
una captura nueva ni la carga del ZIP desde el telefono. Nueva captura/carga
APK sin USB pendiente. No corrige continuidad bloqueada ni
idempotencia; T-17/E3-08 siguen parciales, recuento 10/18 = 55,6 %.

**EV-29 (25/11, Etapa 4):** [correccion de subida APK](../../deploy/ROLES_MAPA_APK.md).
Captura estatica propia de 61 s exportada por el titular: ZIP 916.695 bytes,
ocho entradas, CRC valido y anotaciones coincidentes; no estaba corrupto.
Fallo local antes de enviar: `File.createTempFile` creaba la salida y
`ImuArchive.create` la rechazaba por existente. Se usa una ruta UUID nueva en
cache, conservando la prohibicion de sobrescribir. Se borra el aviso anterior
al reintentar manualmente. Android 32 pruebas JVM aprobadas, dos nuevas para
preparacion temporal y conservacion de archivos; build e instalacion de APK
como actualizacion aprobados. Confirmadas 54 entradas locales y anotaciones
sin cambios y origen Railway conservado; copia privada del ZIP y APK anterior.
No hubo captura activa al actualizar. Verificacion posterior al reingreso
Google: el titular subio la prueba estatica, encontrada en Railway COMPLETED,
916.695 bytes, calidad OK, 56 posiciones GPS y cero descartes de cola.
Conteos de sensores iguales a la copia local; siete trabajos en historial y
captura incluida en mapa compartido (un tramo, seis candidatos experimentales).
Mapa visible en APK con siete recorridos. API local detenida y sin adb reverse;
cable conectado para revision, desenchufe fisico no observado. El comprobador
solo hizo lecturas de trabajos/mapa y cerro su sesion propia; no duplico la
carga ni descargo el original de otro propietario. Resultado y captura de
pantalla privados bajo phone-review-2026-11-25/upload-fix. No acredita baches
reales, continuidad bloqueada ni precision vial; 10/18 tareas originales.

**EV-30 (26/11, Etapa 4):** captura nueva aportada por el titular, revisada
localmente; nombre de archivo no utilizado para inferir condicion estatica.
SHA-256 `e9ca8a977cee971e83f10fbe553be10e3c7d31524b6cefca774a1bbce6a1adec`.
ZIP 11.014.467 bytes, ocho entradas, CRC correcto y perfil capture-preview-2.
Duracion 754,406 s, distancia GPS observada 3,076 km, 752 posiciones a 1 Hz,
precision horizontal estimada mediana 3,79 m; cinco flujos inerciales con
77.589-77.595 registros a 102,87 Hz, intervalo maximo 9,72 ms y sin cortes
detectados. Todos los sensores OK, cero descartes y pendientes, COMPLETED.
El titular confirma telefono fijo, ligeramente inclinado a la derecha y
pantalla encendida durante toda la captura. No prueba captura bloqueada.
Diez marcas: siete LOMO_DE_TORO y tres CAMINO_MALO; ninguna BACHE. Ensayos
locales sin ajustar parametros: configuracion compartida actual 3,5 produce
cero candidatos; candidata vertical congelada el 14/11 (3,25) produce dos,
uno emparejado temporalmente con CAMINO_MALO usando desfase 1-4,5 s.
Los lomos se excluyen del indicador BACHE/CAMINO_MALO y camino malo puede
ser un tramo: no se acredita sensibilidad a baches ni FP/km ni validacion
reservada formal. Informe interactivo y recibos en .api_local/capture-review-20261126,
sin publicar coordenadas ni modificar el ZIP, algoritmos, configuracion o nube.

**EV-31 (26/11, Etapa 4):** ensayo supervisado Random Forest multiclase local,
autorizado por el titular para explorar la utilidad de la nueva captura.
Pablo confirma marcado al pasar por el lomo: desfase nuevo cero, anterior
2,5 s. Protocolo guardado antes del ajuste: ventanas de 1,5 s, semilla 42,
200 arboles, hoja minima 2, clases balanceadas, sin busqueda de parametros.
Cuatro sesiones, tres grupos de corredor; 63 marcas manuales aceptadas
(39 BACHE, ocho LOMO_DE_TORO y 16 CAMINO_MALO) y 63 normales candidatas
sin revision, fuera de las marcas y con velocidad >=5 km/h. Una ventana
por referencia; las filas de sensor no se cuentan como ejemplos distintos.
Conjunto principal de 36 estadisticos de magnitud, sin velocidad/ejes,
coordenadas ni identificadores como predictores. Imputacion solo en train.
Evaluacion principal: corredor/sesion completos fuera, purga espacial de
train a 50 m del recorrido test. F1 macro cuatro clases 0,354; referencia
de clase mayoritaria 0,167. En los siete lomos nuevos: uno reconocido,
tres confundidos con BACHE y tres con normal candidato. Evaluacion secundaria
compartiendo sesiones pero excluyendo vecinos del episodio a 50 m: F1 macro
0,514; cuatro de siete lomos nuevos reconocidos, uno como BACHE y dos como
normal candidato. Es exploratoria y no acredita desempeno en otra sesion.
Se presentan tambien variantes con velocidad y ejes, y ensayo manual de
tres clases (F1 macro principal 0,242); ninguna resuelve la generalizacion.
Limites: solo ocho marcas de lomo, clase asociada a sesion/fuente, normales
provisionales, marcas sin revision independiente y camino malo sin intervalos.
Es clasificacion de ventanas localizadas por anotaciones, no deteccion
continua ni FP/km. No justifica reemplazar el detector publicado.
Artefactos privados: .api_local/capture-review-20261126/rf-f1a037d463:
protocolo, hashes de siete entradas, dataset, auditorias, predicciones,
resultados e informe-random-forest.html. Recalculo independiente de matrices
y F1 correcto. No modifica fuentes RAW, API, configuracion congelada ni nube;
no cierra tareas adicionales del backlog original.

**EV-32 (27/11, Etapa 4):** revision de tres segundos solicitada por el titular,
quien precisa que marco despues del paso por el lomo mientras continuaba
la respuesta del vehiculo. Refina el desfase cero asumido en EV-31; no se
conoce el retraso exacto ni se desplazan marcas a un pico elegido como verdad.
Graficos de las siete marcas con aceleracion lineal RAW y suavizada,
proyeccion vertical con signo usando gravedad, magnitud gyro y muestras GPS.
Suavizado offline de 12 Hz con funcion existente; sin cambiar el procesamiento
de produccion. Seis de siete extremos verticales absolutos en el contexto
[-3,+1,5] s preceden al toque; no se identifican como instante real del lomo.
En cuatro marcas, media GPS alrededor del toque al menos 1 km/h menor que
antes y despues (intervalos [-6,-3], [-1,5,+1,5], [3,6] s). Es descripcion
de velocidad a aproximadamente 1 Hz, no clasificacion ni medicion de frenado
con precision subsegundo. Falta el eje longitudinal del vehiculo.
Contraste RF posterior, sin busqueda de parametros: mismas 123 ventanas
(63 manuales y 60 normales candidatas), excluyendo tres normales de todas
las variantes por el margen ampliado. Se recalcula control de 1,5 s.
Separacion por sesion/corredor y purga 50 m: control reconoce 1/7 lomos
nuevos, tres segundos centrados 0/7 y tres segundos adelantados 0,5 s en
toda la sesion nueva 0/7. F1 macro global: 0,348 / 0,376 / 0,346,
respectivamente; el aumento global no mejora la clase lomo. Compartiendo
sesiones con exclusion del episodio y vecinos 50 m: 4/7, 1/7 y 3/7.
No se elige variante ganadora ni se presenta como nueva prueba reservada.
Mas contexto no resuelve por si solo esta representacion de 36 estadisticos;
no codifica explicitamente la secuencia frenado-paso-recuperacion.
Artefactos privados: .api_local/capture-review-20261126/three-seconds-20261127,
incluido revision-tres-segundos.html, protocolos previos al ajuste, auditoria
de exclusiones, predicciones y resultados. Matrices y F1 recalculados;
informe local con siete graficos sin errores JS y sin desborde global en
360/768/1024/1440 px. Siete hashes de entradas coinciden con EV-31.
Sin cambios a RAW, API, detector, configuracion congelada ni nube.

**EV-33 (27/11, Etapa 4):** sensibilidad a representaciones de picos solicitada
por el titular. Mismas 123 ventanas y mascaras de particion de la variante
adelantada de EV-32: captura nueva [-2,+1] s respecto al toque; anterior
[-4,-1] s (correccion de 2,5 s). Reglas fijadas antes del ajuste y aplicadas
sin consultar etiquetas: magnitud suavizada offline a 12 Hz; picos con
prominencia >=0,5 m/s2 en aceleracion y >=0,05 rad/s en gyro, separacion
nominal >=0,15 s, anchos a media prominencia en segundos. No se optimizan
estas constantes ni se usan como umbrales del V0.
Tres representaciones: altura maxima acc/gyro (dos variables), morfologia
de picos acc/gyro (32), y 36 resumenes RAW en recorte de 0,6 s alrededor
del maximo automatico. Recorte completo dentro de la ventana; centro
limitado por borde en 30/123 casos. No se descartan ventanas por amplitud
o ausencia de picos; maximos no se consideran obstaculos confirmados.
Mismo RF de EV-31/32 y purga 50 m. Captura nueva completa fuera: lomos
correctos 0/7, 0/7 y 1/7, respectivamente; confundidos como BACHE 6/7,
6/7 y 2/7. Compartiendo sesiones con exclusion de episodio/vecinos: 2/7
correctos en cada variante. F1 macro por sesiones 0,364 / 0,408 / 0,370.
La morfologia clasifica 23/39 BACHE como LOMO; su F1 global no justifica
afirmar una mejora al separar ambas clases. Altura maxima lineal suavizada
en esta muestra: BACHE 3,72-14,80 m/s2, LOMO 4,32-12,34 m/s2; solapamiento
descriptivo, no regla de clasificacion ni escala de gravedad.
Al reservar la captura nueva solo queda un lomo anotado en entrenamiento.
Comparaciones posteriores a inspeccionar los datos, sin validacion reservada,
con 60 normales candidatas sin revisar. No descartan el uso futuro de picos
con mas ejemplos, ni acreditan deteccion continua o FP/km.
Artefactos privados bajo .api_local/capture-review-20261126/peaks-20261127:
informe-picos.html, protocolo, dataset, auditoria de seleccion, mascaras de
particion, predicciones y resultados de todas las variantes. Recalculo de
F1/matrices y siete lomos por variante; informe con ocho graficos sin errores
JS ni desborde global en 360/768/1024/1440 px. Siete hashes RAW/CSV coinciden
antes y despues. Sin cambios al procesamiento oficial, configuracion, API,
APK o Railway; no cierra tareas adicionales del backlog.

**EV-34 (27/11, Etapa 4):** inspeccion del intervalo solicitado por Pablo,
exactamente un segundo antes y uno despues de cada marca LOMO (dos segundos).
Aclara que pulsa mientras continua el evento: no asumir que el toque marca
su final. Sin desplazar marcas ni seleccionar automaticamente sus limites.
Siete recortes completos, con aceleracion lineal RAW, magnitud suavizada,
proyeccion vertical con signo mediante gravedad y gyro; GPS a ~1 Hz solo
como contexto. Filtro existente offline de 12 Hz, sin alterar procesamiento.
Marca 6: maximo vertical suavizado +4,18 m/s2 a +0,70 s del toque; RMS vertical
1,03 antes / 1,55 despues y magnitud gyro RMS 0,133 / 0,223 rad/s. Acredita
movimiento posterior al toque, sin probar su causa fisica por si solo.
Marcas 1-5: RMS vertical disminuye despues del toque, con oscilaciones
posteriores visibles. Marca 7: vertical [-1,46,+1,57] m/s2 en el recorte;
mayor extremo en contexto [-3,+3] s a -2,21 s. Solo dos de siete extremos
verticales de ese contexto quedan en [-1,+1] s; no es sensibilidad del
detector ni demuestra que el evento terminara al presionar.
Pendiente revision del operador para delimitar cada episodio; movimiento
puede incluir rodadura, maniobra y toque. No se identifica eje longitudinal
del vehiculo ni frenado subsegundo por GPS. No se reentrena Random Forest.
Artefactos privados: .api_local/capture-review-20261126/mark-minus-plus-one-20261127,
revision-marca-menos-mas-un-segundo.html, curvas, exportacion de muestras
relativas, protocolo y mediciones antes/despues. Siete recortes de dos
segundos verificados, ocho graficos renderizados, botones de contexto
comprobados y sin errores JS ni desborde global en 360/768/1024/1440 px.
SHA-256 original intacto; sin cambios a API, APK, modelos o nube.

**EV-35 (29/11, Etapa 4):** atlas de revision manual solicitado para todas
las marcas CAMINO_MALO y LOMO_DE_TORO de la captura EV-30. Diez referencias
originales: CM-01..03 y LT-01..07, separadas por tipo y ordenadas por tiempo
dentro de cada grupo. Cada ficha muestra exactamente [-4,+4] s respecto
al toque: ocho segundos de contexto, sin desplazar ni reemplazar marcas.
Cuatro pistas sincronizadas: vertical con signo mediante gravedad,
magnitud de aceleracion lineal, magnitud gyro y velocidad GPS real a ~1 Hz.
Incluye RAW y suavizado offline de 12 Hz, sin reducir muestras. Todos los
recortes inerciales completos, sin inventar muestras ni etiquetar por picos.
HTML autonomo Revision_eventos_8_segundos.html y PDF homonimo de 11 paginas
(portada mas una ficha por evento), bajo la carpeta privada
.api_local/capture-review-20261126/eventos-8s-20261129. Indice por ID y
tiempo original, filtros por tipo, zoom, restauracion a ocho segundos,
escala vertical local/comun y campos de limites/tipo propuesto/comentarios.
Las propuestas manuales se exportan por accion explicita a JSON, separadas
de la etiqueta y el tiempo originales; quedan pendientes hasta revision del
operador. No se incorporan automaticamente al dataset ni entrenan modelos.
Verificacion: las diez marcas y epochs coinciden con el origen, todas las
ventanas duran ocho segundos y los ejes van de -4 a +4; aceleracion RAW y
tiempos comparados contra el ZIP. Controles, validacion de intervalos y
descarga de notas comprobados. PDF con un evento por pagina y sin notas
de prueba. Sin peticiones HTTP ni errores JS; sin desborde global a
360/768/1024/1440 px. SHA-256 de la captura intacto.
Esta entrega facilita identificar episodios con el titular: no acredita
limites fisicos, clasificacion, sensibilidad, FP/km o recuperacion de tareas
del backlog. Sin cambios a API, APK, algoritmos, umbrales o Railway.

**EV-36 (29/11, Etapa 4):** atlas HTML de toda la campana anterior solicitado
por el titular, separado por captura. Fuentes reales: Prieto_Norte,
Monte_Oscuro y Las_Mariposas, con sus CSV de anotaciones monte_Verde.
Incluye las 61 marcas de eventos (excluye inicio/fin de monitoreo): Prieto
7 (4 BACHE, 2 CAMINO_MALO, 1 LOMO); Monte Oscuro 32 (22 BACHE, 6 CAMINO_MALO,
3 GIRO, 1 OTRO); Las Mariposas 22 (13 BACHE, 5 CAMINO_MALO, 4 GIRO).
IDs PN-01..07, MO-01..32 y LM-01..22 en orden temporal por captura.
Por instruccion expresa se conserva exactamente [-4,+4] s respecto al
toque original, ocho segundos; no se aplica el desfase experimental de
2,5 s ni se centran ventanas en picos. Alineacion por epoch absoluto entre
SensorLogger y el CSV; el contador elapsed_ms del anotador queda separado.
Cuatro pistas reales: vertical con signo usando gravedad, magnitud lineal,
gyro y velocidad GPS; RAW y suavizado offline de 12 Hz sin reducir muestras.
Archivo autonomo Revision_campana_anterior_por_captura.html bajo
.api_local/campaign-review-20260925-20261129. No se genero PDF.
Carga de graficos al llegar a cada ficha, filtros por captura/tipo, escalas
locales/comunes, zoom, restauracion y propuestas manuales descargables.
Verificacion de las 61 marcas/epochs, ventanas y muestras RAW acc/gyro
contra los seis archivos originales; hashes coincidentes. Navegacion por
las tres capturas, filtros de los cinco tipos, escalas y descarga de notas
comprobados; sin errores JS/peticiones HTTP/desborde global en
360/768/1024/1440 px. Las notas de QA no forman parte de la entrega.
Conserva etiquetas originales; limites y clases propuestos pendientes de
revision humana. No confirma eventos ni clasificacion y no cambia fuentes,
API, APK, modelos, umbrales o Railway.

**EV-37 (29/11, Etapa 4):** contraste local de criterios propuestos por Pablo
tras revisar los atlas: camino malo como vibracion sostenida en [-3,+3] s,
bache como respuesta impulsiva con descenso de velocidad y lomo como otra
combinacion de pico/velocidad. Se registran como hipotesis, no reglas ciertas
ni etiquetas nuevas. Ventana de caracteristicas [-4,+4] s respecto al toque,
sin desplazarlo; duracion activa mediante RMS de bloques de 0,25 s, calibrado
por sensor al percentil 75 de normales candidatas solo de entrenamiento.
Forma/picos y doce caracteristicas GPS (nivel, variabilidad, pendiente,
descenso al minimo, recuperacion y descensos entre muestras). No se impone
un umbral de velocidad por clase. GPS no mide frenado subsegundo.
102 ventanas comunes: las 63 manuales (39 BACHE, 16 CAMINO_MALO, 8 LOMO) y
39 normales candidatas sin revisar. Se excluyen 24 normales previas por
cobertura/margen ampliado o solapamiento temporal, sin seleccionar amplitud.
Siete ventanas manuales contienen otra marca cercana; limites sin confirmar.
Cinco variantes RF fijas, 200 arboles/hoja minima 2/pesos balanceados/semilla
42, sin busqueda: control previo 1,5 s (alineacion historica), control 8 s,
duracion/forma, duracion/forma/velocidad y velocidad sola. Misma muestra y
particiones. Reserva de corredor completo (Monte Oscuro/Mariposas agrupados)
y purga de ventanas de train cuya huella GPS queda a <=50 m del recorrido
test. F1 macro cuatro clases: 0,348 / 0,299 / 0,328 / 0,375 / 0,271.
Control previo vs combinado: BACHE correctos 19/39 -> 20/39; CAMINO_MALO
1/16 -> 2/16; LOMO 1/8 -> 0/8. Con captura nueva completa fuera, combinado
0/7 lomos y 0/3 caminos malos; no generaliza suficientemente.
Prueba secundaria en diez episodios nuevos: excluye episodio, ventanas
solapadas y huellas vecinas a 50 m; permanecen otros ejemplos de la sesion.
Control previo 4/7 lomos y 1/3 caminos malos; duracion/forma 6/7 y 0/3;
combinado con velocidad 5/7 y 0/3. Indicio dentro de sesion, no validacion
independiente. En cada variante, reservando esa sesion queda solo un lomo
antiguo en train; su velocidad media de ventana es ~48 km/h frente a
mediana ~21 km/h en los siete nuevos. Clase y contexto estan asociados.
Control de tres clases manuales: F1 0,231 previo -> 0,272 combinado, sin
recuperar lomos fuera de sesion. No se afirma mejora de FP/km ni deteccion
continua: son ventanas ubicadas con anotaciones en datos ya inspeccionados.
Artefactos privados en .api_local/duration-speed-trial-20261129, incluido
Ensayo_duracion_velocidad.html, protocolos previos, dataset, bins RMS,
auditoria de exclusiones, mascaras/calibraciones y todas las predicciones.
Matrices/F1 recalculados; calibracion solo train y purgas de huellas GPS
recomprobadas; baselines coinciden con las caracteristicas previas.
Siete hashes de entrada y codigo del piloto oficial intactos. Informe sin
errores JS/peticiones HTTP/desborde global a 360/768/1024/1440 px; sin PDF.
Pendiente delimitar episodios/controles normales con el titular y obtener
sesiones mixtas nuevas con prueba reservada. Sin cambio a modelos oficiales,
umbrales, API, APK o Railway; no cierra tareas nuevas del backlog.

**EV-38 (29/11, Etapa 4):** comparacion de similitudes solicitada por Pablo
para buscar formas/rangos comunes pese a la posicion variable del evento
respecto a la pulsacion. Conserva ventanas originales [-4,+4] s y marcas
sin mover; alineacion solo comparativa por correlacion normalizada sobre
solapamiento, con desplazamiento maximo +/-3 s y al menos 5 s comparados.
Tres metodos fijados: onda vertical con signo, promedio de las tres ondas
(vertical/magnitud lineal/gyro, mismo desplazamiento y pesos iguales), y
envolventes RMS de esas tres senales en bloques de 0,25 s. Sin invertir
signo, estirar tiempo, usar etiquetas o velocidad para calcular parecido.
Filtro existente offline de 12 Hz y remuestreo de comparacion a 50 Hz;
amplitudes/anchos se miden aparte en las muestras nativas. No se confunden
ondas normalizadas con amplitudes fisicas ni correlacion con probabilidad.
110 ventanas: 63 referencias principales (39 BACHE, 8 LOMO, 16 CAMINO_MALO),
8 controles manuales GIRO/OTRO y 39 normales candidatas sin revisar.
Ejemplos de envolventes: PN-01/MO-07 (BACHE), r=0,860, mover B -1,50 s;
LM-21/CM-03 (CAMINO_MALO), r=0,785, mover B +2,75 s. Contraejemplo entre
clases: MO-15 BACHE/LM-14 CAMINO_MALO, r=0,852. Parecido no implica clase
exclusiva ni obstaculo confirmado. Rankings excluyen propia ventana y
solapamientos temporales de la misma captura; anotan captura/corredor.
Bandas descriptivas Q10-Q90 de maximos absolutos verticales suavizados:
BACHE 2,80-5,98 m/s2, LOMO 3,46-5,82, CAMINO_MALO 2,33-5,40. La banda de
BACHE incluye 7/8 lomos y 9/16 caminos malos. Anchos medianos a media
prominencia del pico maximo: 0,049/0,086/0,039 s respectivamente; no son
duraciones fisicas del evento y dependen del filtro/muestreo. Intervalos
medianos de acumulacion de energia 10-90% dentro de 8 s: 4,89/5,34/5,79 s,
incluyen contexto. Se observan tendencias solapadas, no una firma universal.
Plantillas descriptivas: ejemplos reales centrales por etiqueta y medianas
alineadas con soporte >=70%, sin rellenar bordes sin cobertura. Separadas
de las plantillas de evaluacion, elegidas solo con train. Se reutilizan
las particiones/purgas de EV-37 para tres clases manuales (63 referencias)
y cuatro con normales provisionales (102). Se presentan 3 metodos x 2
reglas (vecino mas parecido / ejemplo central por clase), sin elegir modelo
para publicar. Plantillas de envolventes: F1 macro tres clases 0,407
(26/39 BACHE, 2/8 LOMO, 5/16 CAMINO_MALO), frente a 0,272 del RF de EV-37
en ese mismo problema. Con normales candidatas, F1 0,252 frente a RF 0,375:
no se acredita mejora para deteccion general, FP/km ni captura reservada.
Artefactos privados: .api_local/pattern-similarity-20261129, incluido
Similitudes_patrones_eventos.html, matrices de similitud/desfase, descriptores,
rankings por marca, protocolo y auditorias/predicciones de los doce controles.
Visor con amplitud fisica/normalizacion visual, superposicion original o
alineada, contraejemplos, plantillas y vinculos a las fichas originales.
Se corrige navegacion externa por ancla en el HTML de campaña anterior
para que abrir #MO-07 active su captura; datos de senal sin cambios.
Verificacion: desplazamiento conocido y su signo, invariancia ganancia/offset,
senales constantes, Pearson directo, simetria/cotas de matrices y recálculo
de F1/matrices. Referencias de evaluacion solo train, siete hashes de entrada
intactos, controles del visor y vinculos comprobados. Sin errores JS,
peticiones HTTP o desborde global a 360/768/1024/1440 px; sin PDF. No se
modifica fuente, etiqueta, algoritmo oficial, API, APK, umbral o Railway.

**EV-39 (29/11, Etapa 4):** ensayo solicitado de fusion de firmas en RF.
Mismas 102 ventanas/particiones de EV-37. Cinco variantes fijas: control
duracion/forma/velocidad, solo firmas, control + una plantilla central por
clase, control + hasta tres plantillas diversas y hasta tres sin velocidad.
Firmas de onda vertical, tres ondas y envolventes de EV-38. RF200/hoja2/
pesos balanceados/semilla42, sin busqueda. Cada fila de train excluye su
propio episodio, solapamientos y huellas vecinas <=50 m antes de seleccionar
sus referencias; test solo usa train. Referencias ausentes quedan NaN,
imputacion solo train; sin predictor de ID/coordenadas/reloj/desfase.
Cuatro clases, corredores reservados y purga: F1 macro 0,3752 / 0,3200 /
0,3751 / 0,3642 / 0,3518, respectivamente. Control vs una plantilla + base:
BACHE 20/39 -> 25/39; CAMINO_MALO 2/16 -> 1/16; LOMO 0/8 -> 0/8; normales
candidatos 29/39 -> 29/39. Exactitud 50,0% -> 53,9%, sin mejora equilibrada;
los ocho lomos siguen clasificados como BACHE. Tres clases manuales:
F1 0,2718 -> 0,2967 con una plantilla y 0,2921 con hasta tres. Secundario
con episodios de la misma sesion: hasta tres + base mantiene 5/7 lomos y
0/3 caminos malos, igual al control. Control reproduce exactamente EV-37.
Al reservar la nueva captura queda un solo lomo antiguo; su propia firma
de train no dispone de otro lomo independiente. No se inventan referencias.
Artefactos privados en .api_local/rf-signature-trial-20261129, incluido
Prueba_RF_con_firmas_temporales.html. Auditoria de 2.938 codificaciones:
se recomputan valores, seleccion, F1/matrices y exclusion consulta/test.
Siete hashes originales intactos. HTML sin errores JS/peticiones HTTP ni
desborde global a 360/768/1024/1440 px; sin PDF. Siguen pendientes limites,
normales verificados y sesiones mixtas nuevas. No se valida deteccion
continua ni se cambia fuente, modelo oficial, API, APK, umbral o Railway.

**EV-40 (29/11, Etapa 4):** revision solicitada exclusivamente de las ocho
tramas LOMO_DE_TORO: PN-03 y LT-01 a LT-07. Sin nuevo entrenamiento,
reasignacion de etiquetas ni nuevo analisis de baches. Ventanas originales
de -4 a +4 s, sin correccion de retraso; RAW y suavizado previo de 12 Hz
conservados. Vista diagnostica adicional de 4 Hz sobre la grabacion continua,
con el mismo filtro offline de segundo orden y proyeccion sobre gravedad.
Seis referencias nuevas muestran una secuencia ilustrativa cresta-valle-cresta:
separacion entre crestas 0,739-1,011 s. Seleccion visual posterior a observar
datos; no son limites del episodio, tiempos de ejes, regla automatica ni
validacion de una firma exclusiva. LT-06 conserva varios grupos ambiguos.
PN-03 tiene componente lento mucho menor: potencia Welch 0,5-4/0,5-12 Hz
18,0%, frente a 65,5-89,6% en las siete nuevas, sobre contexto completo ya
filtrado a 12 Hz. Media GPS antigua 48,1 km/h vs 10,4-25,0 nuevas; rigidez
del soporte/vehiculo no medidas. El grupo antiguo hacia -2,8 a -2,5 s se
mantiene visible; el maximo contextual posterior no se atribuye al lomo.
LT-04: maximo 12 Hz a +3,766 s vs maximo 4 Hz a -1,600 s; LT-05 alcanza
7,21 m/s2 a 12 Hz, por lo que no todos los lomos tienen picos pequenos.
Las diferencias son posibles contribuyentes, no una causa unica aislada
de la confusion del RF. Se verifica en las predicciones previas EV-39 que
los ocho lomos fueron BACHE y que al reservar la nueva captura queda un
solo lomo antiguo de entrenamiento; no se repite ni modifica el ensayo.
Entrega privada: .api_local/lomos-review-20261129/
Revision_precisa_lomos_de_toro.html, ocho fichas y diez graficos offline,
con notas por caso, metricas, extremos visuales y fuentes primarias.
Comprobados valores nativos, relojes y maximos previos; siete hashes fuente
intactos; HTML sin errores JS, peticiones HTTP ni desborde global a
360/768/1024/1440 px tras completar el redimensionado. Sin PDF ni cambios
en algoritmo, modelo oficial, API, APK o Railway. No cierra tareas originales.

**EV-41 (30/11, Etapa 4):** por autorizacion nueva de Pablo, entrenamiento
exploratorio binario BACHE/LOMO sobre las 47 referencias originales: 39/8.
Todos los casos retenidos, incluidos PN-03 y LT-06; sin normales, camino
malo, datos simulados o cambio de etiquetas. Protocolo escrito antes del
ajuste: RF200/hoja2/pesos balanceados/semilla42, sin busqueda. Control de
57 variables estaticas de forma/energia y velocidad; patron de 23 variables
de oscilacion lenta/rapida y cresta-valle-cresta; combinado de 80 variables.
Por igual para ambas clases, seleccion automatica del tramo de 2 s con
mayor energia de la senal vertical filtrada a 4 Hz dentro de -4/+4 s.
Filtrado sobre grabacion continua; sin crestas manuales, limites confirmados,
desfase del toque, IDs o coordenadas como variables. Sin exigir el rango
visual 0,74-1,01 s como regla de clase. No se ajusta tras observar salidas.
Prueba principal: mismos tres corredores completos y purga espacial de
EV-37, restringidos a dos etiquetas. Los tres modelos reconocen 0/8 lomos;
baches correctos control/patron/combinado: 24/39, 22/39 y 19/39; F1 macro
0,3380/0,3188/0,2879. Secundario: 47 marcas reservadas individualmente,
sin ventana solapada ni huella vecina <=50 m; sesiones compartidas.
Todos reconocen 5/8 lomos (5/7 nuevos), pero no los mismos cinco:
control LT01/02/03/04/06; patron LT01/03/05/06/07;
combinado LT01/03/04/06/07. Baches correctos 36/39, 32/39 y 37/39;
F1 macro 0,7740/0,6824/0,8017. El combinado recupera LT-07 y pierde LT-02
respecto al control. PN-03 falla en todos. No hay mejora de transferencia.
Recortes y secuencias automaticas no siempre coinciden con la ilustracion
visual: PN-03 toma +0,28/+2,28 s y LT-05 deja fuera una cresta anterior.
Datos ya revisados; la nueva captura no tiene BACHE. La particion primaria
deja un solo lomo para entrenar al reservarla, y dos baches al reservar
Monte Oscuro/Las Mariposas. No concluir separacion universal ni imposibilidad
del patron a partir de esta cobertura. Problema binario distinto del RF
anterior de tres/cuatro clases; no comparar directamente sus F1 globales.
Informe privado .api_local/lomo-bache-pattern-trial-20261130/
Entrenamiento_lomo_frente_bache.html; 8 fichas, 9 graficos y tabla de las
47 predicciones. QA: 23 variables recalculadas, 57 cotejadas, 50 particiones
auditadas, 282 predicciones y matrices verificadas; seis ajustes reproducidos.
Siete hashes originales intactos; HTML sin errores JS, HTTP ni desborde
global a 360/768/1024/1440 px. Sin PDF, pesos publicados, cambios en modelo
oficial, algoritmo, umbral, APK, API o Railway. No cierra tareas originales.

**EV-42 (30/11, Etapa 4):** ensayo solicitado de incluir CAMINO_MALO en
Control + patron. Conserva las 63 marcas originales (BACHE39/LOMO8/CAMINO16),
sin normales, simulacion o descarte de ambiguos. Protocolo previo: mismo
RF200/hoja2/pesos balanceados/semilla42, sin busqueda ni ajuste posterior.
Cuatro variantes fijas: control57, patron23, control+patron80 y extension101.
La extension agrega 21 descriptores de persistencia del contexto -3/+3 s:
24 bins RMS de 0,25 s en vertical, magnitud lineal y magnitud gyro, usando
fraccion/racha/numero de rachas de actividad relativa, ocupacion/entropia
de energia, maxima concentracion en 2 s y extension central de energia.
Actividad relativa >0,5 RMS del propio contexto, sin umbral de clase o
calibracion con test/normales. No equivale a duracion fisica confirmada;
un contexto de vibracion pequena uniforme puede resultar persistente.
No recibe limites manuales, IDs, coordenadas o desfase del toque.
Prueba por marcas con sesiones compartidas, 63 episodios fuera con purga
espacial >50 m y temporal >=8 s: aciertos B/L/C control27/5/5,
patron23/6/7, combinado26/6/5, extension31/6/7. Total combinado37/63 ->
extension44/63 (69,8%); F1 macro 0,555 -> 0,655. Frente al control,
F1 macro 0,528 -> 0,655. La extension mejora el total de baches y caminos
malos sin incrementar el numero de lomos correctos respecto al combinado.
Prueba por tres corredores completos con purga frente al recorrido de test:
control24/0/2, patron21/0/8, combinado22/0/5, extension25/0/5.
F1 macro respectivos 0,2692/0,3509/0,3139/0,3421. La extension mejora
parcialmente al combinado, pero todos mantienen 0/8 lomos; patron solo
recupera mas caminos malos a costa de baches. No hay dominio en todas
las clases ni validacion nueva independiente. La nueva captura no tiene
BACHE; nuevo CAMINO: extension1/3 en marcas y 0/3 entre capturas.
Comparacion apareada con EV-41: primeras tres variantes conservan variables
y exclusiones de las mismas 47 marcas antiguas de bache/lomo. Combinado
con tercera clase pasa de B37/L5 a B26/L6 en marcas (42/47 ->32/47),
con diez marcas originales enviadas a CAMINO_MALO. No comparar directamente
el 89,4% binario con la exactitud sobre 63 referencias y tres salidas.
Artefactos privados en .api_local/three-event-pattern-trial-20261130:
Entrenamiento_tres_eventos.html, inspector de 63 senales (16 caminos malos),
ocho matrices, tablas completas, variables/particiones y comparacion apareada.
QA: 44 descriptores recalculados, 57 columnas cotejadas, 66 particiones,
504 predicciones/matrices verificadas, ocho ajustes reproducidos y 288 bins
RMS nativos cotejados (un camino malo por captura, tres sensores).
Siete hashes originales intactos. Inspector revisado sobre las 63 marcas,
filtros/vacio y anchos360/768/1024/1440 sin desborde global, errores JS o
HTTP. Solo HTML, sin PDF ni pesos exportados/cambios a modelo oficial,
algoritmo, umbrales, APK, API o Railway. No cierra tareas originales.

**EV-43 (30/11, Etapa 4):** avance autorizado sin telefono de T-07/T-08/T-17/T-18.
Contrato minimo vial-capture-min-1 sobre preview-2, manifiesto SHA-256 completo,
ZIP determinista y compatibilidad historica; version desconocida, corrupcion,
archivo faltante/extra o manifiesto parcial se rechazan. Ficha previa en APK
con copia por captura, desconocidos explicitos, UUID/versiones y consulta
historica. Filtros APK de fechas de carga/capa/tipo/area, limpiar y paginacion
con filtros; las fechas usan zona del telefono y fin inclusivo. Web ya tenia
filtros y no se declaran pendientes otra vez.
API: repeticion propia propietario+SHA ->200/mismo ID/Idempotent-Replay;
primera o FAILED reintentado ->202; otra cuenta crea trabajo propio sin
revelar el anterior. Indice unico parcial y admision serializada protegen
carreras y cuotas; APK admite 200/202. Cola basada en jobs, original fsync
antes de QUEUED, reclamo condicional, ejecutor unico compartido con V0 y
recuperacion de PROCESSING tras reinicio; tamano/hash se comprueban de nuevo.
Una replica/proceso; no es cola distribuida ni recuperacion de perdida del volumen.
Migracion 0003 preparada y probada en SQLite y PostgreSQL 17.12 descartable,
incluidos duplicados preexistentes rechazados sin borrarlos, carreras de
replay/admisiones y un solo reclamo. No se probaron Supabase Auth/PostGIS
completos ni permisos del rol productivo en ese ensayo sintetico local.
Aceptacion con proceso real: API local recibe 202, se termina su proceso
durante PROCESSING, se reinicia y el mismo ID termina COMPLETED, conserva
original y reenvio devuelve200 sin segundo trabajo. PostgreSQL y APIs de
prueba detenidos al terminar. Recibos privados bajo .api_local/backlog-20261130.
Python212 aprobadas/8 omitidas optativas/2 avisos conocidos; web build/lint
y17 pruebas aprobados. Android37 JVM aprobadas, assembleDebug y lintDebug
aprobados (advertencias existentes); explicitar includeSubdomains=false
corrige tres errores de lint debug sin ampliar HTTP permitido.
ZIP JVM sintetico de diez entradas verificado en Python: nueve SHA, seis
flujos y anotaciones; metadata RAW intacta. Edge/API SQLite descartables:
roles, filtros, senales/exportaciones, reenvio200 sin duplicar, logout y
360/768/1024/1440 aprobados. Google y teselas interceptados solo en ensayo.
Documentacion y aceptacion pendiente en AVANCE_BACKLOG_2026_11_30.md y deploy/
CONTRATO_EXPORTACION_MINIMO.md, CARGAS_REINTENTOS_COLA.md. Sin telefono,
instalacion, migracion en Supabase, despliegue Railway, push o cambios al
detector/RF/umbrales. Mantiene10/18 hasta aceptaciones fisica/remota y alcance
del contrato; no repara continuidad bloqueada ni completa datos de campana.

**EV-44 (30/11, posterior a EV-43):** Pablo conecta el telefono y autoriza
revisarlo. APK debug del incremento instalada con `adb install -r`, mismo
certificado que la anterior, sin desinstalar ni borrar datos. Sus 151 archivos
originales conservan sus hashes. Captura tecnica estacionaria de 45 segundos,
pantalla encendida: dos marcas OTRO, deshacer una, cerrar; CSV final con
inicio/una marca/fin. Los cinco flujos IMU registran 4625-4632 muestras, sin
intervalos mayores de 100 ms; GPS sin posiciones. No acredita continuidad
bloqueada, autonomia, recorrido real ni precision. No se sube ni se usa para
entrenar. La ficha A aparece en el detalle y su metadata conserva exactamente
los mismos bytes tras guardar ficha B para futuras capturas. UUID/versiones y
desconocidos explicitos comprobados; preferencia tecnica retirada al terminar.
Dos exportaciones desde el boton real, sin compartir a otra app: ZIP identicos
de 575623 bytes, diez entradas, CRC y nueve SHA-256 aprobados por Python,
metadatos RAW intactos. SHA comun:
`3db1494fc2915a0fc3cca8bfcaf87f001a543ad66dff1ae7276440c5cc24901f`.
T-07 conserva pendiente acordar el alcance minimo frente a V1 completo;
T-08 requiere datos reales de vehiculo/montaje y ficha de campana.

Pablo inicia Google de forma interactiva en APK. GET reales del mapa sin
subir capturas: fecha futura da vacio, fecha de carga 26/11 inclusiva da una
carga con diez marcas, capa manual muestra diez marcas y tipo LOMO_DE_TORO
deja siete. Cargar siguiente pagina conserva capa/tipo y llega a ocho cargas
consultadas, manteniendo siete lomos. Area incompleta se rechaza, zona sin
datos da vacio y area amplia de Chile conserva las geometrías iniciales.
Capa candidatos da 59/0; limpiar restituye 59 candidatos, diez marcas y cinco
cargas consultadas. App queda en Mapa con sesion, sin filtros ni captura activa.
T-18 verificada: **11 V, 5 P, 2 N; 61,1 %** tecnico, no porcentaje global de
Etapa 4 ni aceptacion academica. Evidencia privada y protocolo en
`.api_local/backlog-20261130/phone` y
[avance del 30/11](AVANCE_BACKLOG_2026_11_30.md). Sin migracion en Supabase,
despliegue Railway, push ni cambios a detector/RF/umbrales. T-17 permanece
local: no se ensayan reenvios contra el servidor productivo anterior.

**EV-45 (30/11, posterior a EV-44):** Pablo autoriza nuevas pruebas para
cerrar backlog. Force-stop real durante una captura tecnica propia, sin
desinstalar ni borrar datos: cinco flujos legibles (4126-4134 muestras), una
marca conservada y ningun MONITOREO_FIN inventado. Historial "Requiere
revision", detalle "Revisar captura"; metadata RECORDING conservada como
RAW sin cierre confirmado. Antiguedad de ultima muestra frente al intervalo
monotono de force-stop: 0,896-1,178 s segun flujo. No garantiza tolerancia a
corte electrico: flush cada segundo y fsync al cierre normal son distintos.
Exportacion real de 508631 bytes, CRC/nueve hashes verificados por Python y
API local; calidad INVALID, politica bloqueada y event_count null. ZIP SHA:
`a90270d490ae252ab2f62d9cb964ac88314bd1c44a930b01600e57f363773224`.

Tras revisar ensayo/alternativas, Pablo delega elegir almacenamiento con
respaldo y acepta expresamente el contrato minimo. Se adopta CSV en flujo +
ZIP para T-05 y vial-capture-min-1 para T-07: ambas verificadas con desviaciones
explicitas; no se declara Room implementado ni V1 completo ni aprobacion
del profesor. Recuento en este corte: 13 V, 4 P, 1 N (72,2 % tecnico).
T-08 queda pendiente por solicitud expresa hasta recibir datos de cada
vehiculo/montaje, sin completarlos por inferencia.

Permiso preciso y aproximado revocados durante ensayo controlado, dialogo
Android rechazado: aviso "Sin permiso preciso", continuar sin GPS y captura
de los cinco sensores sin posiciones inventadas. Exportacion/CRC/nueve SHA y
lectura API/Python aprobadas; deteccion bloqueada. Permisos concedidos de
nuevo al terminar. Dos capturas preliminares recibieron autorizacion externa
antes de controlar el dialogo; se conservaron como ensayos y no se cuentan
como prueba de denegacion. No hay subidas nuevas ni cambios de produccion.
Detalle y limites en
[verificaciones adicionales](VERIFICACIONES_ADICIONALES_2026_11_30.md);
recibos/RAW/ZIP privados en `.api_local/backlog-extra-20261130`.

**EV-46 (30/11):** hipotesis de continuidad y ensayo negativo. Se incorpora
WAKE_LOCK normal y CapturePowerLease de 120 s renovada cada 30, solo durante
captura; liberacion por cierre/error/destruccion y deteccion de expiracion.
Metadata registra politica y condicion wake-up de sensores. Cuatro pruebas
nuevas de ciclo de vida; total41 JVM, assembleDebug/lintDebug aprobados,
cero errores/39 avisos de lint. APK con certificado coincidente instalada
mediante install -r. Referencias primarias Android en las verificaciones.

Los cinco sensores del M2007J3SY son no-wake-up. El ensayo llega a una
observacion de 601,08 s de pantalla apagada, servicio foreground y lock
activos. Los conteos se estancan alrededor del tercer minuto y se reanudan
parcialmente: lock parcial insuficiente. Se solicito desbloqueo para cerrar
y estudiar la configuracion especifica de la app; luego el titular aporta
campanas nuevas y ADB ya no detecta dispositivo. No se afirma cierre del
ensayo por UI, exportacion ni auditoria final del telefono en esta pasada.
Sin cambios de bateria globales, despliegue ni cierre de T-04/T-06. Recibos
`.api_local/backlog-extra-20261130/continuity-*.private.json`,
[resultado y limites](VERIFICACIONES_ADICIONALES_2026_11_30.md).

**EV-47 (30/11):** auditoria de dos campanas nuevas aportadas por Pablo,
con marcado retrospectivo (unos segundos despues, retraso exacto desconocido)
y pantalla encendida en ambas, confirmado por el titular. R1:
`recorrido_20261130_174909_519_anotaciones_imu_1796079989798.zip`,
978,991 s, 2,313 km GPS, ocho marcas (4 BACHE/2 LOMO/2 CAMINO_MALO), SHA-256
`5e482b9273f3faad9bbd9faab4b530938d7b50fa1475c582e2f91dcd6f909b9a`.
R2: `recorrido_2_20261130_190439_815_anotaciones_imu_1796079958679.zip`,
2990,098 s, 20,200 km, 42 marcas (23 BACHE/2 LOMO/17 CAMINO_MALO), SHA-256
`3c378c1eeb7397dd9f0a2067da2856e1a17ed42867b57117cb1a063291fa843e`.

Total3969,089 s (66 min09 s), 22,512 km, 50 referencias nuevas: 27/4/19.
Ambas COMPLETED/OK segun la politica vigente, CRC y nueve hashes aprobados,
2.041.271 muestras IMU entre cinco flujos a unos103 Hz, 3965 fijaciones GPS
a1 Hz, cero descartes/pendientes, cero relojes no crecientes; intervalo
maximo IMU9,814 ms. Cada GPS tiene una sola parte; intervalos maximos1,016/
1,763 s y precision horizontal mediana reportada3,818/3,813 m, no error real
medido. Archivos fuente inmutados; todas las marcas tienen asociacion GPS
y ventana -4/+4 completa. No se asume retraso fijo de2,5 s ni se mueve RAW.

Cuatro referencias de R2 tienen ventanas solapadas entre clases:
LT-02/B-03 (4,774 s entre marcas) y B-14/CM-03 (5,088 s). Requieren revisar
episodios antes de tratarlas como ejemplos limpios. 37/42 marcas de R2 estan
a<=50 m de trayectorias ya utilizadas; cuatro de ocho marcas de R1 estan
cerca de la trayectoria de R2. Proximidad no confirma defecto compartido ni
independencia geografica; futuros splits deben purgar recorridos compartidos.
Las 63 referencias exploratorias anteriores mas estas50 dan113 etiquetas:
66 BACHE/12 LOMO/35 CAMINO_MALO; no son113 defectos fisicos confirmados.
Los tramos sin marca no se etiquetan NORMAL. Vehiculos/montajes pendientes
por solicitud del titular. No acredita continuidad bloqueada ni autonomia.

Informe privado HTML interactivo con50 ventanas fisicas, cuatro paneles y
unidades, filtros por captura/clase y aviso de mezcla; sin PDF. Browser Edge
offline: seleccion de50 referencias, ejes -4/+4, filtros/avisos y anchos
360/768/1024/1440 sin overflow global, errores JS ni solicitudes de red.
Recibos, script, CSV y HTML en `.api_local/campaign-20261130`.
No se entrena, exporta ni cambia un modelo, detector, umbral o produccion;
el aporte a entrenamiento es favorable, la mejora predictiva aun no se mide.
Recuento de backlog conserva13/18; no se cierra T-04/T-06 con pantalla encendida.

**EV-48 (30/11):** Pablo autoriza comparar RF con la nueva campana,
revisar cuatro referencias mezcladas y usar tramos de menor vibracion como
normales. Se fija protocolo antes de ajustar: RF200 arboles, min_samples_leaf2,
balanced, semilla42, mismas101 features (57 control/23 morfologia/21 persistencia),
contexto -4/+4 sin desplazar marcas ni asumir retraso fijo. Sin busqueda de
parametros ni seleccion post-hoc de ganador. Se reproducen las101 features
de las63 muestras anteriores y exactamente sus126 predicciones de referencia
(63 por cada evaluacion historica).

Se mantienen113 etiquetas manuales (66 BACHE/12 LOMO/35 CAMINO_MALO).
Se excluyen las cuatro mezcladas de la ampliacion principal:46 nuevas
(25/3/18) y109 manuales totales elegibles. Las50 nuevas se prueban aparte
como sensibilidad. LT-02/B-03 comparten contexto, pero sus nucleos de2 s
estan separados. B-14/CM-03 seleccionan casi la misma senal, de2006,316 a
2008,316 s y de2006,344 a2008,344 s:1,972 s de coincidencia (98,6%). No se
reescriben etiquetas ni se eligen limites manuales para elevar el resultado.

Comparacion principal de3 clases, mismas63 referencias anteriores y folds
de corredor completos: aciertos30/63 ->30/63 (47,6% ambos), F1 macro0,3421
->0,3704; correctos por clase25/0/5 ->23/1/6. Evaluacion secundaria con
episodios que comparten sesiones:44/63 ->40/63 (69,8% ->63,5%), F1 macro0,6545
->0,5917;31/6/7 ->28/7/5. Captura nueva completa fuera, entrenamiento purgado
contra toda su trayectoria y mismas46 pruebas:22/46 ->21/46 (47,8% ->45,7%),
F1 macro0,3348 ->0,3063;13/0/9 ->15/0/6. Incluir las50 marcas nuevas sin
excluir mezcladas da50,8%/F1 0,3624 por corredor, pero63,5%/0,5970 por
episodios; tampoco mejora consistentemente. No se selecciona como ganador.

Prueba separada de4 clases:47 NORMAL_PROVISIONAL,32 de capturas anteriores
y15 nuevas. Criterio autorizado de quietud relativa: candidatos uniformes
de8 s sin solapar, mas de12 s de toda marca, velocidad minima5 km/h y mediana
>=10; ranking por RMS conjunto vertical/lineal/giro, hasta cuarto inferior y
ocho por captura. No se afirma pavimento normal confirmado. Etiquetar por
las mismas senales que recibe RF produce circularidad y sesgo de seleccion;
la puntuacion no acredita reconocimiento fisico de NORMAL ni FP/km.
Mismas95 pruebas antiguas (63 manuales+32 proxies):48/95 ->56/95 (50,5% ->58,9%),
F1 macro0,3808 ->0,4786. Mismas61 nuevas (46+15 proxies):35/61 ->33/61
(57,4% ->54,1%), F1 macro0,4365 ->0,4217. Los15 proxies nuevos se reconocen
en ambos; hay beneficios y perdidas entre las clases manuales.

212 ajustes en memoria segun protocolo, sin pesos exportados. Auditoria
independiente: fuentes/hashes/etiquetas preservados, matrices y metricas
recalculadas, mismos IDs de prueba por comparacion, sin captura retenida en
entrenamiento en protocolos de corredor/captura, huellas GPS de8 s >50 m
(minimo50,943 m); episodios conservan sesiones compartidas y se identifican
como tales. HTML offline con matrices, cuatro mezcladas y47 proxies
inspeccionables; PNGs cientificos, sin PDF. Edge:51 selecciones,10 matrices
cotejadas, ejes/unidades y anchos360/768/1024/1440 sin overflow global, errores
JS ni solicitudes de red. Evidencia privada `.api_local/campaign-augmentation-trial-20261130`;
scripts en `.api_local/campaign-20261130`.
Conclusion: la ampliacion con el esquema congelado no mejora globalmente;
las nuevas campanas sirven como datos y revelan limites de segmentacion,
etiquetas y transferencia. No se afirma causa unica ni validacion final.
API, APK, detector, umbrales y produccion no se modifican en este ensayo.
HU-16/HU-17 siguen parciales; backlog original13/18 sin cierres nuevos.

**EV-49 (30/11):** Pablo identifica la imagen "Marca fuera: Control + patron"
como base para ampliar. Se verifica que era un RF binario BACHE/LOMO de80
features (57 control+23 morfologia), sin las21 de persistencia de EV-48.
Se reproduce exactamente su matriz37/2/3/5,94 predicciones historicas binarias
y126 de su extension antigua de3 clases. Mismos200 arboles/min_leaf2/balanced/
semilla42 y features comprobadas contra el original; protocolo previo a ajuste,
sin busqueda de parametros ni reinterpretacion de etiquetas.

Se separan cambios de datos y clases: binario,3 clases con CAMINO_MALO y4
con los mismos47 proxies tranquilos. Mascaras y pruebas de EV-48 restringidas
a cada tarea:47 referencias binarias antiguas y28 nuevas evaluables. Ampliacion
binaria principal incorpora hasta28 nuevas sin contextos mezclados (25 B/3 L),
y sensibilidad hasta31 (27/4), sin borrar las fuentes.

En "marca fuera", que comparte capturas: original42/47 (89,4%),37/39 B y5/8 L,
F1 macro0,8017; ampliacion principal41/47 (87,2%),36/39 B y5/8 L, F1 0,7740.
Incluyendo todas las nuevas:42/47 (89,4%),36/39 B y6/8 L, F1 0,8205 y recall
medio por clase0,8365 frente a0,7869 del original. Ganancia parcial en lomos
con perdida de un bache; no mejora consistente entre condiciones. Por corredor
completo:19/47 ->24/47 (40,4% ->51,1%;25/47=53,2% con todas), pero0/8 lomos
correctos en las tres versiones. Capturas nuevas completas fuera:20/28 ->18/28
(71,4% ->64,3%),0/3 lomos en ambas. La referencia trivial siempre-BACHE da25/28
(89,3%) en ese conjunto desequilibrado: exactitud sola insuficiente.

Extension3 clases con80 features, misma tarea/pruebas antes-despues:
episodios37/63 ->39/63 (58,7% ->61,9%), F1 macro0,5549 ->0,5538;
corredores27/63 ->25/63 (42,9% ->39,7%), F1 0,3139 ->0,3014;
capturas nuevas23/46 ->22/46 (50,0% ->47,8%), F1 0,3385 ->0,3172.
Sobre las mismas47 referencias binarias antiguas, la version binaria ampliada
acierta41 y la de3 clases34; siete se asignan a CAMINO_MALO. No se compara
directamente89,4% binario con exactitud sobre63 ejemplos de3 clases.
Cuatro clases provisionales: antiguos48/95 ->54/95 (50,5% ->56,8%), nuevos
36/61 ->33/61 (59,0% ->54,1%); conservan las cautelas de circularidad de EV-48.

366 ajustes en memoria,20 resumenes recalculados, mismos IDs de prueba y
mascaras espaciales heredadas exactamente de la auditoria independiente,
huellas >50 m (cota minima50,943 m), captura retenida fuera del entrenamiento
en protocolos por corredor/captura. Fuentes/hashes/etiquetas intactos.
HTML offline con8 matrices verificadas y dos PNG cientificos; anchos
360/768/1024/1440 sin overflow global, errores JS ni solicitudes de red.
Recibos/predicciones en `.api_local/control-pattern-augmentation-20261130`,
scripts en `.api_local/campaign-20261130`. Sin pesos exportados, PDF o cambios
de API/APK/detector/umbrales/produccion; no se publica un RF nuevo.
Conclusion: base binaria de investigacion preservada; generalizacion a
recorridos/capturas distintos no resuelta. Un esquema por etapas se menciona
como hipotesis futura, no se implementa ni se presenta como validado.
Backlog original conserva13/18, sin nuevos cierres ni aceptacion academica.

**EV-50 (30/11):** Pablo aclara que desea un entrenamiento final con todas
las campanas, no seguir mostrando39 baches de la prueba historica. Se
consolidan las seis capturas: tres del25/09 (39 B/1 L/13 CAM), una del26/11
(0/7/3) y dos del30/11 (27/4/19). Principal con113/113 referencias originales:
66 BACHE/12 LOMO/35 CAMINO_MALO. Entran las cuatro mezcladas con bandera,
sin excluirlas ni cambiar etiquetas. Control + patron de80 features,
RF200/min_leaf2/balanced/semilla42; sin ajuste de parametros ni datos sinteticos.

Se entrena un artefacto nuevo usando100% de esas113 filas simultaneamente
y se guardan los pesos localmente por primera vez. Tambien se guardan el
especialista binario con78 (66/12) y el auxiliar de4 clases con160 (113+47
NORMAL_PROVISIONAL). No se presentan los proxies de quietud como pavimento
normal confirmado. Joblib, manifiesto SHA-256, versiones, orden de features,
IDs/clases/capturas de entrenamiento y datos consolidados privados en
`.api_local/full-campaign-training-20261130`. Recarga en otro proceso y union
de muestras bootstrap verifican que cada fila, incluidos los66 baches,
llego al bosque guardado. Fuentes y etiquetas intactas.

El ajuste sobre su propio entrenamiento del principal es110/113 (97,3%),
del binario77/78 (98,7%) y del auxiliar157/160 (98,1%). Se rotulan solamente
como diagnosticos de entrenamiento, nunca como exactitud en datos nuevos.
Los artefactos finales se distinguen de27 modelos temporales de evaluacion:
3 dias completos de campana fuera y6 capturas completas fuera por cada tarea,
huellas de entrenamiento >50 m de toda trayectoria de prueba. Todas las113
marcas reciben exactamente una prediccion fuera de grupo por protocolo,
incluidos los66 baches; auditoria independiente haversine minima53,789 m.

Principal por campana:50/113 (44,2%), F1 macro0,3303,38/66 B/1/12 L/11/35 CAM.
Por captura:52/113 (46,0%), F1 0,3359,40/66 B/1/12 L/11/35 CAM.
Especialista por campana44/78 (56,4%), F1 0,4086; por captura45/78 (57,7%),
F1 0,3922. Auxiliar con quietud provisional:87/160 (54,4%), F1 0,4295 por
campana y91/160 (56,9%), F1 0,4553 por captura; persiste la circularidad de
su clase normal. No faltan clases de entrenamiento en los folds ejecutados.
El entrenamiento con todos los datos esta completado; la transferencia
sigue siendo insuficiente y no se declara validacion cientifica final.

HTML offline muestra las seis fuentes y tres artefactos, distingue ajuste
interno de evaluacion, y matrices con denominadores66/12/35 en lugar de39.
Edge: dos matrices verificadas, enlaces a modelos/manifiesto/datos presentes,
360/768/1024/1440 sin overflow global, errores JS o red; PNG cientifico sin PDF.
Scripts privados en `.api_local/campaign-20261130`: train_all_campaigns.py,
check_full_training.py y report_full_training.py. Se guardan candidatos
locales, sin subir pesos, publicar un RF, alterar API/APK/detector/umbrales,
ni cambiar el recuento original13/18. Datos de vehiculo/montaje siguen
pendientes por solicitud del titular.

**EV-51 (30/11):** ensayo sintetico solicitado por Pablo tras EV-50. Protocolo,
semilla20261130, formulas y transformaciones fijados antes de consultar los
tres RF locales verificados por SHA-256.40 realizaciones por tipo: impacto
breve/oscilacion para bache; cresta-valle-cresta suave para lomo; vibracion
aleatoria sostenida3-6s para camino malo; control tranquilo artificial.
Amplitud, velocidad y RMS giroscopico emparejados entre los tres eventos,
con rangos agrupados de las campanas; no umbrales de velocidad por clase.
160 bases, siete variantes emparejadas=1.120 vectores, no1.120 observaciones
independientes. Aceleracion lineal3D/gravedad/giro/velocidad, sin coordenadas
GPS inventadas. Generadores cinematicos ilustrativos, no simulador fisico
validado ni verdad de pavimento. Mismas80 features y ventanas[-4,+4]s.

Compatibilidad base con el tipo pretendido: principal77/120 (64,2%):40/40
baches,36/40 lomos,1/40 camino malo. Especialista77/80 (96,3%):40/40 B,
37/40 L. Auxiliar106/160 (66,3%); quietud artificial sigue provisional.
El principal clasifica29 caminos malos artificiales como B y10 como L.
Al ampliar la duracion20%, los lomos compatibles bajan36->27/40. Rotacion
coherente de aceleracion/gravedad/giro conserva las features con error
absoluto maximo1,78e-14; no representa el cambio fisico de un soporte.
Mediana6/80 features fuera del rango real entre todas las variantes;
RMS artificial distinto del real. El fallo no permite separar por si solo
insuficiencia del generador y del modelo; no se retocan formulas para acertar.

Ensayo adicional de aumento de entrenamiento:91 padres reales elegibles,
182 hijos (ruido5%; escala0,85-1,15/tiempo0,9-1,1/desfase+/-0,25s/ruido3%).
No se sintetizan hijos de marcas mezcladas, vecinos a<8s o sin margen;
todos los originales permanecen. Tres brazos con RF fijo: base, copias
exactas de los mismos padres y variantes de senal, cantidades emparejadas.
Los hijos solo entran si su padre pertenece al entrenamiento congelado;
examen exclusivamente real con113 marcas.27 ajustes (3 dias+6 capturas,
tres brazos), sin busqueda de hiperparametros ni pesos nuevos persistidos.
Se reproducen exactamente todas las predicciones base de EV-50.

Campana completa fuera: base50/113 (44,2%, F1 macro0,3303); copias49/113
(43,4%,0,3331); aumento46/113 (40,7%,0,3266). Captura completa fuera:
base52/113 (46,0%,0,3359); copias54/113 (47,8%,0,3523); aumento50/113
(44,2%,0,3224). No mejora demostrada con este aumento. Auditoria adicional
del margen de origen+/-8,5s de los padres sinteticos: todos a>50m de las
trayectorias completas de prueba; minimo101,023m, sin exclusiones extra.
Los160 vectores reales se regeneran identicos al cache; identidad remuestreada
a100Hz mantiene90/91 predicciones en padres elegibles. Se declara ese efecto
del remuestreo, los solo12 lomos y que las campanas ya fueron inspeccionadas.

Artefactos privados en `.api_local/synthetic-signal-trial-20261130`: protocolo,
resultados, fuentes/hashes, CSV de predicciones artificiales y reales, auditorias
de padres/folds/distancias e integridad. HTML offline con36 selecciones de
senal de8s, comparacion de distribuciones y matrices. Edge verifica las36,
arrays/unidades/ejes y dos matrices exactos;360/768/1024/1440 sin desbordamiento
global, errores JS ni solicitudes de red. Dos PNG cientificos, sin PDF.
Scripts privados en `.api_local/campaign-20261130`: trial_synthetic_signals.py,
check_synthetic_signals.py, report_synthetic_signals.py y check_synthetic_report.py.
ZIP, etiquetas reales y tres modelos de EV-50 intactos; nada sintetico entra
al dataset real, API, mapa o produccion. Se conserva el candidato actual,
sin reemplazar el detector ni cerrar tareas adicionales del backlog13/18.

**EV-52 (01/12):** atlas geografico privado solicitado para relacionar lugares
recordados, pulsaciones y senales, antes de proponer muestras de entrenamiento.
Seis capturas completas,113 marcas originales (66 B/12 L/35 CAM), sin datos
sinteticos ni quietud provisional. Lectores existentes conservan relojes de
origen, etiquetas y cortes GPS; se comprueba cada marca contra la anotacion
original y el RMS vertical de cada ventana contra las features congeladas.
Ventanas[-4,+4]s sin desplazar el toque, todas las muestras nativas lineales
y de giro, vertical RAW/12Hz/4Hz, magnitud lineal, giro y velocidad GPS.

HTML unico con Leaflet1.9.4 y Plotly existentes embebidos, mapa junto a
graficas en escritorio, filtros por captura/etiqueta/revision, seleccion por
marcador, barra y cursor temporal. Cada tiempo se asocia al GPS realmente
observado mas cercano, con tolerancia1,5s; sin posiciones interpoladas ni
union de huecos>2s. Se muestran diferencia temporal, precision reportada y
velocidad. Las113 pulsaciones tienen GPS asociado, pero sus puntos son
estimaciones del lugar del toque, no posiciones exactas de defectos.

Street View y satelite usan enlaces oficiales externos de Google Maps al
punto elegido o al toque; no se incrustan panoramas ni se afirma cobertura.
KML con seis carpetas, recorridos separados por cortes y113 puntos, anclado
al terreno sin alturas inventadas, para importacion voluntaria en Google
Earth. No hay sincronizacion de la camara3D externa con la senal del HTML.
Fondo OpenStreetMap opcional; se mantiene atribucion y referencia HTTP,
sin precarga/descarga masiva. La prueba directa de una tesela se bloqueo
por restriccion de sockets del entorno (WinError10013), sin guardar imagen.
No se acredita disponibilidad real del fondo ni imagenes de Street View/Earth.

Propuestas de limites relativos, etiqueta propuesta y notas se almacenan
separadas en el navegador, con JSON exportable/importable ligado al SHA-256
del conjunto. Validaciones de rango, identidad de captura y fuentes;
guardar/importar no aplica cambios a RAW, etiquetas o entrenamiento. El JSON
de QA contiene notas de prueba en contexto aislado, no decisiones del titular.

QA Edge: seleccion de113 marcas y arrays exactos,565 consultas GPS, filtros,
estado vacio, clic de mapa y eventos Plotly, persistencia tras recarga,
exportacion/importacion, rechazo de intervalo/archivo ajeno y cortes GPS.
KML XML: seis carpetas y113 coordenadas validas.360/768/1024/1440 sin
desbordamiento global ni errores JS. Pruebas automatizadas sin solicitudes
externas; fallo de tesela simulado. Captura visual confirma mapa y grafico
visibles simultaneamente en escritorio. Fuentes SHA-256 intactas.

Artefactos privados en `.api_local/geographic-review-20261201`: HTML, KML,
datos/protocolo/verificaciones, templates y lanzador Abrir_atlas.cmd.
Servidor estatico solo127.0.0.1:8092 con lista explicita de tres archivos
publicables localmente; peticiones a datos internos, scripts y .env devuelven
404. Scripts de construccion/QA en `.api_local/campaign-20261130`:
build_geographic_review.py, package_geographic_review.py y
check_geographic_review.py. Sin credenciales, entrenamientos, subidas,
despliegues, cambios de API/APK/modelos o cierres adicionales del backlog.

**EV-53 (01/12):** auditoria del archivo de propuestas entregado por Pablo
tras revisar el atlas. SHA-256 de entrada7d853c73344087eeb442e66ca19072dcb690a68142af67740a429fb66afd605f;
copia privada exacta conservada.113 IDs unicos y todas las referencias del
atlas, seis capturas, etiquetas originales, relojes absolutos/relativos y
hashes de fuentes comprobados.112 notas escritas y15 cambios de clase
propuestos:11 B->CAM,2 L->B,1 L->CAM y1 B->L. Recuentos propuestos56 B,
10 L y47 CAM, frente a66/12/35 originales; no se aplican al dataset.

Las113 ventanas estructuradas siguen[-4,+4]s.39 notas contienen dos limites
numericos claros (26 B/7 L/6 CAM); se transcriben como candidatos separados,
sin modificar el JSON de entrada ni declarar confirmada la interpretacion.
53 notas describen mezclas de contexto persistente y eventos puntuales
(18 B/3 L/32 CAM).51 mencionan8s; estas categorias no son disjuntas.
La coexistencia descrita motiva estudiar por separado condicion del tramo
y evento local, sin concluir por ello mejora del RF ni confirmar clase por
altura de pico. Revision retrospectiva del operador sobre senales ya vistas,
no nuevo conjunto de validacion fisica independiente.

R2-CM-01, aclarado expresamente por Pablo en el chat: "Bache puntual dentro
de camino malo". Se registra contexto CAM y evento local B entre-3/-2s
en archivo separado, sin sobrescribir su propuesta original. Son54 filas
con contexto mixto descrito entre53 notas y esta aclaracion adicional.
Pendientes localizados: N009/N010 conservan L con texto generico
de baches/camino malo; R2-B-14 no tiene nota y comparte contexto con otra
marca; Monte_Oscuro_A032 solo explicita fin-1,5s desde un pico sin inicio
numerico. Se conservan las propuestas, sin inferir un cambio automatico.

HTML local con113 notas completas, filtros de15 cambios/39 rangos/53
mezclas de notas/4 casos pendientes tras la aclaracion; CSV de rangos candidatos y auditoria JSON en
`.api_local/manual-review-audit-20261201`. Script privado
`.api_local/campaign-20261130/audit_manual_proposals.py`. QA Edge reproduce
los cinco recuentos, notas textuales y360/768/1024/1440 sin overflow,
errores JS o red. Fuentes y atlas SHA-256 intactos. No se ejecutan
instrucciones de las notas: son anotaciones. Sin reentrenar, aplicar
etiquetas, modificar originales, publicar cambios o cerrar mas backlog.

Actualizacion posterior de EV-53 (01/12): segunda version del JSON recibida,
SHA-256 2c275dea3e7d298dd9f94335c2db45394ca8c19a805653c2e6b08815a526e49e,
completa la nota de R2-B-14;113 notas, mismas etiquetas y ventanas de contexto.
Pablo aclara en el chat que N009/N010 son lomos de toro sobre camino malo,
y Monte_Oscuro_A032 corresponde a-2,5/-1,5s. Las preguntas concretas quedan
resueltas;40 intervalos numericos disponibles (39 notas+1 chat), no113 limites
fisicos precisos. N009/N010 conservan contexto8s sin inventar limites locales.
Revision consolidada y aclaraciones separadas en
`.api_local/manual-review-audit-20261201/revision-consolidada`;55 filas con
contexto mixto descrito entre notas y chat. Script privado
`consolidate_manual_clarifications.py` valida113 identidades/relojes/hashes y
el intervalo nuevo contra muestras reales. Fuentes y propuestas originales
intactas; sin aplicar etiquetas, reentrenar o publicar.

**EV-54 (01/12):** Pablo solicita reentrenar con la revision consolidada.
Protocolo, tres brazos y artefactos fijados antes de ajustar, mismos RF200,
min_leaf2/balanced/semilla42, sin busqueda, sinteticos ni normales provisionales.
Se conservan113 referencias y sus propuestas originales56 B/10 L/47 CAM.
La aclaracion explicita R2-CM-01 permite usar B como evento local sobre
contexto CAM: objetivo principal57 B/10 L/46 CAM, con columnas separadas
para etiqueta original, propuesta de archivo, evento local y contexto.
N009/N010 siguen L sobre CAM sin inventar limites; A032 usa-2,5/-1,5s.

40 intervalos numericos usados;73 conservan contexto[-4,+4]s. Se regeneran
las80 features congeladas de contexto, identicas al cache. Candidato con
120 agrega36 formas nativas de vertical/lineal/giro, tres fracciones de
energia y reparto frecuencial vertical sobre el intervalo. Sin rellenar,
reescalar el tiempo o remuestrear ventanas cortas. Texto, clases, contexto,
procedencia, coordenadas y duracion manual explicita excluidos de predictores.
La eleccion humana de ventanas puede reflejarse implicitamente en features;
se declara evaluacion asistida, no detector continuo ni seleccion automatica.

Comparacion con las mismas113 etiquetas revisadas, mismos IDs de nueve
folds historicos y purga espacial de50m: base entrenada con etiquetas
antiguas, control80 con etiquetas revisadas, candidato120 con intervalos.
Se reproducen exactamente las predicciones base previas; al puntuarlas con
la verdad revisada dan51/113=45,1% por campana,55/113=48,7% por captura.
No se compara directamente contra44,2% sobre las etiquetas antiguas.

Por campana: control64/113=56,6%, F1 macro0,4649; candidato66/113=58,4%,
F1 0,5171; base F1 0,3620. Por captura: control58/113=51,3%,0,4199;
candidato70/113=61,9%,0,5447; base0,3892. Compromiso explicito por campana:
base35/57 B,2/10 L,14/46 CAM; control35/57,2/10,27/46;
candidato20/57,4/10,42/46. La ganancia global del candidato pierde baches;
no se interpreta como mejora de todas las clases ni adopcion definitiva.

Tres nuevos pesos locales, recargados y cobertura bootstrap de cada fila
comprobada: principal120 con113 (ajuste interno109/113=96,5%); control80
con113 (112/113=99,1%); especialista120 con67 B/L (66/67=98,5%). Son ajustes
de entrenamiento, no exactitud independiente. No se evalua por separado
la transferencia binaria del especialista.27 ajustes temporales de evaluacion,
sin clases de entrenamiento ausentes. Verificacion independiente haversine
de todas las huellas8s: minimo115,445m; focos contenidos en esas huellas.
Solo10 lomos y tres dias, previamente inspeccionados, con ventanas de prueba
elegidas por el operador. No hay nueva validacion independiente.

Artefactos en `.api_local/reviewed-rf-training-20261201`: tres joblib,
manifiesto/hashes, metadatos, features, cobertura de intervalos, folds y
predicciones; HTML/PNG con seis matrices y compromiso por clase destacado.
QA Edge: matrices exactas, enlaces y360/768/1024/1440 sin overflow global,
errores JS o red. Scripts privados en `.api_local/campaign-20261130`:
train_reviewed_references.py, check_reviewed_training.py y
report_reviewed_training.py. Fuentes, archivos del titular y modelos EV-50
mantienen SHA-256. No se sustituye el detector, API, APK, umbrales o produccion;
no cambia el recuento del backlog ni se presenta aceptacion cientifica final.

**EV-55 (01/12):** a solicitud de Pablo, combinacion de los candidatos
revisados80/120 de EV-54. Dos reglas fijadas antes de calcular sus salidas:
promedio de votos50/50; y proteger BACHE si lo predice el RF80, usando
RF120 en los demas casos. Ninguna regla consulta la clase verdadera;
no se buscan pesos/umbrales ni se elige el acierto retrospectivo de cada RF.
18 ajustes temporales en los mismos9 folds,113 referencias por regla y
protocolo, etiquetas57 B/10 L/46 CAM y purga espacial previa. Predicciones
de ambos modelos individuales reproducidas exactamente.

Promedio:64/113=56,6% en ambos protocolos; F1 macro0,4629 por campana,
0,4675 por captura. Proteccion B: por campana68/113=60,2%, F1 0,4963,
36/57 B/2/10 L/30/46 CAM. Control80:64/113,35/2/27; RF120:66/113,
20/4/42. Por captura, proteccion64/113=56,6%, F1 0,4635,39/2/23;
control58/113,36/2/20; RF12070/113,30/4/36. La proteccion mejora B/CAM
respecto al control, pero pierde lomos/CAM respecto a RF120 y no supera
todos sus criterios. Precision B por campana62,1% frente61,4%/74,1%.

Dos paquetes locales guardados con ambos RF completos ya entrenados,
no un nuevo ajuste final; recarga y113 filas en cada bosque comprobadas.
452 predicciones combinadas recalculadas independientemente desde226
pares de votos, ocho resumenes y seis matrices verificados. HTML/PNG
en `.api_local/reviewed-ensemble-20261201`; Edge360/768/1024/1440 sin
overflow global, errores JS o red. Scripts privados trial_reviewed_ensemble.py
y report_check_reviewed_ensemble.py. Fuentes/modelos anteriores intactos.
Las reglas se idean tras observar EV-54, aunque se congelan antes del ensayo:
exploracion sobre datos ya vistos y ventanas humanas, no validacion nueva.
Se conserva como candidato de equilibrio para baches, sin seleccionar una
regla definitiva, modificar produccion o cerrar mas tareas del backlog.

**EV-56 (01/12):** Pablo autoriza separar evento/contexto y localizar
intervalos automaticamente, con los datos existentes; informa que no puede
hacer mas campanas y entrega el viernes. No se condiciona este incremento
a nuevos datos. Se congelan localizador, pesos y tareas antes de entrenar.
Salida local B/L usa67 referencias (57/10);46 marcas no se inventan como
SIN_EVENTO. Contexto usa69 positivos de camino malo por etiqueta/mezcla y
47 controles tranquilos provisionales ya autorizados;44 contextos manuales
desconocidos se excluyen. El control tranquilo es debil y circular porque
se selecciono por senal, no pavimento bueno confirmado.

Localizador offline dentro de[-4,+4]s: RMS0,2s de vertical12Hz/4Hz/giro,
pesos fijos0,60/0,25/0,15, relativo al fondo mediano. Variantes energia y
energia con posicion temporal aprendida solamente de intervalos locales
explicitos del entrenamiento (mediana e IQR, sigma minimo0,75s). Expande
limites por envolvente,0,4-2,5s; no recibe clase ni limites humanos de prueba.
Features nativas, sin rellenar las ventanas cortas.35 referencias locales
con limites (28 B/7 L) puntuan localizacion; cinco intervalos CAM largos
se distinguen del impulso local. Por campana: energia pico27/35, IoU>=0,5
11/35, error mediano centro0,39s; con posicion aprendida pico30/35=85,7%,
IoU>=0,5 13/35, error0,31s. Por captura, posicion aprendida pico28/35,
IoU>=0,5 14/35. El85,7% no es acierto de limites completos ni clasificacion.

RF de tarea binaria local con foco automatico:40/67=59,7% por campana
(38 B/2 L) y43/67=64,2% por captura (40/3); control80=44/67 y45/67.
Comparador historico3 clases: foco automatico aprendido64/113=56,6% por
campana y56/113=49,6% por captura, sin mejora consistente del control.
Contexto frente a proxy tranquilo:101/116=87,1% por campana (58/69 CAM,
43/47 tranquilos),106/116=91,4% por captura. No son precision fisica de
carretera, metricas de las tres clases ni confirmacion de80% del producto.

Segundo protocolo previo compara RF, ExtraTrees, SVM RBF C1/gamma scale
y Gradient Boosting100/lr0,05/profundidad2, configuraciones fijas y balance
solo con entrenamiento. SVM fue candidato declarado antes de puntuar;
StandardScaler se ajusta dentro de cada entrenamiento. Por campana:
RF40/67, ExtraTrees42/67, GB33/67, SVM50/67=74,6%, F1 macro0,6259,
44/57 B y6/10 L. Precision B91,7%, recall77,2%; precision L31,6%, recall60%.
Por captura: RF43/67, ExtraTrees46/67, GB42/67, SVM49/67=73,1%,45/57 B,
4/10 L. No se afirma80% por clase. La mayoria trivial siempreB da85,1%
global pero0% de lomos; se declara para evitar interpretaciones enganosas.

63 ajustes de separacion/localizacion y36 de algoritmos; nueve folds
historicos en cada tarea, sin busqueda de pesos/umbrales. Paquetes RF y
SVM-evento/RF-contexto guardados; tres RF finales (67/116/113) y SVM67,
modelos previos intactos. Inferencia de ventana candidata implementada,
con tipo local condicional y contexto provisional; no detector de presencia
general ni deteccion continua. Aviso SVC probability deprecado en sklearn1.9.1,
sin fallo numerico. Evaluacion repetida en datos ya inspeccionados, sin
nueva campana independiente; se documenta el limite en lugar de inventarla.

Verificacion independiente:63 mascaras de grupo/prior,140 localizaciones
recalculadas,40 vectores manuales reproducidos, distractores de clase/limites
no alteran localizador, scaler SVM y recarga comprobados. Haversine de
huellas8s, minimo53,789m. HTML offline en
`.api_local/automatic-event-context-20261201/Evento_contexto_intervalos_automaticos.html`:
35 senales con franjas manual/automatica y prediccion fuera de campana,
tablas completas y tres matrices. Edge verifica35 selecciones,28/7 filtros,
arrays/franjas/ejes y matrices exactos,360/768/1024/1440 sin overflow,
errores JS ni red. Prueba de inferencia local aprobada; datos y modelos
anteriores conservan hashes. Scripts privados automatic_event_context.py,
train_automatic_event_context.py, compare_automatic_event_algorithms.py,
check_automatic_event_context.py, predict_separated_window.py,
report_automatic_event_context.py y check_automatic_report.py.
Sin despliegue, cambios de API/APK/umbrales, nuevas campanas o cierre de
tareas por un80% no alcanzado. Se conserva evidencia util para la entrega.

**EV-57 (01/12):** Pablo solicita entrenar mas metodos con las mismas campanas
para acercarse a80%. Se congela busqueda de33 configuraciones: tres
representaciones (120 adaptativa,120 con2,5s alrededor de pico automatico,
59 de forma relativa), SVM C0,1/1/10 y gamma scale/0,01, regresion logistica
C0,1/1/10, LDA regularizada y SVM con pesos por clase/captura. Escalado,
prior temporal y seleccion ajustados dentro de cada entrenamiento.

Seleccion anidada: nueve particiones externas congeladas; dentro, captura
completa fuera y huella8s de entrenamiento>50m de su trayectoria completa.
Minimo dos ejemplos por clase en entrenamiento interno; dos folds internos
y ambas clases en validacion agrupada, o respaldo SVM fijo. Un fold externo
del30/11 no permite seleccion y conserva respaldo. Regla: maximo F1 macro
interno, despues balanced_accuracy y orden fijo.1.224 ajustes incluyendo
eleccion final sobre67 filas; config final59/logistica C0,1. No se seleccionan
parametros por el resultado externo. El procedimiento da50/67=74,6%,46 B/4 L
por campana y41/67=61,2%,38/3 por captura: no supera consistentemente al
SVM anterior50/67,44/6 y49/67,45/4. Ampliar ventana da44/67 y47/67;
forma relativa41/67 y39/67. La recuperacion B80,7% con precision88,5% por
campana en seleccion anidada no demuestra80% para L ni otros protocolos.

Se prueban tambien plantillas normalizadas de forma, tolerancia temporal
y de duracion fija, hasta tres vecinos de entrenamiento por clase. Version
de soporte medido corrige un borde de interpolacion preliminar, sin borrar
la ejecucion anterior. Tres canales45/67=67,2% por campana,46/67=68,7%
por captura; vertical42/67 y45/67. No supera al SVM. Ninguna referencia
de prueba aparece entre los vecinos del entrenamiento.

Pablo autoriza usar la misma referencia temporal para N008/N009/N010 con
respuesta incierta: "creo que toma lo mismo iempo de referncia al final son
lo mismo". Se comunica interpretacion-2/-0,5s del ejemplo como aproximacion
comun, no tres limites fisicos confirmados. Ensayo separado SVM C1/scale:
solo influye en el prior si esas referencias pertenecen al entrenamiento.
No se amplian las35 referencias temporales numericas para puntuar prueba.
Por campana52/67=77,6%,47/57 B y5/10 L, F1 macro0,6312; precision B90,4%,
recall82,5%; precision L33,3%, recall50%. Frente al SVM anterior gana tres
B y pierde un L. Por captura49/67=73,1%,45 B/4 L, sin cambio. La meta80%
por clase sigue no alcanzada; los67 casos son tarea binaria, no el producto
de tres clases ni deteccion continua. No se ajustan umbrales al examen.

Artefactos privados en `.api_local/nested-pattern-search-20261201`:
protocolos, tablas completas, ranking interno, mascaras/vecinos, pesos
finales67 y candidato con referencia comun, JSON de procedencia y HTML
`Mas_metodos_y_referencia_comun.html`. Se preservan ambos SVM por el
compromiso bache/lomo, sin sustitucion automatica. Verificacion independiente
reproduce nueve modelos seleccionados, rankings,33 candidatos y67 IDs;
distancia interna minima115,445m.268 comprobaciones de vecinos y18 de
prior con referencias aproximadas, recarga/escalado verificados. HTML:
14 resultados, enlaces y360/768/1024/1440 sin overflow, errores JS o red.
Fuentes, JSON originales y modelos previos mantienen hashes. Sin nuevas
campanas, despliegue, cambios de API/APK/umbrales o cierres del backlog.
Las campanas ya se inspeccionaron repetidamente: anidar la seleccion no
las convierte en validacion independiente nueva. Scripts privados
nested_pattern_methods.py, train_nested_pattern_search.py,
trial_shape_templates_supported.py, trial_shared_lomo_reference.py,
check_nested_pattern_search.py, check_shared_reference_trial.py,
predict_nested_pattern_window.py y report_nested_pattern_search.py.

## EV-58. SVM y datos sinteticos: probes y aumento del entrenamiento (02/12/2026)

Solicitud de Pablo: explorar como responde el nuevo SVM a senales sinteticas
y si ayudan a mejorar. Se congela protocolo antes del ensayo, semilla20261202,
SVM C1/gamma scale/class_weight balanced y mismo foco automatico120 de EV-57.
Las67 referencias binarias mantienen57 BACHE/10 LOMO; el camino malo es
contexto separado, no se inventa clase local ni negativos de presencia.

Probes: generador anterior sin retocar,40 formas por clase binaria, nueve
variaciones emparejadas de ruido, intensidad, duracion, rotacion coherente,
desplazamiento y vibracion de fondo. Se agregan40 controles CAMINO_MALO y40
tranquilos provisionales:800 vectores de160 bases con parametros de molestia
emparejados entre clases, no800 observaciones independientes. SVM congelado
reconoce40/40 impactos y0/40 lomos en base; con vibracion fondo1/40 lomos.
Controles CAM fuerzan34 B/6 L; tranquilos40 B. No se puntuan como errores
binarios ni se afirma que fueran baches: el modelo no tiene salida sin evento.
Rotacion conjunta conserva caracteristicas, error maximo2,84e-14. Diagnostico
corregido contra120 caracteristicas automaticas reales: mediana13 fuera de
rango; similitud RBF proxima mediana0,117 de las80 formas base binarias.
Es pista de desajuste del generador, no prueba formal de fuera de distribucion.
Se conserva contador preliminar del resultado crudo contra cache manual;
diagnostics_corrected.private.json sustituye solo su interpretacion, sin
afectar predicciones, entrenamiento o metricas. No se retocan formulas para
lograr un porcentaje deseado.

Aumento: conservar frecuencia y rejillas nativas; dos descendientes por padre
elegible, ruido3% RMS o duracion0,9-1,1 con offset+-0,1s y mismo ruido. Se
hereda clase como hipotesis de invariancia. Margen de fuente+-8,5s medido,
sin otra anotacion no fronteriza dentro; todo el margen GPS>50m de trayectorias
de prueba. Velocidad del padre interpolada en tiempo, no posiciones ficticias.
Escalador y prior se aprenden solo de reales de entrenamiento. Las tres
referencias temporales comunes aproximadas siguen limitadas a ese prior,
no se agregan a los35 limites numericos locales confirmados. Los mismos
67 examenes reales una vez por brazo/protocolo, sin hijos de prueba.

Cinco brazos fijados: solo reales, duplicar padres, perturbar padres, duplicar
por cantidades/clases de formulas y agregar formulas. Hijos reales peso0,5;
formulas20/fold peso0,25, parametros amplitud/velocidad/giro calibrados solo
en entrenamiento. Controles igualan cantidades, clases y pesos.45 ajustes
en las nueve particiones ya congeladas de EV-57, sin buscar hiperparametros.

| Entrenamiento | Campana fuera | Captura fuera |
|---|---|---|
| Solo reales, SVM actual | 52/67=77,6% | 49/67=73,1% |
| Repetir padres reales | 53/67=79,1% | 52/67=77,6% |
| Variaciones suaves de padres | 54/67=80,6% | 53/67=79,1% |
| Repetir cantidades/clases de formulas | 51/67=76,1% | 49/67=73,1% |
| Agregar formulas | 42/67=62,7% | 45/67=67,2% |

Variaciones suaves por campana:48/57 B,6/10 L, F1 macro0,6804 frente0,6312;
precision B92,3%,L40%, recall B84,2%,L60%. Por captura47 B/6 L, F1 macro0,6660
frente0,5705; precision L37,5%. Solo un acierto adicional frente a repeticion
por protocolo.80,6% global no cumple80% por clase: decir siempre B daria85,1%
global y cero L. Formulas elevan recall L9/10 por campana a costa de24 B
confundidos con L y precision L27,3%; no se adoptan. Capturas ya inspeccionadas
repetidamente, diez lomos y fuentes artificiales dependientes: resultado
exploratorio, sin afirmacion de significacion, generalizacion independiente,
precision de camino malo o FP/km del detector completo.

Artefactos privados en `.api_local/svm-synthetic-20261202`: protocolo,
predicciones, fuentes/descendientes por fold, purga extendida, resultados,
verificacion y candidatos. SVM aumentado final67 reales+100 descendientes
de50 padres, no167 observaciones reales independientes; escalador solo67.
Se conserva tambien candidato de formulas desfavorable, sin reemplazar
modelos previos. Paquete local combina SVM aumentado y contexto previo sin
reentrenar este ultimo ni anadir detector de presencia. Verificacion separada
reproduce45 modelos y800 probes, controles, recarga y hashes de fuentes.
HTML `Ensayo_SVM_sinteticos.html` con36 ondas+-4s, seis matrices y tablas
completas; dos figuras PNG, sin PDF. QA offline360/768/1024/1440 sin overflow,
errores JS o red; arrays/unidades y enlaces locales comprobados. Scripts:
trial_svm_synthetic_20261202.py, check_svm_synthetic_20261202.py,
report_svm_synthetic_20261202.py y check_svm_synthetic_report_20261202.py.
No se cambia API, APK, umbrales, produccion, originales o backlog. Se conserva
candidato local; no se confunde una mejora pequena con cumplimiento del80%.

## EV-59. Cierre de ronda local, umbral y candidato portable (02/12/2026)

Pablo solicita terminar la investigacion para preparar informes e integracion
posterior en API/APK, sin nuevas campanas. Se ejecuta un ensayo finito con
protocolo previo: dos representaciones, seis umbrales0/0,15/0,3/0,5/0,75/1,
SVM C1 gamma scale balanced y el mismo aumento leve de EV-58. No se ajusta
una cifra usando el examen. Primary nested_selected, controles baseline,
solo umbral interno y multifoco fijo; mismas67 referencias y nueve folds.

Multifocus160:80 contexto y media/desviacion de40 descriptores en tres
intervalos de1,6s, centros segun RMS/prior aprendido en entrenamiento,
separacion>=0,6s, foco principal incluido. Sin centros de verdad humana del
examen. Alternativa adaptive120 conserva EV-58. En cada entrenamiento,
validacion por captura completa fuera, purga50m y minimo2 referencias de
cada clase para ajustar. Minimo2 capturas internas y3 lomos para elegir.
Escalador/prior solo de reales internos; descendientes del entrenamiento
con fuente+-8,5s>50m de trayectorias tanto internas como externas.
Se rehacen los100 descendientes desde RAW y se reproduce su vector previo.

Regla de seleccion interna: priorizar precision L>=60%, recuperacion>=40%,
exactitud>=75% y>=3 predicciones L; ordenar por recuperacion L, F1 macro,
precision y desempate fijo. Si no hay punto factible: F0,5 L con recuperacion
minima40%, exactitud70% y soporte3, o respaldo adaptive120/umbral0. Una
particion no tiene folds internos validos y usa respaldo, sin relajar purga.

Se reproducen92 ajustes y diez decisiones incluyendo seleccion final67.
Las nueve decisiones externas conservan adaptive120/umbral0. Por campana,
baseline, umbral interno y seleccion54/67=80,6%; por captura53/67=79,1%.
Multifoco fijo45/67=67,2% y46/67=68,7%, respectivamente. Candidato conservado:
48/57 B y6/10 L por campana;47 B/6 L por captura. Precision L40%/37,5%,
recuperacion60%. Gate experimental previo exige en ambos protocolos
exactitud>=78%, precision L>=60%, recuperacion>=50% y F1 sin caida>0,02
contra baseline: no pasa. No se declara precision60%,80% por clase ni80%
del detector completo; mayoritario siempre B85,1% global y cero L.

Diagnostico posterior de errores, sin elegir umbral con ellos: siete de
nueve falsos L en primera campana, tres de cuatro L perdidos N008/N009/N010
mixtos. Existen falsos L con score alto (Mariposas A002,+0,835) y L reales
con score negativo (N009,-0,579); aumentar exigencia no resuelve separacion.
Todos los67 examenes se mantienen, sin abstencion ni cambio de etiquetas.
Solo diez lomos y capturas repetidamente inspeccionadas: evidencia exploratoria.

Se congela candidato mv-event-context-20261202-r1: SVM aumentado y RF de
contexto previo, sin reentrenar este ultimo. Paquete privado portable con
inference.py autocontenido, model.joblib, requisitos exactos, MODEL_CARD,
LEEME, procedencia de funciones y manifiesto SHA; sin RAW o credenciales.
Extraccion AST copia solo funciones puras, sin ejecutar scripts historicos
de entrenamiento ni depender de .api_local en runtime. Versiones verificadas
antes de deserializar pesos propios; SHA de manifiesto no autentica origen.

Paridad portable de120 caracteristicas/scores67 referencias y preprocesado
de seis RAW originales: error contexto max7,11e-15,67 ventanas aceptadas.
19 controles de rechazo: calidad no aprobada, aceleracion cruda con gravedad,
GPS ausente y modelo alterado. Esta paridad prueba software, no otra
validacion fisica. Verificacion independiente92 modelos,1.052 chequeos de
fuente/heldouts, margen permitido minimo101,023m, metricas y selecciones;
originales/modelos previos conservan hashes.

Inspeccion de integracion: src/analyzer.py y src/shared_detection.py usan V0;
src/shared_map.py publica POSSIBLE_POTHOLE, sin estos pesos. Servidor no
declara aun scikit-learn/joblib; APK consume mapa y tampoco ejecuta SVM.
Contrato portable es ventana postcaptura8s alrededor de referencia con
relojes normalizados, aceleracion LINEAR_ACCELERATION m/s2 proyectada sobre
gravedad medida, giro rad/s, GPS/velocidad km/h medidos y frecuencia nativa.
Requiere calidad aprobada y rechaza huecos. Score SVM no es probabilidad ni
gravedad. Contexto quieto sigue proxy debil; no confirma pavimento bueno.

El centro de pulsacion aprendido y el pico automatico V0 son relojes de
referencia distintos. Falta evaluar ese puente de candidatos antes de
conectar el clasificador a todo el mapa y atribuirle los porcentajes. No hay
detector general de presencia, negativos reales completos o FP/km. Ruta
propuesta: adaptador Python en API tras calidad, candidato experimental y
campos versionados; APK consume resultado. Sin inferencia nativa Android o
promesa tiempo real: la ventana incluye4s futuros. Integracion requiere
pruebas de contrato/extremo a extremo y autorizacion de despliegue concreta.

Artefactos privados `.api_local/final-prediction-20261202`: modelos, paquete
Monitoreo_Vial_Modelo_Experimental_20261202.zip, protocolo/auditorias,
predicciones, ficha y HTML Cierre_entrenamiento_y_modelo.html con19 senales
reales de lomos/falsos L, cuatro matrices y texto utilizable en informe.
QA offline360/768/1024/1440, arrays nativos, ocho resultados y nueve descargas
comprobadas, sin overflow global/errores JS/red; dos PNG y sin PDF. Scripts
final_prediction_methods_20261202.py, train_final_prediction_20261202.py,
check_final_prediction_20261202.py, package_final_prediction_20261202.py,
check_final_prediction_package_20261202.py, report_final_prediction_20261202.py
y check_final_prediction_report_20261202.py.

Se cierra esta ronda de entrenamiento con candidato experimental congelado,
sin afirmar resuelta la meta no lograda. No se publica, cambia API/APK,
RLS, contratos, V0/umbral3,5, originales o backlog/HU-17. Integracion y
objetivos no alcanzados quedan separados del cierre experimental.

## EV-60. Integracion predictiva por defecto en API/web/APK (02/12/2026)

Pablo solicita avanzar la integracion y corrige expresamente la propuesta de
dejarla opcional/apagada: el mejor modelo debe quedar integrado por defecto.
Se aplica en el candidato local: cargas y actualizacion de candidatos ejecutan
SVM de tipo local y RF de contexto sin requerir variables de activacion.
La unica desactivacion explicita es un corte operativo de emergencia.
Durante esa fase se mantiene publicacion pendiente; la autorizacion y
publicacion efectiva posterior se registran al cierre de esta evidencia.

Se exportan los pesos a src/model_artifacts/event_context_20261202.json,
formato numerico versionado con SHA-256 fijo; sin pickle ejecutable, RAW,
cuentas o secretos. src/classifier_features.py conserva funciones puras del
candidato portable y src/experimental_classifier.py aplica SVM RBF y RF con
la misma conversion float32 del arbol original. Equivalencia:867 vectores
SVM, error max2,56e-15;960 RF, mismas probabilidades/clases;67 ventanas de
referencia con caracteristicas identicas. Servidor no necesita sklearn/joblib.

La API preserva V0/umbral3,5, gravedad de senal y posicion original, y clasifica
candidatos localizados hasta el limite5000 ya existente. Traduce reloj pico
V0 a referencia con centro=pico-mu_entrenamiento, mu final-2s. Ventana de8s
equivale a pico-2..pico+6; postcaptura, no inferencia nativa en tiempo real.
Exige perfil capture-preview-2, aceleracion lineal, gravedad y giro medidos,
velocidad/GPS y cobertura; preprocesa bloques continuos, no cruza huecos.
Si falta cobertura/sensor/modelo mantiene candidato sin tipo, sin inventar
etiqueta ni descartar inspeccion. No usa las etiquetas manuales al predecir.

Nuevo GET /v1/jobs/{id}/predictions con visibilidad de propietario/analista;
otro normal404 y sin sesion401. Reutiliza resultados, no recalcula al leer.
Refresco por POST shared-detections sigue exclusivo de analista. Inspeccion
original y descargas conservan contrato. /health verifica pesos y publica
solo enabled/version del modelo, sin features. Proyeccion publica agrega
classification con enums y version, sin senales/scores/identidad. Mantiene
event_type POSSIBLE_POTHOLE para compatibilidad con clientes anteriores.
Web y WebView APK comparten popup/leyenda rojo posible B, violeta posible L,
gris anomalia sin tipo; manual sigue manual. Intensidad V0 separada de tipo.
Panel APK consulta endpoint/modelo y muestra resultados de candidatos.

Estudio de puente previo y congelado en .api_local/candidate-alignment-20261202:
V0 fijo genera candidatos antes de asociar referencias. Se usan nueve SVM
fuera del grupo anterior, sin nuevo ajuste ni elegir umbral con el examen.
Matching uno a uno, intervalo explicito+-0,5s o pulsacion+-4s si no hay
limites, sin escoger por clase/salida. Solo16/67 referencias asociadas,
ninguna L. Traduccion de reloj13/16 por campana y15/16 por captura frente
12/16 y13/16 directos.51 sin candidato se conservan: no se presenta el
subconjunto como80% de recorrido. Solo2/37 referencias de perfil nativo
asociadas; es cobertura de esta asociacion temporal, no FP/km ni verdad de
todos los candidatos no anotados. Traduccion no resuelve omisiones de V0.
Se preserva snapshot de fuente inicial del estudio, posterior correccion de
activacion explicita y AST identico de funciones numericas/de ventanas.

Verificacion operacional con tres ZIP nativos reales en paquete aislado:
26/11 cero candidatos, R1 diez clasificados (9 B/1 L), R2 uno B. Son salidas
del modelo, no confirmaciones ni validacion adicional de sus clases. Los
originales permanecen intactos. No se fabrica camino normal ni se afirma
80% del detector automatico completo por el80,6% de ventanas de EV-59.

Validacion local: suite actual222 aprobadas/8 omitidas antes del incremento
health,19 casos especificos de modelo/despliegue tras el incremento; suite
del paquete aislado final163 aprobadas/8 omitidas (servicios externos no
disponibles). Web lint/build y19 tests; mapas compartidos con tres fixtures
solo de prueba360/768/1024/1440 sin overflow/JS/red no prevista. Se corrige
autopan para que el control de capas no tape el cierre de popups. Gradle
testDebugUnitTest41 aprobadas, assembleDebug y lintDebug BUILD SUCCESSFUL;
APK lista en .api_local/model-integration-20261202. No instalada/probada en
telefono fisico durante este incremento. Docker Linux no construido localmente.

Para no publicar cambios pendientes de cola/migracion0003, se prepara fuente
aislada sobre ZIP publicado25/11, verificado por sus hashes. Conserva byte
a byte database.py, api.py, native_loader.py, auth.py, config.py, analyzer.py,
processing_policy.py, run_server.py y requisitos. Solo parches de lectura
predictions/health en central_api sobre esa base.151 archivos seleccionados,
18 nuevos/modificados, sin migracion0003 ni cambio DB/RLS/secretos, escaneo
sin hallazgos. Paquete y revision exacta en model-integration-20261202/deployment.
Scripts privados check_candidate_alignment_20261202.py,
check_integrated_model_20261202.py, check_model_map_ui_20261202.py y
prepare_model_only_release_20261202.py. Guia deploy/INTEGRACION_MODELO.md.

Tras revisar paquete exacto, Pablo autoriza "Si, publicar el modelo activo".
Se verifica servicio productivo en version25/11, sin staged changes y misma
config; se suben solo151 archivos aprobados por CLI instalada (el conector
no admite fuente local). Despliegue1ae5f99d-1224-4e62-a6c0-cbb4ec217410
SUCCESS y /health200 con modelo enabled=true/mv-event-context-20261202-r1.
Pagina y ocho assets200; bundle del mapa igual al build revisado. Rutas
privadas/predictions401 sin sesion y token invalido rechazado; .env, fuente,
pesos y volumen no servidos.14 variables, volumen5GB y limites1CPU/1GB
sin cambios; version68830780 anterior conserva rollback. ZIP fuente SHA
a18e91627d9d702a72407e6823fa571949dfd2f9fbc72ae50b37082dd4ecae9e.
No migracion, modificacion RLS/base, push o carga/reprocesamiento real de
originales. Lectura publica solo, sin nuevo ensayo interactivo de Google.

Integracion publicada y modelo activo por defecto en API/web/mapa APK.
APK nueva compilada pero no instalada: ADB no detecta dispositivos. Las
cargas nuevas clasifican; las antiguas se actualizan con la accion existente
de candidatos, sin recalculo masivo no solicitado. Recibos de estado y
verificacion bajo model-integration-20261202. No recuento nuevo de backlog,
precision60%/80% por clase declarada cumplida ni validacion de presencia.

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
- Railway tiene API/web HTTPS operativas desde el 25/11 (EV-28), con Google y
  mapa web confirmados por el titular; prueba APK sin USB pendiente.
  Git al corte: cuatro commits locales por
  delante del upstream y cambios adicionales sin commit; el despliegue se hizo
  por CLI con fuente seleccionada. No se hizo push durante la activacion.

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


## EV-61. Respaldo actualizado y cola preparada (02/12/2026)

Ocho trabajos y originales respaldados, cifrados y descargados de Drive privado; restauracion real de aplicacion en PostgreSQL descartable aprobada. Duplicados historicos conservados en la migracion preparada0003, sin aplicarla ni publicar.228 pruebas Python/8 omitidas;19 web, lint/build y reinicio real loopback aprobados. Ver [alcance y artefactos](CIERRE_SIN_TELEFONO_2026_12_02.md). Auth completo/PostGIS no ensayados en esta restauracion; permisos equivalentes de columnas comprobados.

## EV-62. Rendimiento y cobertura del flujo (02/12/2026)

Seis cargas y reenvios locales reales, mediana4,48s y pico servidor397,8MiB; no son mediciones cloud. Health Railway y rutas protegidas verificados solo por GET. Configuracion14/11 congelada aumenta asociaciones16->26/67, pero propuestas64->136; sin holdout nuevo ni falsos positivos conocidos. Se conserva V0 publicado y modelo activo, sin cambios productivos. [Detalle y limites](CIERRE_SIN_TELEFONO_2026_12_02.md).


## EV-63. Aceptacion remota de cola, APK y GPS real (02/12/2026)

Autorizacion del titular, respaldo nuevo tras rotacion de passwords de prueba,
migracion0003 con filas/politicas conservadas y publicacionaf952505... aprobada.
Dos ZIP reales202, replay200 APK/4G sin duplicar,10 trabajos conservados tras
reinicio controlado (sin pendientes), hashes y permisos reales comprobados.
Modelo siempre activo; no reentrenamiento. Backup posterior de10 originales
cifrado y verificado en Drive. GPS no simulado, primer fix37,56s y apagado/retorno
comprobados con sensores continuos. T-03 se adopta como desviacionLocationManager;
T-17 se verifica para el piloto. [Detalle y limites](CIERRE_SIN_TELEFONO_2026_12_02.md).

## EV-64. Diagnostico de flujos bloqueados y candidata (02/12/2026)

14min42s bloqueados, sin sondeos regulares ADB, USB conectado y lease activo.
El acelerometro mantiene datos (maxgap80ms) pero cuatro flujos pierden hasta575s;
no se confunde el cero de descartes con continuidad. Candidata local de
recuperacion reactiva, mismos tipos/periodos y sin alterar muestras, con47
pruebas JVM/build/lint aprobados. El ensayo fisico de627,75s no la valida:
giro y gravedad dejan446,94s finales sin cobertura; acelerometro tiene un
hueco47,42s y lineal78,29s. Se registraron111 intentos durante toda la captura.
Se descarta la candidata y se restaura la implementacion estable. No cierra
T-04/T-06, no mide bateria ni agrega datos al entrenamiento. Originales y
analisis: `phone/recovery-final-originals/` y
`phone/recovery-final-analysis.private.json`, bajo el directorio privado de cierre.
