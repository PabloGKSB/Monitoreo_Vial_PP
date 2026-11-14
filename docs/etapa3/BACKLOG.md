# Backlog de Etapa 3

Corte inicial: **2026-10-09**. Entrega: **2026-10-30**.
Actualizacion documental y de evidencias: **2026-10-30**; T-12 y T-11 el **2026-11-14** (Etapa 4).
Se conservan los siete cierres del 16/10 y se agrega T-09, verificada el 30/10
mediante ensayo fisico de anotacion/exportacion EV-23. Total: ocho cierres.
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
| V | Implementacion tecnica verificada para el alcance indicado, con evidencia y criterio operativo satisfecho. | 10 |
| P | Existe trabajo util, pero falta parte del criterio de cierre. | 6 |
| N | Implementacion especifica no evidenciada; puede existir diseno. | 2 |
| Total | Tareas originales, sin ponderar. | 18 |

**Avance tecnico de referencia = 10 / 18 x 100 = 55,6 %** (corte 14/11, con T-12 y T-11).
**Meta de Etapa 4 = 18 / 18, contando como cerradas las desviaciones formalmente documentadas.**

V no significa aceptacion academica ni validacion completa de la HU asociada.
La clasificacion es una revision local actualizada el 30/10, no una fecha retrospectiva de
terminacion. Por ejemplo, T-02 verifica adquisicion SensorManager; la continuidad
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
| T-03 | HU-04 | FusedLocationProviderClient | N | EV-11, EV-26 | Implementar el proveedor previsto y probar ausencia/denegacion de GPS, o documentar formalmente la sustitucion y su equivalencia. LocationManager existente no cierra la tarea literal. 14/11: desviacion propuesta y justificada en DECISIONES_ETAPA4.md; pendiente de aprobacion y de ensayo de permiso denegado/GPS apagado. |
| T-04 | HU-02/03/04 | Foreground Service captura | P | EV-02, EV-03 | Servicio existente. Instrumentar continuidad y demostrar ensayos comparables con pantalla encendida/bloqueada; informar huecos, bateria y errores. |
| T-05 | HU-06 | Room y DAOs | N | EV-01, EV-11, EV-26 | Entidades, DAOs y migracion ejecutables con pruebas de escritura/consulta/recuperacion, o cambio de alcance documentado. Los CSV no acreditan Room. 14/11: desviacion propuesta (CSV en flujo + ZIP) en DECISIONES_ETAPA4.md; pendiente de aprobacion y de ensayo de cierre forzado. |
| T-06 | HU-06 | Escritura por lotes | P | EV-02, EV-03, EV-11 | Cola/escritor existentes. Medir carga y descartes, tratar saturacion y cierre; demostrar resultado antes/despues bajo protocolo fijo. Revisar vinculo original con Room. |
| T-07 | HU-07 | Esquema exportacion | P | EV-03, EV-04, EV-12, EV-23 | Exportacion propia con marca/deshacer, integridad y lectura nativa aprobadas el 30/10. Sigue pendiente resolver el contrato de entrega preview/V1; el ensayo no implementa V1 ni acredita GPS recibido. |
| T-08 | HU-08 | Montaje y ficha | P | EV-05 | Completar ficha real: vehiculo, dispositivo, montaje, operador, ruta/sentido y versiones. Conservar incertidumbres; ficha utilizable antes de nuevas pasadas. |
| T-09 | HU-09/16 | Anotacion | V | EV-02, EV-20, EV-22, EV-23 | Dos sesiones reales: UI y burbuja, dos marcas/deshacer/cierre/exportacion; snapshots prueban misma sesion y primera marca conservada, CRC/SHA y lectura V0 aprobados. Deshacer vacio conserva inicio y muestra aviso; fallos de almacenamiento/reloj cubiertos por pruebas JVM. GPS sin fijaciones bloquea deteccion, sin impedir inspeccionar las marcas. |
| T-10 | HU-10/11 | Refinar QualityReport | V | EV-13 | Politica INVALID y continuidad compartida, bloqueo antes de procesar, ventanas sin cruzar huecos, eventos separados y segmentos SIN_DATOS probados; V0/exportacion distinguen no evaluado de cero. Verificacion tecnica, no validacion cientifica ni reparacion de captura. |
| T-11 | HU-15 | Sensibilidad V0 | V | EV-05, EV-25 | Protocolo de variacion de parametros V0, resultados comparables y decision justificada. Verificada 14/11: protocolo y regla declarados antes del barrido, 90 configuraciones (umbral x ventana x senal), tabla con IC Wilson y configuracion candidata congelada (vertical, 0,5 s, umbral 3,25). Elegida con datos de exploracion; su validacion en el recorrido reservado queda en E3-17. |
| T-12 | HU-23 | Matching uno-a-uno | V | EV-24 | Asociar eventos y referencias con tolerancias declaradas; cada referencia/deteccion se usa una vez. Probar duplicados, eventos cercanos y ausencia de coincidencia. Verificada 14/11: algoritmo hungaro con ventana de desfase 1,0-4,5 s, 17 pruebas (incluye optimalidad contra fuerza bruta) y tabla reproducida sobre 46 marcas. La aplicacion al recorrido reservado queda en E3-16. |
| T-13 | HU-16 | Dataset features | V | EV-05, EV-06, EV-09 | Construccion reproducible de ventanas/features con fuentes, configuracion y exclusiones registradas. Codigo y ejecuciones evidenciados; calidad cientifica de etiquetas sigue en HU-16. |
| T-14 | HU-17 | Split grupos | V | EV-05, EV-06, EV-09 | Separacion por grupo, ida/vuelta juntas para LOCO local, purga y comprobaciones de no compartir sesiones. Externo por archivo no demuestra independencia geografica. |
| T-15 | HU-17 | Baseline supervisado | V | EV-05, EV-06, EV-09 | Umbral y RF entrenados/evaluados con parametros y resultados reproducibles, sin ajuste en test. Satisfecho como comparacion exploratoria, no detector operativo. |
| T-16 | HU-20 | PostgreSQL/PostGIS | V | EV-14, EV-15, EV-16 | Migraciones, PostGIS, restricciones y rol backend verificados; flujo integrado con dos cuentas Auth reales y ZIP propio completado en ambas, mapas/resultados/originales y aislamiento 404. Verificacion tecnica; no cierra toda la HU. |
| T-17 | HU-21 | FastAPI | P | EV-12, EV-14/18, EV-21/22 | API con Google, permisos usuario/analista, V0 y carga APK implementados. Infraestructura Railway preparada, sin despliegue operativo al ultimo corte. Faltan idempotencia, cola durable y aceptacion del alojamiento. 14/11: idempotencia disenada (clave propietario + SHA-256 del ZIP, indice unico parcial, seis casos de prueba) en DECISIONES_ETAPA4.md, sin implementar por cambiar contrato APK y requerir migracion. |
| T-18 | HU-19/22 | Mapa con endpoints | P | EV-07, EV-12, EV-16, EV-18/19 | Mapa compartido autenticado en web/APK con recorridos, marcas y candidatos experimentales. El titular autorizo compartir trayectorias completas; no es mapa anonimo. 14/11: filtros por fecha de carga, tipo y area implementados en GET /v1/map con 11 pruebas (EV-26). Faltan controles en web/APK y aceptacion integrada completa. |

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
| HU-06 | EP-03 | P | CSV e historial local; recuperacion y desviacion Room pendientes. |
| HU-07 | EP-03 | P | ZIP nativo legible y ensayo real marca/deshacer/exportacion aprobado EV-23; contrato de entrega preview/V1 pendiente. |
| HU-08 | EP-04 | P | Metadatos parciales; completar ficha de sesion real. |
| HU-09 | EP-04 | I | Ensayo propio UI/burbuja con dos marcas, deshacer, cierre y ZIP leido en V0 aprobado EV-23; no valida etiquetas de baches reales. |
| HU-10 | EP-05 | I | Politica de bloqueo y continuidad probada, EV-13; no implica resolver las perdidas de captura. |
| HU-11 | EP-05 | I | Calidad GPS implementada; medir error espacial contra referencia cuando exista. |
| HU-12 | EP-06 | I | Preprocesamiento V0 legado; compatibilidad y bloques continuos nativos pendientes. |
| HU-13 | EP-06 | I | Features en V0 y piloto; versionar contrato entre entrenamiento e inferencia. |
| HU-14 | EP-07 | I | Baseline V0 y candidatos experimentales para el mapa nativo implementados; validacion cientifica del detector pendiente. |
| HU-15 | EP-07 | I | Estudio de sensibilidad V0 completo sobre datos de exploracion (T-11, EV-25); confirmar la configuracion congelada en el recorrido reservado. |
| HU-16 | EP-07 | P | Dataset local/externo construido; normales candidatos y etiquetas requieren revision. |
| HU-17 | EP-07 | P | RF/umbral y transferencia medidos; evaluar inferencia continua en datos reservados. |
| HU-18 | EP-08 | I | Asociacion GPS y cortes; error espacial real pendiente. |
| HU-19 | EP-10 | I | Mapa V0 y mapa central autenticado web/APK implementados; dominio operativo y aceptacion completa pendientes. |
| HU-20 | EP-09 | P | Base y flujo con cuentas reales verificados (T-16/EV-16); integracion completa de plataforma y aceptacion de HU pendientes. |
| HU-21 | EP-09 | P | JWT, Google, roles, V0 y carga desde APK implementados; idempotencia, cola durable y despliegue operativo pendientes. |
| HU-22 | EP-10 | P | Mapa compartido, paginacion y filtros por fecha/tipo/area en la API (EV-26); controles de filtro en web/APK pendientes. |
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
| E3-01 | T-07, HU-07 | A | Parcial | Contrato y perfiles probados; paquete real exportado y auditado EV-23. Falta resolver preview/entrega frente al V1 previsto. | EV-04, EV-12, EV-23 |
| E3-02 | T-09, HU-09 | A | Verificada | EV-23: dos sesiones de prueba, UI/burbuja, dos marcas/deshacer/cierre/ZIP, snapshots intermedios y lectura V0. Sin GPS recibido; deteccion bloqueada correctamente. | Telefono y auditoria EV-23 |
| E3-03 | T-10, HU-10/11 | A | Verificada | Politica compartida y estados V0/API/exportacion, bloques continuos y ventanas con cobertura GPS probados; inspeccion preservada (EV-13). | EV-13 |
| E3-04 | T-17, HU-21 | A | Verificada | API local con carga, trabajo, resultados y mapa en modo inspeccion; ZIP real procesado y pruebas automatizadas (EV-12). No cierra el padre T-17. | Contrato local E3-01 |
| E3-05 | T-16, HU-20 | A | Verificada | Migraciones, PostGIS, restricciones y rol backend comprobados; flujo integrado con dos cuentas Auth reales y ZIP propio aprobado (EV-15/16). | Proyecto Supabase |
| E3-06 | T-17, HU-21 | B | Verificada | Dos cuentas confirmadas, registro/login cliente, renovacion/cierre reales e aislamiento comprobados en API y Edge (EV-16). La APK tiene su subtarea separada. | E3-04, E3-05, proyecto Supabase |
| E3-07 | T-17, HU-21 | B | Parcial | Repositorio y flujo real de dos cuentas aprobados (EV-16); recuperacion probada en SQLite. Faltan cola durable, reintentos e idempotencia. | E3-04, E3-05 |
| E3-08 | T-17, HU-21 | B | Parcial | TLS de ambos tramos y restauracion sintetica PostGIS aprobados (EV-17). Railway con volumen, dominio y variables preparado (EV-21). Falta respaldo externo PostgreSQL/Auth/originales, build del codigo actual y despliegue con aceptacion. | E3-06, E3-07, respaldo y credenciales |
| E3-09 | T-17, HU-07/21 | B | Parcial | Google/PKCE, mapa y carga de ZIP propios desde APK implementados (EV-18). Conserva archivos offline; ensayo con captura nueva y sincronizacion completa pendiente. Sin reintento automatico mientras falte idempotencia. | E3-06, E3-07, E3-08, telefono |
| E3-10 | T-18, HU-19/22 | B | Parcial | Mapa, historial y permisos en web/APK; analista puede analizar cargas ajenas, ZIP original solo del propietario (EV-18). Filtros por fecha/tipo/area en la API (EV-26). Faltan controles en web/APK y aceptacion completa. | E3-05, E3-06, E3-07 |
| E3-11 | T-18, HU-19/22 | B | Parcial | Alcance actualizado por el titular: mapa compartido entre autenticados, con trayectorias completas autorizadas y candidatos experimentales; no vista anonima (EV-18/19). No incluye propietarios/ZIP/tokens. Cierre integrado del mapa pendiente. | E3-10 y decision de alcance EV-18 |
| E3-12 | T-04/06, HU-03/26 | A | Pendiente | Instrumentar pantalla, tiempos de recepcion, cola y descartes por flujo; medir estado actual bajo protocolo fijo. | Telefono, EV-03 |
| E3-13 | T-04/06, HU-03/26 | B | Pendiente | Aplicar mejora segun diagnostico y repetir pruebas encendida/bloqueada; tabla antes/despues de descartes, huecos y consumo. | E3-12, telefono |
| E3-14 | T-08, HU-08/25 | A | Parcial | Completar ficha y fijar protocolo de pasadas comparables. Reservar recorrido de evaluacion y registrar incertidumbre 2-3 s. | Datos reales de captura |
| E3-15 | T-13/15, HU-14/17/24 | B | Parcial | Detector V0 experimental aplicado al mapa sobre ventanas elegibles con bloqueo por calidad/cortes; seis trabajos y 53 candidatos en EV-19. Falta evaluar episodios contra referencia reservada y contrato de features/modelo para uso operativo. | E3-03, E3-14 |
| E3-16 | T-12, HU-23/24 | B | Parcial | Matching uno-a-uno y metricas por evento implementados y aplicados a datos de exploracion (EV-24). Falta aplicarlo al recorrido reservado, FP/km con referencia completa y registrar casos no evaluables. | E3-15, referencias, campana |
| E3-17 | T-08/12/14/15, HU-16/25/26 | B | Pendiente | Pasadas comparables y evaluacion reservada; congelar configuracion antes de prueba final, revisar normales y falsos positivos. | E3-14, E3-15, E3-16, terreno |
| E3-18 | T-11, HU-15 | C | Verificada | Estudio de sensibilidad V0 con protocolo previo, 90 configuraciones, tabla, grafico y configuracion congelada en configs/v0_candidata_2026-11-14.json (EV-25). | Datos y protocolo |
| E3-19 | T-03/05, HU-04/06 | C | Parcial | Decision propuesta 14/11: desviacion documentada para ambas, con motivos, impacto y comprobaciones de cierre (DECISIONES_ETAPA4.md, EV-26). Falta aprobacion y ensayos en telefono. | Revision de compromisos, telefono |
| E3-20 | HU-01/21/26 | B | Parcial | Validacion integrada: permisos de dos cuentas, ZIP invalido, reintentos, dos cargas simultaneas y reinicio; latencia/memoria con entorno documentado. 14/11: trazabilidad a pruebas existentes en PLAN_ETAPA4.md; faltan reintentos (T-17) y medicion de latencia/memoria. | E3-07, E3-08, E3-10 |
| E3-21 | HU-01, documentacion | A | Parcial | Informe en borrador, evidencias y backlog actualizados el 30/10 (EV-22). Incrementos posteriores a 78f1ac9 ya incluidos en 0d4d1a8; commits del 14/11 propuestos en PLAN_ETAPA4.md. Falta revision final y version de entrega. | Revision de cambios existentes y plantilla del autor |
| E3-22 | Retroalimentacion | A | Verificada (registro) | Pablo transcribio el 30/10 el comentario positivo de Etapa 2 y nota 7.0, sin correcciones especificas. EV-22/FB-01 registran fuente y decision; no se atribuyen mejoras internas al profesor. Fecha exacta del correo no aportada. | Transcripcion del autor |

E3-21/E3-22 y pruebas complementan la rubrica; no aumentan por si mismas el
numerador de las 18 T. E3-15 no se considera resuelta por ejecutar el clasificador
solo en ventanas elegidas con las anotaciones.

## 5. Camino al umbral y decisiones

Primera ruta de referencia definida al inicio: **T-07, T-09, T-10 y T-16**.
T-10 se verifica el 10/10 y T-16 el 16/10; T-09 se verifica el 30/10 con EV-23.
La referencia actual es 8/18. T-07 conserva pendiente resolver el contrato V1.
Se eligieron por brechas concretas y evidencias obtenibles: contrato, prueba
integrada de anotacion, calidad y persistencia central. No se cuentan hasta
cumplir sus criterios; T-07 depende de resolver el alcance de entrega preview/V1.

T-17 y T-18 son objetivos de la plataforma, adicionales a esos cuatro cierres:
si tambien se verifican, el recuento seria **11/18 = 61,1 %**. Es una proyeccion,
no el avance actual. Cerrar T-04/T-06 mediante ensayos es valioso y puede cambiar
la ruta de trabajo; cada cierre real se contabiliza una sola vez.

Al comenzar una tarea: registrar criterio, entradas y dependencias. Al cerrarla:
enlazar commit, prueba/demo, resultado, fecha real y limitaciones. Actualizar
estado, evidencia y recuento juntos. Si falla, registrar fallo y siguiente accion.
Se mantiene pendiente cualquier tarea sin evidencia de cierre.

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
