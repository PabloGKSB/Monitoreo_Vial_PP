# Decisiones de arquitectura pendientes · Etapa 4

Fecha: 14/11/2026. Tareas: T-03 (FusedLocationProviderClient), T-05 (Room), T-17 (idempotencia de carga) y T-18 (filtros del mapa).
Estado inicial 14/11: propuestas. Actualizacion 30/11: Pablo delega la
seleccion de almacenamiento tras revisar el ensayo fisico; se adopta CSV
en flujo + ZIP para la implementacion y T-05, sin afirmar Room implementado
ni aprobacion del profesor. T-03 sigue propuesta y requiere sus pruebas.
El cierre tecnico se distingue de la aceptacion academica de la desviacion.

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
- [x] Permiso de ubicación denegado → la app muestra «Sin permiso preciso», la captura IMU continúa y el ZIP queda sin GPS; el V0 bloquea la detección.
- [x] GPS desactivado durante la captura → estado «GPS desactivado», hueco registrado en el ZIP, el V0 corta el recorrido en el hueco.
- [x] Registrar en la ficha de sesión (T-08) el tiempo hasta el primer fix y la precisión horizontal mediana de la campaña.

### Decision y ensayo02/12

Se adopta tecnicamente LocationManager/GPS_PROVIDER dentro de la autorizacion
del titular para avanzar todos los cierres. No se afirma que el titular haya
pronunciado una aprobacion especifica de Fused, ni que el profesor acepte la
desviacion. Se conservan los motivos anteriores y se documenta la sustitucion.
EV-46 ya comprueba permiso denegado. EV-63 agrega329 fijaciones GPS reales,
primer fix37,56s y precision horizontal reportada14,39?61,45m (mediana20,40m).
La interrupcion/reanudacion GPS se registra en CSV al apagar/activar el
proveedor; los cinco flujos IMU permanecen continuos y sin descartes. T-03
se cierra para ese alcance; error espacial absoluto/repetibilidad siguen enOE6.

## 2. T-05 · Almacenamiento: CSV en flujo + ZIP en lugar de Room

**Estado actual.** Las muestras IMU van a una cola acotada (`ArrayBlockingQueue`) y un hilo escritor las agrega a CSV con `BufferedWriter`, con `flush` aproximadamente cada segundo y `fd.sync()` al cierre normal; los descartes por cola llena se cuentan (`capture/ImuSessionWriter.kt`). Las marcas usan `fd.sync()` por escritura en `storage/AnnotationCsvStore.kt`; el historial lee los archivos (`history/TripHistory.kt`). El ZIP final lleva CRC y SHA-256 verificados (EV-23). Pruebas JVM: `ImuWriterTest`, `ImuArchiveTest`, `AnnotationCsvStoreTest`, `TripHistoryTest`.

**Decision adoptada 30/11: CSV en flujo + ZIP; Room no implementado.**

Pablo responde que elijamos lo mas conveniente, con respaldo, al presentar
la alternativa y el resultado de recuperacion. Se mantiene una sola fuente
CSV compatible con V0/API, sin duplicar formatos. EV-45 cuantifica el
intervalo final no persistido y conserva fuentes, hashes y APK previa.
La copia externa de produccion sigue su plan independiente; este ensayo
local no promete respaldo automatico nuevo en Google Drive ni tolerancia a
perdida del dispositivo. Falta aceptacion docente si se exige para el informe.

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
- [x] Recuperacion, 30/11 (EV-45): force-stop real durante captura, historial "Requiere revision", marca conservada sin fin inventado; ZIP CRC/nueve SHA y lectura Python aprobados. Ultima muestra guardada a 0,896-1,178 s del intervalo de cierre segun flujo. No demuestra tolerancia a corte electrico: el flush periodico no equivale a fsync periodico; fd.sync se ejecuta al cerrar normalmente.

T-05 queda verificada para esta arquitectura. El requisito literal Room
se registra sustituido; no se lo presenta como codigo implementado.

## 3. T-17 · Idempotencia de la carga (diseño del 14/11; incremento local 30/11)

**Actualizacion 30/11, EV-43:** idempotencia y cola persistente implementadas y
probadas localmente. El texto de diseno siguiente conserva su corte historico;
el estado nuevo y las condiciones de migracion estan en
[cargas/reintentos/cola](../../deploy/CARGAS_REINTENTOS_COLA.md). No se aplico
0003 ni se desplego este incremento; T-17 sigue parcial hasta aceptacion remota.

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

Actualizacion 30/11, EV-43: controles web existentes y controles APK de fecha,
capa, tipo y area implementados localmente, con paginacion filtrada y limpiar.
EV-44 completa la comprobacion en telefono con Google y mapa publicado:
fecha inclusiva/vacio, capa/tipo/area, validacion, paginacion y limpiar.
T-18 queda verificada tecnicamente; no cambia detector ni prueba precision GPS. La fecha
filtrada es la de carga, no la de captura; la APK convierte fechas locales a
UTC y hace inclusivo el dia final sin modificar el contrato de la API.

## 5. Dataset Random Forest: diversidad de eventos y condiciones (26/11)

EV-60,02/12: por instruccion de Pablo, se integra el mejor candidato como
clasificador por defecto de API/web/APK; no se deja apagado como funcion
opcional. Fuente probada y publicada tras autorizacion expresa. Exportacion numerica
SVM/RF sin dependencias de entrenamiento, equivalencia867/960 vectores y67
ventanas reales. API conserva V0/3,5 como generador; nuevo endpoint privado
de predicciones, mapa agrega tipos propuestos/contexto y APK los consume.
Estudio fuera de grupo: solo16/67 referencias asociadas a candidatos V0,
ninguna L; traduccion de reloj13/16 por campana frente12/16 directa, con51
sin candidato retenidas. No valida80% de recorrido ni resuelve omisiones.
Se prepara paquete aislado sobre fuente25/11 para no arrastrar migracion0003
ni cola pendientes; base/auth/lector/config byte-identicos. APK compilada,
41 JVM/lint y web19 aprobados; pruebas API del paquete163,8 descartables
omitidas. Railway SUCCESS1ae5f99d y /health confirman modelo activo; APK
nueva lista, sin telefono conectado para instalar. Fuente aislada151/18,
sin cambio de base/variables/volumen ni reprocesamiento masivo. Cargas
antiguas necesitan actualizar candidatos; nuevas clasifican automaticamente.

EV-59,02/12: se cierra esta ronda local de entrenamiento con candidato
experimental congelado mv-event-context-20261202-r1. Ensayo final acotado de
umbrales y tres focos, con seleccion interna purgada:92 ajustes, sin mejora
sobre54/67=80,6% por campana y53/67=79,1% por captura. Tres focos fijos
empeoran45/67 y46/67; seleccion conserva adaptive120/umbral0. Precision L
40%/37,5%, recuperacion60%; meta precision60% no alcanzada. No se alteran
etiquetas ni se excluyen errores para cumplirla. Paquete Python portable,
pesos/versiones/manifiesto y ficha; paridad67 referencias desde seis RAW,
19 controles de rechazo y92 ajustes reproducidos. API sigue V0: no se conecta
aun SVM al mapa. Referencia de pulsacion y centro de pico V0 difieren y
requieren evaluar alineacion antes de atribuirle las metricas. Integracion
propuesta: API clasifica candidato experimental y APK consume resultado;
sin inferencia nativa Android ni presencia general validada. Cierre de ronda
experimental no equivale a cumplir80% por clase, publicar o cerrar HU-17.

EV-58,02/12: ensayo del SVM actual con formulas sinteticas congeladas y
aumento exclusivo del entrenamiento con variaciones suaves de padres reales.
Mismos67 examenes B/L y nueve particiones purgadas: mejora54/67=80,6% por
campana y53/67=79,1% por captura, frente52/67 y49/67. Control de repetir los
mismos padres logra53/67 y52/67: ventaja adicional del cambio de senal solo
un acierto por protocolo. Recupera48/57 B y6/10 L por campana; precision L40%.
No alcanza80% por clase; responder siempre B daria85,1% global y cero lomos.
Formulas desde cero empeoran42/67 y45/67, por lo que no se adoptan. Candidato
local con67 reales y100 descendientes de50 padres, no167 observaciones
independientes. Verificacion de45 ajustes,800 probes y fuentes; HTML offline
con36 ondas. Se conserva contexto previo sin nueva validacion, falta detector
de presencia y no cambia produccion. Evidencia exploratoria, sin cierres del
backlog ni nueva campana independiente.

EV-57,01/12: busqueda de33 configuraciones con seleccion interna por captura
y purga50m, respaldo fijo en una particion insuficiente. Seleccion anidada
74,6% por campana/61,2% por captura, sin ventaja consistente; forma relativa,
ventanas ampliadas y plantillas tampoco superan el SVM previo. El usuario
autoriza una referencia comun aproximada para tres lomos; sensibilidad
entrenada sin usar referencias de prueba mejora52/67=77,6% por campana,
mantiene49/67=73,1% por captura. Recupera47 B/5 L frente44/6 anteriores;
no se declara80% por clase. Tiempos comunes no se tratan como limites fisicos
confirmados ni se agregan al gold temporal. Modelos y fuentes previos intactos;
se conserva candidato alternativo local, sin despliegue ni nueva validacion.

EV-56,01/12: con las campanas existentes y sin solicitar mas capturas, se
separan tipo local (67 B/L) y contexto (69 CAM frente47 quietud provisional;
44 contextos desconocidos excluidos). Localizador automatico dentro8s con
prior aprendido solo del entrenamiento: pico dentro30/35, limites IoU>=0,5
13/35 por campana. RF binario59,7%; comparacion fija SVM mejora74,6%, con
44/57 B y6/10 L, precision L31,6%. Por captura SVM73,1%. Contexto87,1%
frente a proxies debiles no acredita precision fisica del pavimento ni80%
del producto. Paquetes separados y funcion de inferencia local guardados;
sin detector general de presencia, campana independiente o despliegue.
La meta80% por clase queda no alcanzada; entrega documenta avances y limites
en vez de convertir mayorias triviales o proxies en validacion. Ver EV-56.

EV-55,01/12: combinaciones80/120 ensayadas con reglas congeladas: promedio
50/50 y prioridad al BACHE predicho por RF80. Prioridad B logra60,2% por
campana (36 B/2 L/30 CAM),56,6% por captura; no domina al RF120 en F1
macro por campana ni acierto por captura (61,9%). El promedio da56,6%
en ambos. Se guardan paquetes locales como candidatos, sin escoger aciertos
con la etiqueta verdadera, buscar pesos o reemplazar el detector. Se conserva
el compromiso de clase y la necesidad de evaluacion futura reservada.

EV-54,01/12: reentrenamiento local autorizado con113 referencias revisadas,
40 intervalos explicitos y73 contextos8s. Evento local separado del contexto
en R2-CM-01: objetivo57 B/10 L/46 CAM, propuestas de archivo56/10/47 intactas.
Guardados principal120, control80 y especialista120, sin reemplazar pesos
anteriores. Comparacion contra las mismas etiquetas revisadas: por campana
base45,1%, etiquetas56,6%, etiquetas+intervalos58,4%; por captura48,7%,
51,3%,61,9%. El principal mejora CAM/lomos pero pierde baches por campana
(35->20/57); control conserva35/57. Se mantienen ambos candidatos para
estudiar ese compromiso, sin seleccionar/desplegar por porcentaje global.
Evaluacion retrospectiva asistida por ventanas humanas, no descubrimiento
automatico de intervalos ni deteccion continua validada. Ver EV-54.

EV-51, ensayo sintetico posterior: 160 realizaciones base y siete variantes
emparejadas (1.120 vectores, no independientes). Especialista compatible con
77/80 baches/lomos artificiales; principal77/120, solo1/40 camino malo.
Estos porcentajes describen el generador, no exactitud en carretera. Se
ensaya tambien aumento de senales de91 padres reales (182 hijos), contra
base y control de copias exactas, con pruebas exclusivamente reales:
campana fuera44,2%->40,7%; captura fuera46,0%->44,2%. No se adopta este
aumento como mejora. Misma RF/80 features,27 ajustes, padres separados
del examen y margen+/-8,5s comprobado a>50m de toda trayectoria reservada.
Fuentes/modelos reales intactos; senales artificiales solo en artefactos
privados, utiles para robustez e inspeccion. No cambian API, detector,
etiquetas, backlog ni metadatos de montaje pendientes. Ver EV-51.

EV-50, aclaracion posterior: el titular solicita entrenar realmente un
artefacto con todas las marcas disponibles. Se ajusta el principal con113
(66 B/12 L/35 CAM), conservando las cuatro mezcladas senaladas, y se guardan
los pesos localmente. Especialista78 y auxiliar con quietud provisional160
tambien guardados; todas las filas verificadas dentro de cada bosque.
Modelos finales usan100% del conjunto correspondiente. La evaluacion se
hace con otros ajustes temporales: principal44,2% por campana y46,0% por
captura completas fuera, sobre las113 referencias. El97,3% de ajuste
interno se identifica como entrenamiento, no validacion. Guardado local
completado, despliegue/inferencia continua no realizados. Ver EV-50.

EV-49, posterior: se recupera por solicitud del titular la base binaria
Control + patron de80 features de la imagen37/2/3/5 (89,4% en marca fuera,
con capturas compartidas). Se reproduce exactamente y se amplia sin cambiar
parametros. Todas las referencias nuevas mantienen89,4% y recuperan un lomo
mas, perdiendo un bache; excluyendo mezcladas baja a87,2%. Por capturas nuevas
completas cae71,4% ->64,3%,0/3 lomos en ambas. La extension3 clases tampoco
mejora consistentemente. Se conserva como base experimental, sin sustituir
el detector publicado. Mas detalle y variantes declaradas en EV-49.

Actualizacion 30/11, EV-48: campanas nuevas R1/R2 incorporadas en un ensayo
comparativo congelado.46 marcas nuevas no solapadas y47 controles de quietud
provisional; las113 etiquetas originales se conservan. El titular autoriza
seleccionar senales tranquilas, pero no se convierten en pavimento normal
confirmado. Resultado mixto: tres clases por corredor47,6% ->47,6%; episodios
69,8% ->63,5%; capturas nuevas47,8% ->45,7%. F1 macro por corredor sube
0,342 ->0,370, pero no hay mejora consistente. Cuatro clases provisionales
mejoran en lo antiguo y empeoran en lo nuevo. No reemplazar el detector
publicado ni declarar validacion final. Protocolo, fuentes y limites en EV-48.

Direccion de trabajo confirmada por Pablo el 26/11: las capturas nuevas con
referencias y condiciones distintas aportan al entrenamiento para reducir
confusiones entre tipos de evento. La captura EV-30 se destina a preparar
ejemplos de entrenamiento, junto con la campana anterior; no se descarta por
tener siete marcas de lomo de toro ni por no tener nuevas marcas BACHE.

- Conservar clases explicitas BACHE, LOMO_DE_TORO, CAMINO_MALO y NORMAL
  revisado. Un lomo no es pavimento normal; tampoco se renombra como bache.
- Campana anterior: 39 marcas BACHE, una LOMO_DE_TORO y 13 CAMINO_MALO.
  Captura nueva: siete LOMO_DE_TORO y tres CAMINO_MALO. Son anotaciones,
  no un conteo de obstaculos fisicos independientes.
- Pablo confirma tramos de camino normal en la captura nueva; falta delimitar
  sus intervalos. Ausencia de marca no asigna automaticamente la clase NORMAL.
  CAMINO_MALO describe potencialmente un tramo, no solo un punto.
- Preparar ventanas/episodios comparables, respetando el instante de marcado:
  campana anterior con desfase de 2,5 s. En EV-31 se interpreto el marcado
  nuevo como desfase cero; el 27/11 Pablo precisa que presiono despues del
  paso, mientras continuaba la respuesta del vehiculo. El retraso exacto
  sigue desconocido; el toque no fija el inicio fisico del evento. Usar caracteristicas
  de aceleracion y giroscopio y estudiar el contexto de velocidad.
  Gravedad/orientacion permiten estudiar compensacion del montaje; no se
  supone que todas las columnas RAW deban entrar directamente al clasificador.
- Registrar sesion, corredor, sentido, velocidad y montaje; conservar casos
  inciertos para revision. Distintas ventanas del mismo paso por un obstaculo
  no cuentan como observaciones independientes.
- Separar entrenamiento y evaluacion por sesiones/corredores y evitar que el
  mismo defecto de ida/vuelta quede en ambos grupos. Si EV-30 entra en el
  entrenamiento del futuro modelo, no usarla como su prueba reservada.

Estado de implementacion: el piloto existente en src/pilot es binario
BACHE/NORMAL y el detector desplegado es el V0 experimental por umbral.
Se realizo un prototipo multiclase local separado, registrado en EV-31:
126 ventanas (63 referencias manuales y 63 normales candidatas sin revisar).
Con la captura nueva completa fuera del entrenamiento reconoce 1/7 lomos;
entrenando con otros episodios de la misma sesion y excluyendo vecinos a
50 m reconoce 4/7. El segundo resultado no acredita generalizacion a una
sesion nueva. F1 macro de cuatro clases con sesiones/corredores separados y
purga espacial: 0,354; las etiquetas normales siguen siendo provisionales.
Pendientes: revisar referencias e intervalos normales, reducir la asociacion
entre clase y sesion, recoger ambas clases en las mismas nuevas sesiones y
reservar otra sesion completa para evaluar. Este ensayo no actualiza el
piloto binario oficial ni el detector publicado; subir un ZIP no entrena
automaticamente Random Forest. Se conservan los analisis exploratorios
previos y la configuracion congelada del 14/11.

EV-32 contrasta ventanas de tres segundos a partir de esa aclaracion:
mejoran el contexto visible, pero no el reconocimiento de lomos en este RF.
Sobre 123 ventanas comunes (tres normales excluidas por el margen ampliado),
el control de 1,5 s reconoce 1/7 lomos nuevos con sesion completa fuera;
tres segundos centrados y tres segundos con 0,5 s de adelanto reconocen
0/7 cada uno. Es sensibilidad posterior al ensayo anterior, sin seleccionar
el desfase por pico ni ajustar el modelo. Estudiar la secuencia temporal y
la maniobra como contexto; frenar y acelerar no asigna la etiqueta lomo.

EV-33 estudia los picos con reglas automaticas iguales para todas las clases:
altura maxima (dos variables), morfologia de picos (32) y recorte de 0,6 s
alrededor del maximo (36). Mismas 123 ventanas y particiones que EV-32.
Con la sesion nueva fuera reconocen 0/7, 0/7 y 1/7 lomos, respectivamente;
compartiendo otros episodios de la sesion con exclusion espacial, 2/7 cada
uno. Los rangos de altura se solapan entre baches y lomos en esta muestra.
No seleccionar picos manualmente por etiqueta ni convertirlos en verdad
del obstaculo. La limitacion de entrenamiento por sesion sigue siendo un
solo lomo antiguo al reservar los siete nuevos; faltan ejemplos mixtos en
mas sesiones y revision independiente antes de concluir sobre el metodo.

EV-34 precisa la referencia de anotacion: Pablo pulsa mientras la respuesta
del evento sigue en curso. No interpretar el toque como fin del evento.
Se revisa exactamente [-1,+1] s alrededor de cada marca (dos segundos),
sin desplazarla, con contexto ampliable para la revision humana. La marca
6 contiene una excursion vertical maxima a +0,70 s del toque; otras marcas
tienen mayor amplitud antes y oscilaciones posteriores. El recorte de marca
7 contiene menos amplitud y su mayor extremo cercano queda a -2,21 s.
Conservar tiempo del toque, intervalo propuesto e incertidumbre por separado;
pendiente confirmar con el operador los limites de cada episodio. Esta
inspeccion no reentrena ni valida el clasificador, ni asigna automaticamente
inicio/final fisicos usando picos.

EV-35 amplia el soporte de revision humana a todas las marcas de la captura
EV-30: tres CAMINO_MALO y siete LOMO_DE_TORO, con ventanas [-4,+4] s y toque
central. Atlas HTML interactivo y PDF de una ficha por evento. Cada episodio
tiene ID estable CM-01..03 o LT-01..07. Registrar por separado los limites
y el tipo propuestos por el operador; la etiqueta original permanece intacta.
Las notas descargadas son propuestas para revisar antes de preparar el
dataset. No se consideran verificados los ocho segundos completos como
evento ni se reentrena a partir de este documento automaticamente.

EV-36 extiende la revision a las 61 marcas de la campana anterior, agrupadas
por las tres capturas reales: Prieto Norte (7), Monte Oscuro (32) y Las
Mariposas (22). HTML unico con ventanas [-4,+4] s centradas en la pulsacion
original, sin aplicar la correccion de 2,5 s, por confirmacion expresa de
Pablo. Los IDs PN/MO/LM permiten comunicar interpretaciones por captura.
Solo se genero HTML; no PDF. La revision humana propuesta queda separada
de las anotaciones originales y no se incorpora al modelo automaticamente.

## 6. Hipotesis de duracion, impacto y velocidad (29/11)

Pablo propone distinguir camino malo por vibracion prolongada alrededor de
la marca, baches por respuesta impulsiva y descenso de velocidad, y lomos
por otra relacion entre picos y velocidad. EV-37 prueba caracteristicas
numericas de esas hipotesis con ventanas de ocho segundos, conservando
etiquetas originales y sin imponer reglas de velocidad baja por clase.

Ensayo exploratorio local con 102 ventanas comunes, 63 referencias manuales
y 39 normales candidatas. F1 macro entre corredores/sesiones con purga de
huellas GPS: 0,348 control previo -> 0,375 duracion/forma/velocidad. La mejora
global es pequena: baches 19/39 -> 20/39, camino malo 1/16 -> 2/16, lomos
1/8 -> 0/8. Duracion/forma reconoce 6/7 lomos al aprender de otros episodios
de la sesion nueva, frente a 4/7 del control; con esa sesion completa fuera
reconoce 0/7. Agregar velocidad deja el secundario en 5/7. Los criterios
aportan informacion parcial pero no separan de forma fiable las tres clases.

Conservar la propuesta como hipotesis de caracteristicas. Confirmar limites
de tramos CAMINO_MALO, impactos y normales antes de fijar reglas; recoger
baches y lomos en las mismas nuevas sesiones, variando velocidades de forma
documentada, y reservar una sesion independiente. Los datos ya revisados
no pasan a ser una prueba reservada por aplicar separacion de grupos.
No se publica ni sustituye el detector; resultados completos en el HTML
privado de .api_local/duration-speed-trial-20261129. No se genero PDF.

## 7. Parecido de formas y alineacion comparativa (29/11)

Pablo propone buscar patrones comunes sin asumir que la respuesta aparece
en el mismo segundo respecto al toque. EV-38 compara ondas y envolventes
RMS con desplazamiento acotado +/-3 s, conservando las ventanas originales
de ocho segundos y sin desplazar las anotaciones guardadas. Mantener
amplitud fisica, parecido normalizado y posicion temporal como datos
distintos. Las correlaciones no son probabilidades de una clase.

Hay pares similares de la misma etiqueta en capturas distintas y tambien
parecidos altos entre etiquetas diferentes. Las bandas de pico vertical
de las tres clases se solapan: no asignar una etiqueta por amplitud o
similitud alta solamente. Los ejemplos centrales y intervalos alineados
son candidatos de revision, no limites fisicos confirmados ni plantillas
validadas de bache/lomo/camino malo. Conservar casos ambiguos.

La clasificacion por plantillas entre tres clases manuales aporta un
indicio (envolventes/exemplos centrales F1 0,407 vs RF 0,272 de EV-37),
pero al agregar normales candidatos no mejora el RF (0,252 vs 0,375).
Son comparaciones posteriores a examinar los datos; falta revisar intervalos,
normales y confirmar generalizacion en sesiones nuevas. No se sustituye
el detector publicado. Entrega solo HTML en la carpeta privada
.api_local/pattern-similarity-20261129; no se genero PDF.

## 8. Fusion de firmas temporales en Random Forest (29/11)

Por solicitud de Pablo, EV-39 agrega parecidos a una plantilla central por
clase o hasta tres variantes al RF de duracion/energia/forma/velocidad.
Plantillas solo de train; cada fila de entrenamiento excluye su episodio,
solapamientos y vecinos antes de elegir sus referencias. No se usan las
plantillas descriptivas globales de los graficos para evaluar test.

Mismas 102 ventanas y particiones de EV-37: F1 macro cuatro clases 0,3752
control -> 0,3751 con una plantilla + base y 0,3642 con hasta tres. Una
plantilla mejora BACHE 20/39 -> 25/39, baja CAMINO_MALO 2/16 -> 1/16 y
mantiene LOMO 0/8. Exactitud 50,0% -> 53,9%, sin mejora equilibrada.
Tres clases manuales: F1 0,2718 -> 0,2967; aun sin recuperar lomos. El
secundario con otros episodios nuevos conserva 5/7 lomos con hasta tres,
igual al control. No se elige modelo para publicar. Informe completo en
.api_local/rf-signature-trial-20261129; sin PDF ni cambios al detector.

Priorizar limites confirmados de episodios/controles normales y sesiones
con baches y lomos en condiciones compartidas. El parecido visual agrupado
por etiqueta no acredita una firma exclusiva ni deteccion continua.

## 9. Revision de las formas de lomo sin entrenar (29/11)

Por solicitud de Pablo, EV-40 inspecciona solo las ocho referencias de lomo.
Conservar las ventanas originales -4/+4 s y el RAW. La vista adicional de
4 Hz permite describir oscilaciones lentas: seis nuevas muestran una
secuencia ilustrativa cresta-valle-cresta con crestas separadas 0,74-1,01 s.
La seleccion es visual y posterior; no usar ese rango como regla de clase,
ni las crestas como limites confirmados o asignacion a ruedas. LT-06 tiene
mas grupos y PN-03 una forma lenta mucho menor; no forzarlos a coincidir
ni eliminar referencias distintas para mejorar resultados.

El maximo de toda una ventana puede caer en otro grupo de vibracion
(LT-04); un lomo puede incluir un pico fuerte (LT-05, 7,21 m/s2 a 12 Hz).
Revisar la secuencia y los limites antes de reducirla a un unico pico.
La unica referencia antigua disponible para entrenar al reservar la nueva
captura presenta otras velocidades y distribucion espectral. Es una
limitacion de representatividad documentada, no una causa del RF aislada
experimentalmente. Esta revision no mide mejora de clasificacion ni
entrena, sustituye o publica modelos. Informe de ocho fichas solo HTML
en .api_local/lomos-review-20261129; no se genera PDF.

## 10. Entrenamiento binario del patron lento (30/11)

Pablo autoriza probar el entrenamiento de esa forma frente a baches.
EV-41 usa las 47 marcas originales, con recorte automatico identico para
ambas etiquetas y sin usar limites manuales ni tiempos respecto al toque
como variables. RF fijo; control57, patron23 y combinado80. No seleccionar
o publicar una variante: al reservar capturas completas todas mantienen
0/8 lomos correctos; baches 24/39, 22/39 y 19/39 respectivamente.

Al reservar marcas con sesiones compartidas las tres reconocen 5/7 lomos
nuevos, pero distintos: el combinado recupera LT-07 y pierde LT-02 respecto
al control. Baches 36/39 control vs 37/39 combinado; esa diferencia no
acredita una mejora reproducible. El patron solo acierta 32/39 baches.
La captura nueva no tiene baches y el ensayo no mide separacion mixta en
sesiones nuevas. No equiparar esta tarea binaria con el detector continuo
ni con pruebas anteriores de tres/cuatro clases.

Conservar los recortes fallidos/ambiguos: seleccionar automaticamente
energia lenta puede perder una cresta relevante o tomar otro grupo.
Confirmar limites y reunir varias sesiones con las dos etiquetas antes
de volver a ajustar; reservar datos nuevos para evaluar transferencia.
Informe y artefactos privados solo HTML en
.api_local/lomo-bache-pattern-trial-20261130; modelos oficiales intactos.

## 11. Tres etiquetas y persistencia de vibracion (30/11)

Pablo solicita incluir camino malo en el enfoque de Control + patron.
EV-42 conserva las 63 marcas originales y usa cuatro variantes previas
al ajuste: control57, patron23, combinado80 y combinado+persistencia101.
La persistencia resume el contexto de seis segundos de tres sensores,
con criterios relativos internos fijos y distribucion de energia; no
considerarla duracion confirmada del tramo o regla exclusiva de clase.

Con sesiones compartidas, combinado80 pasa de B26/L6/C5 a B31/L6/C7 al
agregar persistencia, y F1 macro de 0,555 a 0,655 (44/63 aciertos). Hay
mejora exploratoria respecto al control y combinado del mismo problema
de tres clases. En capturas completas, combinado22/0/5 pasa a 25/0/5:
mejora parcial, aun sin reconocer ningun lomo. Patron solo recupera 8/16
caminos malos pero pierde baches; no elegir una variante solo por una clase.

La tercera clase hace mas exigente el problema. Sobre las mismas 47
referencias y variables anteriores, combinado80 pasa de B37/L5 binario a
B26/L6 con tercera clase en marcas. No comparar 89,4% binario con la
exactitud total de 63 marcas y tres etiquetas como si fuera el mismo test.
Mantener tanto las ganancias como las nuevas confusiones visibles.

Conservar el enfoque como candidato experimental, sin sustituir el modelo
publicado. Confirmar limites y sesiones mixtas nuevas antes de evaluar
transferencia o deteccion continua; no se incluyen normales en este ensayo.
Informe solo HTML e inspector de todas las marcas en
.api_local/three-event-pattern-trial-20261130; sin despliegue ni PDF.


## Actualizacion02/12: T-17 publicado y aceptado

0003_job_retries se aplica con respaldo previo consistente y escritores en
mantenimiento. Se conservan los dos COMPLETED duplicados, usando el mas antiguo
para replay mediante replay_canonical. Sin nuevos grants ni politicas RLS.
Publicacionaf952505-b23f-41a1-866a-47412bd9275f, fuente163 archivos revisada.
Dos cargas reales202 y replay200 desde APK/4G, total10 estable; originales y
permisos comprobados tras reinicio controlado con cola vacia. Muerte abrupta
se comprueba solo en local. T-17 quedaV en el alcance del piloto (EV-63).
Cupo vigente32MiB/cuenta/24h y20 trabajos; no se modifica el presupuesto.
La redWiFi observada agota la recepcion60s de algunas cargas;4G completa el
mismo reenvio. El limite no se relaja ni se atribuye causa de red especifica.
