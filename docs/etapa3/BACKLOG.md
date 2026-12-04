# Backlog de Etapa 3

Corte inicial: **2026-10-09**. Entrega Etapa3: **2026-10-30**.
Actualizacion: **2026-12-03** (Etapa4; decision documental, sin nuevas pruebas).
El30/11 quedaron13 tareas originales verificadas. El02/12 se cierran
tecnicamente T-17 (API/cola/reintentos publicados y aceptados) y T-03
(LocationManager adoptado como desviacion documentada, con GPS real).
Recuento actual: **15 V,3 P,0 N =15/18 (83,3%)**; no es una nota ni el
porcentaje global de Etapa4. T-04/T-06 siguen parciales por interrupciones
con pantalla bloqueada/autonomia; T-08 espera datos reales del autor.
El03/12 el titular solicita dejarlas pendientes para esta entrega y priorizar
el informe: T-04/T-06 no se siguen corrigiendo ni ensayando ahora. T-08 espera
la informacion de montaje que enviara posteriormente. No cambia el recuento.
El modelo SVM/RF permanece publicado y activo por defecto. Su clasificacion
experimental no confirma presencia de baches ni80% de deteccion continua.
Evidencias nuevas: EV-61/62 (preparacion), EV-63 (aceptacion remota/GPS) y
EV-64 (diagnostico bloqueado y candidata local). [Detalle](CIERRE_SIN_TELEFONO_2026_12_02.md).
Responsable: Pablo Javier Gomez Quidel.
Fuente: [inventario de Etapa 2](../etapa2/BACKLOG.md), heredado de Etapa 1.
Estados actuales sustentados por el [registro de evidencias](EVIDENCIAS.md).

## 1. Medicion del 50 % de implementacion

Se usa como referencia el inventario completo **T-01 a T-18**, sin eliminar
Room, FusedLocationProviderClient o la plataforma central. Las 26 HU siguen
visibles en la seccion 3; las diez D describen diseno y no se suman a este indice.
Los puntos de HU se conservan en la fuente original: no se mezclan con el conteo
de tareas solicitado por la rubrica.

| Estado T | Definicion | Cantidad |
|---|---|---:|
| V | Implementacion tecnica verificada para el alcance indicado, con evidencia y criterio operativo satisfecho. | 15 |
| P | Existe trabajo util, pero falta parte del criterio de cierre. | 3 |
| N | Implementacion especifica no evidenciada; puede existir diseno. | 0 |
| Total | Tareas originales, sin ponderar. | 18 |

**Avance tecnico de referencia =15/18 x100 =83,3%** (02/12: T-03 y T-17; corte anterior13/18).
**Meta de Etapa 4 = 18 / 18, contando como cerradas las desviaciones formalmente documentadas.**

V no significa aceptacion academica ni validacion completa de la HU asociada.
Cada corte conserva su fecha real; los cierres posteriores no se atribuyen retrospectivamente al30/10. Por ejemplo, T-02 verifica adquisicion SensorManager; la continuidad
operativa se revisa en T-04/T-06 y HU-03. T-13/T-15 verifican herramientas del
piloto; la validez de etiquetas y la generalizacion siguen abiertas en HU-16/17.

Esta interpretacion del denominador debe contrastarse con la retroalimentacion
cuando llegue. Si se acuerdan nuevas tareas de nivel superior, actualizar la
linea base y recalcular todos los cortes; no escoger solo las tareas faciles.
Las E3 de la seccion 4 son subtareas y no se cuentan como tareas originales extra.

## 2. Las 18 tareas y sus criterios

Los criterios siguientes hacen operable el inventario heredado. Las desviaciones
tecnologicas deben registrarse con motivo, fecha y decision antes de cerrar una
tarea cuyo requisito literal no se implemento. No se declara Room o Fused como
realizado por disponer de CSV o LocationManager.

| T | HU | Titulo heredado | Estado | Evidencia | Criterio operativo y pendiente al corte |
|---|---|---|---|---|---|
| T-01 | HU-02 | Proyecto Android y modulos | V | EV-02, EV-11 | Proyecto ejecutable con UI, servicio, captura, reloj, almacenamiento e historial identificables. Evidencia de build historico y fuente actual. Refactorizacion global no es condicion de esta tarea. |
| T-02 | HU-03 | SensorManager | V | EV-02, EV-03, EV-11 | Registro/desregistro y muestras de los cinco flujos inerciales exportadas con timestamps y conteos. Satisfecho para adquisicion; robustez permanece en T-04/T-06. |
| T-03 | HU-04 | LocationManager (desviacion de FusedLocationProviderClient) | V | EV-11, EV-26/46, EV-63 | Decision tecnica02/12 bajo la autorizacion del titular para avanzar los cierres: se adopta GPS_PROVIDER/LocationManager sin declarar Fused implementado. Permiso denegado ya probado30/11; control real02/12:329 fixes GPS no simulados, primer fix37,56s, precision reportada mediana20,40m; apagar/activar GPS interrumpe y reanuda posiciones, sensores continuos. No mide error espacial absoluto ni atribuye aprobacion docente. |
| T-04 | HU-02/03/04 | Foreground Service captura | P | EV-02, EV-03, EV-27/46/47 | EV-27: cortes bloqueada con servicio activo. EV-46: lease parcial incorporada y probada en JVM, pero diez minutos bloqueados siguen con estancamientos pese al lock/servicio activos. EV-47: dos campañas encendidas continuas, hasta 49 min 50 s; no resuelven el caso bloqueado. Faltan correccion/ensayo y autonomia sin alimentacion. |
| T-05 | HU-06 | Room y DAOs (sustituidos por CSV + ZIP) | V | EV-01, EV-11, EV-26, EV-45 | 30/11: Pablo delega la seleccion tras revisar el ensayo; se adopta CSV en flujo + ZIP con desviacion documentada. Force-stop real conserva los cinco CSV y una marca; historial senala cierre incompleto, exportacion/CRC/nueve SHA y lectura aprobados. Cola final no persistida observada hasta 1,178 s. Room no implementado; no acredita corte electrico, perdida del dispositivo ni aceptacion docente. |
| T-06 | HU-06 | Escritura por lotes | P | EV-02, EV-03, EV-11, EV-27/45/46/47 | CSV + ZIP adoptados, cierre forzado recuperable EV-45. EV-47 verifica 66 min de campañas encendidas, cinco flujos continuos y cero descartes/pendientes. EV-46 reproduce cortes bloqueada incluso con wake lock; falta solucion y comparacion fisica aprobada. Cero descartes de cola no equivale a continuidad. |
| T-07 | HU-07 | Esquema exportacion | V | EV-03, EV-04, EV-12, EV-23, EV-43/44/45 | 30/11: Pablo adopta contrato minimo vial-capture-min-1, sobre preview-2. Dos ZIP reales identicos, nueve hashes, CRC y lectura JVM/Python/API aprobados, incluido ensayo incompleto. Compatibilidad historica y corrupcion cubiertas por tests. Desviacion explicita frente al V1 original: no streams/ ni sequence_no retroactivo. Cierre tecnico, sin atribuir aceptacion academica. |
| T-08 | HU-08 | Montaje y ficha | P | EV-05, EV-43/44 | Ficha editable/snapshot comprobados en telefono. 30/11: Pablo solicita dejar pendientes los datos reales de cada vehiculo y montaje hasta comunicarlos. No se completan por inferencia ni se reescribe RAW. |
| T-09 | HU-09/16 | Anotacion | V | EV-02, EV-20, EV-22, EV-23 | Dos sesiones reales: UI y burbuja, dos marcas/deshacer/cierre/exportacion; snapshots prueban misma sesion y primera marca conservada, CRC/SHA y lectura V0 aprobados. Deshacer vacio conserva inicio y muestra aviso; fallos de almacenamiento/reloj cubiertos por pruebas JVM. GPS sin fijaciones bloquea deteccion, sin impedir inspeccionar las marcas. |
| T-10 | HU-10/11 | Refinar QualityReport | V | EV-13 | Politica INVALID y continuidad compartida, bloqueo antes de procesar, ventanas sin cruzar huecos, eventos separados y segmentos SIN_DATOS probados; V0/exportacion distinguen no evaluado de cero. Verificacion tecnica, no validacion cientifica ni reparacion de captura. |
| T-11 | HU-15 | Sensibilidad V0 | V | EV-05, EV-25 | Protocolo de variacion de parametros V0, resultados comparables y decision justificada. Verificada 14/11: protocolo y regla declarados antes del barrido, 90 configuraciones (umbral x ventana x senal), tabla con IC Wilson y configuracion candidata congelada (vertical, 0,5 s, umbral 3,25). Elegida con datos de exploracion; su validacion en el recorrido reservado queda en E3-17. |
| T-12 | HU-23 | Matching uno-a-uno | V | EV-24 | Asociar eventos y referencias con tolerancias declaradas; cada referencia/deteccion se usa una vez. Probar duplicados, eventos cercanos y ausencia de coincidencia. Verificada 14/11: algoritmo hungaro con ventana de desfase 1,0-4,5 s, 17 pruebas (incluye optimalidad contra fuerza bruta) y tabla reproducida sobre 46 marcas. La aplicacion al recorrido reservado queda en E3-16. |
| T-13 | HU-16 | Dataset features | V | EV-05, EV-06, EV-09 | Construccion reproducible de ventanas/features con fuentes, configuracion y exclusiones registradas. Codigo y ejecuciones evidenciados; calidad cientifica de etiquetas sigue en HU-16. |
| T-14 | HU-17 | Split grupos | V | EV-05, EV-06, EV-09 | Separacion por grupo, ida/vuelta juntas para LOCO local, purga y comprobaciones de no compartir sesiones. Externo por archivo no demuestra independencia geografica. |
| T-15 | HU-17 | Baseline supervisado | V | EV-05, EV-06, EV-09 | Umbral y RF entrenados/evaluados con parametros y resultados reproducibles, sin ajuste en test. Satisfecho como comparacion exploratoria, no detector operativo. |
| T-16 | HU-20 | PostgreSQL/PostGIS | V | EV-14, EV-15, EV-16 | Migraciones, PostGIS, restricciones y rol backend verificados; flujo integrado con dos cuentas Auth reales y ZIP propio completado en ambas, mapas/resultados/originales y aislamiento 404. Verificacion tecnica; no cierra toda la HU. |
| T-17 | HU-21 | FastAPI | V | EV-12/14/18/28/29/43/60/61/63 | API/cola y0003 publicadas02/12 en Railway, un proceso/replica y volumen conservados. Dos ZIP reales reciben202, completan con modelo activo; APK/4G reenvia uno y recibe200 sin duplicado (10 trabajos). Reinicio controlado conserva IDs/originales/hashes; otra cuenta404 en privados y403 en refresco, mapa compartido permitido. Duplicados historicos completos conservados. Recuperacion tras muerte abrupta probada localmente; reinicio remoto con cola vacia. WiFi observado: subidas incompletas408 a60s;4G aprobado. Cupo32MiB/cuenta/24h,20 trabajos; no SLA ni recuperacion Auth completa. |
| T-18 | HU-19/22 | Mapa con endpoints | V | EV-07, EV-12, EV-18/19, EV-26, EV-43/44 | 30/11: mapa autenticado, filtros API/web y APK comprobados. Telefono con Google real: fechas de carga inclusivas, capa manual/candidatos, tipo BACHE/LOMO, area valida/incompleta/sin resultados, paginacion filtrada y limpiar. Mantiene cortes, leyenda, atribucion y candidatos experimentales. Cierre tecnico de mapa/filtros; no acredita detector, precision GPS ni ensayo vial. |

## 3. Inventario completo de historias

I = implementacion evidenciada; P = parcial; N = no evidenciada. Estos estados
conservan el sentido del corte de Etapa 2; I no equivale a HU aceptada. No se usan
para calcular el indicador T de la seccion 1.

| HU | EP | Estado | Situacion actual y siguiente comprobacion |
|---|---|---|---|
| HU-01 | EP-01 | P | Diseno y vista de integracion disponibles; actualizar arquitectura al implementar servicios y registrar ADR. |
| HU-02 | EP-02 | I | Inicio/fin y ZIP reales; verificar ID y flujo integrado de nueva captura. |
| HU-03 | EP-02 | I | Cinco sensores registrados; continuidad presenta huecos y requiere ensayos. |
| HU-04 | EP-02 | I | GPS LocationManager real; probar ausencia/denegacion y conservar diferencias con T-03. |
| HU-05 | EP-02 | P | Conteos/estado y pantallas disponibles; revisar cambios de ciclo de vida y estados de fallo. |
| HU-06 | EP-03 | I (CSV + ZIP) | Desviacion Room adoptada para implementacion; escritura, historial y recuperacion fisica verificados EV-45. T-04/T-06 conservan su alcance de continuidad y escritura sostenida. |
| HU-07 | EP-03 | I (contrato minimo) | Contrato minimo adoptado por Pablo, exportacion real repetida identica, hashes/compatibilidad y errores verificados EV-43/44/45. Diferencias del V1 completo documentadas. |
| HU-08 | EP-04 | P | Ficha configurable/snapshot comprobados en captura propia EV-43/44; completar datos reales de campana. |
| HU-09 | EP-04 | I | Ensayo propio UI/burbuja con dos marcas, deshacer, cierre y ZIP leido en V0 aprobado EV-23; no valida etiquetas de baches reales. |
| HU-10 | EP-05 | I | Politica de bloqueo y continuidad probada, EV-13; no implica resolver las perdidas de captura. |
| HU-11 | EP-05 | I | Calidad GPS implementada; medir error espacial contra referencia cuando exista. |
| HU-12 | EP-06 | I | Preprocesamiento V0 legado; compatibilidad y bloques continuos nativos pendientes. |
| HU-13 | EP-06 | I | Features V0/piloto y contrato120 del modelo versionados; equivalencia de inferencia numerica867 SVM/960 RF y67 ventanas reales comprobada EV-60. No equivale a generalizacion o presencia validada. |
| HU-14 | EP-07 | I | Baseline V0 y candidatos experimentales para el mapa nativo implementados; validacion cientifica del detector pendiente. |
| HU-15 | EP-07 | I | Estudio de sensibilidad V0 completo sobre datos de exploracion (T-11, EV-25); confirmar la configuracion congelada en el recorrido reservado. |
| HU-16 | EP-07 | P | EV-48:113 marcas conservadas, cuatro contextos mezclados excluidos de la ampliacion principal y47 controles de quietud autorizados, todavia provisionales. Etiquetas fisicas y normales confirmados requieren revision. |
| HU-17 | EP-07 | P | EV-48/50 RF historicos conservados; EV-52/60 incorporan revision humana y separan tipo/contexto. SVM aumentado sobre67 referencias B/L:80,6% por campana y79,1% por captura, precision L40%/37,5%, recuperacion60%. Modelo publicado y activo EV-60, sin nueva campana independiente. V0 solo se asocia a16/67 referencias del estudio de puente y ninguna L: falta cobertura/presencia, generalizacion y evaluacion continua; no se declara80% del producto. |
| HU-18 | EP-08 | I | Asociacion GPS y cortes; error espacial real pendiente. |
| HU-19 | EP-10 | I | Mapa V0 y mapa central autenticado web/APK implementados; Google real y filtros en telefono comprobados el 30/11 (EV-44), ademas de EV-28/29. Ensayo vial y precision espacial pendientes. |
| HU-20 | EP-09 | P | Base y flujo con cuentas reales verificados (T-16/EV-16); integracion completa de plataforma y aceptacion de HU pendientes. |
| HU-21 | EP-09 | P | API/Railway/carga comprobados EV-28/29; idempotencia/cola implementadas y probadas localmente EV-43. Migracion y activacion remota pendientes. |
| HU-22 | EP-10 | I | Filtros API/web y controles APK verificados EV-43/44: fecha de carga inclusiva, capa/tipo/area, validacion, vacio, paginacion y limpiar. Implementacion comprobada; no equivale a aceptacion academica. |
| HU-23 | EP-11 | P | Matching uno-a-uno y metricas por evento implementados (T-12, EV-24): recall 41,3 % sobre 46 marcas de exploracion. Falta aplicarlo al recorrido reservado y revisado. |
| HU-24 | EP-11 | P | Alertas/km y sin referencia/km calculados (EV-24); FP/km solo con referencia completa revisada, pendiente de la campana. |
| HU-25 | EP-11 | N | Repetibilidad requiere pasadas comparables e identidad de defectos revisada. |
| HU-26 | EP-11 | P | Diagnostico de montaje y perdidas; ensayos controlados pendientes. |

Recuento de HU: **12 I, 13 P, 1 N** (14/11). Las tareas tecnicas y las historias tienen
granularidad distinta; no se afirma que el 42,3 % de HU I cumpla el 50 % de tareas.

## 4. Subtareas ejecutables de Etapa 3

Pendiente = planificada y no completada. Parcial = hay codigo/evidencia previa,
pero falta el cierre indicado. Prioridad A: proximo trabajo; B: integrar antes
de validacion; C: respaldo o continuidad. Responsable de todas: Pablo, con apoyo
tecnico; los ensayos fisicos dependen de su telefono y disponibilidad.

| ID | Padre | Prioridad | Estado al corte | Trabajo y evidencia de cierre | Dependencia |
|---|---|---|---|---|---|
| E3-01 | T-07, HU-07 | A | Verificada (contrato minimo) | Contrato minimo adoptado por Pablo el 30/11, manifiestos/compatibilidad, ZIP JVM y exportaciones reales APK -> Python/API comprobados. Desviacion del V1 original explicita; no aprobacion docente atribuida. | EV-04, EV-12, EV-23, EV-43/44/45 |
| E3-02 | T-09, HU-09 | A | Verificada | EV-23: dos sesiones de prueba, UI/burbuja, dos marcas/deshacer/cierre/ZIP, snapshots intermedios y lectura V0. Sin GPS recibido; deteccion bloqueada correctamente. | Telefono y auditoria EV-23 |
| E3-03 | T-10, HU-10/11 | A | Verificada | Politica compartida y estados V0/API/exportacion, bloques continuos y ventanas con cobertura GPS probados; inspeccion preservada (EV-13). | EV-13 |
| E3-04 | T-17, HU-21 | A | Verificada | API local con carga, trabajo, resultados y mapa en modo inspeccion; ZIP real procesado y pruebas automatizadas (EV-12). No cierra el padre T-17. | Contrato local E3-01 |
| E3-05 | T-16, HU-20 | A | Verificada | Migraciones, PostGIS, restricciones y rol backend comprobados; flujo integrado con dos cuentas Auth reales y ZIP propio aprobado (EV-15/16). | Proyecto Supabase |
| E3-06 | T-17, HU-21 | B | Verificada | Dos cuentas confirmadas, registro/login cliente, renovacion/cierre reales e aislamiento comprobados en API y Edge (EV-16). La APK tiene su subtarea separada. | E3-04, E3-05, proyecto Supabase |
| E3-07 | T-17, HU-21 | B | Verificada (piloto) | EV-63:0003/cola publicadas, dos cargas202, replay200 desde APK sin segundo trabajo, permisos y persistencia tras reinicio remoto aprobados. Recuperacion abrupta sigue con evidencia localEV-43/61; limites de red documentados. | E3-04, E3-05 |
| E3-08 | T-17, HU-21 | B | Parcial | TLS y restauracion sintetica PostGIS aprobados (EV-17). API/web Railway operativas, seis originales persistentes, dos cuentas y permisos comprobados; respaldo externo real PostgreSQL/Auth/originales cifrado y verificado por descarga (EV-28). Google interactivo en web/APK y mapa web confirmados por el titular el 25/11. Carga estatica nueva APK -> Railway -> mapa comprobada (EV-29), sin API local ni adb reverse. Calendario de respaldo y recuperacion completa Auth no ensayados. | E3-06, E3-07, respaldo y credenciales |
| E3-09 | T-17, HU-07/21 | B | Verificada (flujo estatico) | EV-29: captura nueva propia exportada/subida por el titular, COMPLETED en Railway, sensores coincidentes y presencia en mapa API/APK. Google real, archivos locales conservados, sin API local ni adb reverse; cable conectado para revision. No acredita ensayo vial ni continuidad bloqueada. Reintentos manuales; idempotencia remota comprobada02/12 (EV-63). | E3-06, E3-07, E3-08, telefono |
| E3-10 | T-18, HU-19/22 | B | Verificada (mapa/filtros) | Mapa y permisos web/APK; filtros API/web, controles APK y aceptacion fisica comprobados EV-43/44. No cambia ZIP privado ni permiso de analisis del analista. Reintentos remotos siguen en E3-07. | E3-05, E3-06, E3-07 |
| E3-11 | T-18, HU-19/22 | B | Verificada (alcance autenticado) | Mapa compartido entre autenticados con trayectorias completas autorizadas y candidatos experimentales, sin propietarios/ZIP/tokens en las geometrías. Integracion mapa/filtros comprobada EV-44; no confirma baches ni valida precision vial. | E3-10 y decision de alcance EV-18 |
| E3-12 | T-04/06, HU-03/26 | A | Verificada (diagnostico estacionario) | EV-27, 22/11: cuatro capturas encendida/bloqueada, primeros 600 s comparados, conteos/tiempos/cola y ZIP auditados. Continuidad OK encendida y cortes reproducibles bloqueada; consumo no medido por alimentacion conectada. No cierra T-04/T-06. | Telefono, EV-03, EV-27 |
| E3-13 | T-04/06, HU-03/26 | B | Pendiente | Aplicar mejora segun diagnostico y repetir pruebas encendida/bloqueada; tabla antes/despues de descartes, huecos y consumo. | E3-12, telefono |
| E3-14 | T-08, HU-08/25 | A | Parcial | Completar ficha y fijar protocolo de pasadas comparables. Reservar recorrido de evaluacion y registrar incertidumbre 2-3 s. | Datos reales de captura |
| E3-15 | T-13/15, HU-14/17/24 | B | Parcial | Detector V0 experimental aplicado al mapa sobre ventanas elegibles con bloqueo por calidad/cortes; seis trabajos y 53 candidatos en EV-19. Falta evaluar episodios contra referencia reservada y contrato de features/modelo para uso operativo. | E3-03, E3-14 |
| E3-16 | T-12, HU-23/24 | B | Parcial | Matching uno-a-uno y metricas por evento implementados y aplicados a datos de exploracion (EV-24). Falta aplicarlo al recorrido reservado, FP/km con referencia completa y registrar casos no evaluables. | E3-15, referencias, campana |
| E3-17 | T-08/12/14/15, HU-16/25/26 | B | Pendiente | Pasadas comparables y evaluacion reservada; congelar configuracion antes de prueba final, revisar normales y falsos positivos. | E3-14, E3-15, E3-16, terreno |
| E3-18 | T-11, HU-15 | C | Verificada | Estudio de sensibilidad V0 con protocolo previo, 90 configuraciones, tabla, grafico y configuracion congelada en configs/v0_candidata_2026-11-14.json (EV-25). | Datos y protocolo |
| E3-19 | T-03/05, HU-04/06 | C | Verificada (desviaciones tecnicas) | CSV+ZIP adoptados30/11 y LocationManager02/12, con motivos, limites y pruebas reales. Room/Fused no implementados ni aprobacion academica presumida. | EV-45/46/63; DECISIONES_ETAPA4.md |
| E3-20 | HU-01/21/26 | B | Parcial | EV-61/62/63: reintentos/cola/migracion, dos cuentas, restauracion real de aplicacion, rendimiento local y CPU/memoria/volumen Railway medidos; APK/4G y reinicio remoto aceptados. Permanecen continuidad bloqueada, autonomia y limites de transferencia WiFi; sin SLA o recuperacion completa Auth. | E3-07, E3-08, E3-10, EV-61/62/63/64 |
| E3-21 | HU-01, documentacion | A | Parcial | Informe en borrador, evidencias y backlog actualizados el 30/10 (EV-22). Incrementos posteriores a 78f1ac9 ya incluidos en 0d4d1a8; commits del 14/11 propuestos en PLAN_ETAPA4.md. Falta revision final y version de entrega. | Revision de cambios existentes y plantilla del autor |
| E3-22 | Retroalimentacion | A | Verificada (registro) | Pablo transcribio el 30/10 el comentario positivo de Etapa 2 y nota 7.0, sin correcciones especificas. EV-22/FB-01 registran fuente y decision; no se atribuyen mejoras internas al profesor. Fecha exacta del correo no aportada. | Transcripcion del autor |

E3-21/E3-22 y pruebas complementan la rubrica; no aumentan por si mismas el
numerador de las 18 T. E3-15 no se considera resuelta por ejecutar el clasificador
solo en ventanas elegidas con las anotaciones.

## 5. Camino al umbral y decisiones

Primera ruta de referencia definida al inicio: **T-07, T-09, T-10 y T-16**.
T-10 se verifica el 10/10 y T-16 el 16/10; T-09 se verifica el 30/10 con EV-23.
La referencia del 14/11 era 10/18, tras verificar T-12 y T-11.
T-07 se verifica el 30/11 con el contrato minimo adoptado y su desviacion V1.
Se eligieron por brechas concretas y evidencias obtenibles: contrato, prueba
integrada de anotacion, calidad y persistencia central. No se cuentan hasta
cumplir sus criterios; el alcance de T-07 se acordo expresamente el 30/11.

T-18, T-05 y T-07 se verificaron el 30/11: **13/18 = 72,2 %**.
El02/12 T-03 y T-17 elevan el corte actual a **15/18 =83,3%**.
T-04/T-06 y T-08 siguen parciales; cada cierre real se contabiliza una vez.
No se modifica el denominador ni se convierte este recuento en nota de Etapa4.

Al comenzar una tarea: registrar criterio, entradas y dependencias. Al cerrarla:
enlazar commit, prueba/demo, resultado, fecha real y limitaciones. Actualizar
estado, evidencia y recuento juntos. Si falla, registrar fallo y siguiente accion.
Se mantiene pendiente cualquier tarea sin evidencia de cierre.

Revision del 22/11: EV-27 verifica el diagnostico estacionario E3-12, pero
reproduce cortes con pantalla bloqueada. T-04/T-06 siguen parciales y no hay
nuevos cierres de tareas originales: 10 V, 6 P y 2 N (55,6 %).

## 6. Registro de cambios del backlog

| Fecha | Cambio | Motivo | Alcance |
|---|---|---|---|
| 2026-10-09 | Se crea corte Etapa 3 con 18 T y 26 HU conservadas. | Usuario solicita plan verificable para el 50 %. | Revision tecnica local; retroalimentacion docente pendiente. |
| 2026-10-09 | Lectura nativa reconocida como implementada para inspeccion. | EV-04 posterior al backlog del 27/09. | HU-07/T-07 siguen parciales por contrato y ensayo integrado. |
| 2026-10-09 | Cinco T con alcance tecnico verificado y ocho parciales. | Codigo, informes y tests sostienen criterios operativos explicitos. | No cambia objetivos ni acredita validacion completa de HU. |
| 2026-10-09 | Se desglosan usuarios, API, despliegue, mapa y pruebas. | Propuesta de plataforma discutida con Pablo. | Subtareas planificadas; proveedor/contratacion/despliegue aun pendientes. |
| 2026-10-09 | E3-04 verificada; T-17/HU-21 pasan de N a P y E3-07/10 quedan parciales. | API local y ZIP real comprobados, EV-12. | 5 V, 9 P, 4 N; avance T conserva 27,8 %. Sin cuentas ni servicio publicado. |
| 2026-10-10 | T-10/E3-03 verificadas; T-16/HU-20 pasan de N a P. | EV-13 calidad y EV-14 modelo/migracion/autorizacion. | 6 V, 9 P, 3 N: 33,3 %. PostgreSQL/Supabase reales pendientes; cambios aun en copia de trabajo, E3-21 pendiente. |
| 2026-10-16 | Conexion real, migraciones PostGIS y rol backend comprobados. | EV-15: siete pruebas runtime con rollback, geometria/FK/rangos y arranque central 200/401. | Se conserva el recuento hasta validar el flujo con cuentas Auth reales. Sin despliegue ni cambios Android. |
| 2026-10-16 | T-16 y E3-05/E3-06 verificadas; E3-08 parcial. | EV-16: dos cuentas confirmadas, ZIP real en ambas, aislamiento 404 y cliente probado en Edge; preparacion de despliegue y respaldo local. | 7 V, 8 P, 3 N: 38,9 %. Publicacion HTTPS y subida APK pendientes; no implica aceptacion academica de HU. |
| 2026-10-30 | Se incorporan los incrementos del 18/23/25 de octubre y pruebas nuevas del 30/10. | EV-17/22: recuperacion sintetica, Google/roles, mapa experimental, APK, Railway y registro de retroalimentacion. | Se conserva 7 V, 8 P, 3 N; se actualizan los parciales sin cerrar criterios ausentes. Ensayo T-07/T-09 e informe final pendientes al corte de esta revision. |
| 2026-10-30 | T-09/E3-02 verificadas; T-07 sigue parcial. | EV-23: ensayo UI y burbuja, guardia Deshacer vacio, snapshots/ZIP/V0 y hashes. | 8 V, 7 P, 3 N: 44,4 %. GPS sin fijaciones y contrato V1 quedan explicitados; no se declara 50 % ni precision del detector. |
| 2026-11-14 | T-12 verificada; HU-24 pasa de N a P; E3-16 parcial. | EV-24: 17 pruebas de matching, suite 164 aprobadas/8 omitidas y tabla 46/37/19 reproducida. | 9 V, 7 P, 2 N: 50,0 %. Metricas sobre datos de exploracion; recorrido reservado y FP/km pendientes de la campana. |
| 2026-11-14 | T-11/E3-18 verificadas; HU-15 pasa a I. | EV-25: protocolo y regla declarados antes del barrido, 90 configuraciones, recall 65,2 % (IC 50,8-77,3) con 4,53 alertas/km frente a 41,3 % con 2,70 del V0; configuracion congelada. | 10 V, 6 P, 2 N: 55,6 %. Recall sesgado hacia arriba por elegir y medir con los mismos datos; validacion en recorrido reservado pendiente (E3-17). |
| 2026-11-14 | Filtros del mapa en API; decisiones T-03/T-05/T-17 propuestas; E3-19/E3-20 parciales. | EV-26: 11 pruebas de filtros; DECISIONES_ETAPA4.md y PLAN_ETAPA4.md. | Recuento sin cambio (10 V, 6 P, 2 N). Desviaciones no cuentan como cierre hasta su aprobacion y ensayos. |
| 2026-11-25 | API/web activas en Railway con HTTPS, permisos de dos cuentas y seis originales persistentes; copia externa real verificada y SSH temporal revocado. | EV-28: arranque corregido, 12 pruebas y controles sobre el dominio publico. | Recuento sin cambio (10 V, 6 P, 2 N); Google en web/APK y mapa web confirmados por el titular; captura/carga APK sin USB, continuidad e idempotencia pendientes. |
| 2026-11-30 | T-07/T-08/T-17 avanzan; T-18 verificada tras integrar controles APK con mapa real. | EV-43: suites, cola/reinicio y PostgreSQL locales. EV-44: captura tecnica, ficha inmutable, dos ZIP identicos y filtros/paginacion/limpiar en telefono con Google. | 11 V, 5 P, 2 N (61,1 % tecnico). T-07 requiere alcance minimo, T-08 ficha real y T-17 activacion remota; no cambia detector ni repara continuidad bloqueada. |
| 2026-11-30 | T-05 y T-07 verificadas para las desviaciones explicitas adoptadas. | EV-45: cierre forzado fisico con fuentes/exportacion conservadas; Pablo delega almacenamiento y acepta contrato minimo. | 13 V, 4 P, 1 N (72,2 % tecnico). No se afirma Room implementado ni V1 completo ni aprobacion docente. T-08 queda pendiente por solicitud del titular. |
| 2026-12-02 | T-03 y T-17 verificadas en el alcance declarado. | EV-63: GPS real y desviacion documentada; cola/migracion publicadas, dos cargas202 y replay200 APK/4G, reinicio/privacidad. EV-64 conserva fallo bloqueado. |15 V,3 P,0 N (83,3% tecnico). No100% ni cierre academico. |
