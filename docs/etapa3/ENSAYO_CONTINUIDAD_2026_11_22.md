# Ensayo de continuidad y recuperacion del servicio local

Fecha: **22/11/2026**, America/Santiago. Etapa 4, tareas T-04/T-06.
Estado: **cuatro capturas cerradas, exportadas y auditadas; continuidad bloqueada no aprobada**.

## Alcance y condiciones

Se aplica el protocolo de [PLAN_ETAPA4.md, seccion 2.2](PLAN_ETAPA4.md):
cuatro capturas estacionarias de diez minutos, alternando pantalla encendida,
bloqueada, encendida y bloqueada. El titular autorizo el ensayo y desbloqueo
el telefono cuando fue necesario para cerrar una captura desde la aplicacion.

- Dispositivo M2007J3SY, Android 12, MIUI V140; APK 1.0, codigo 1.
- APK instalada el 23/10; sin reinstalacion ni cambios de captura entre condiciones.
- Fuente local revisada: commit `4e4ab5a` del 14/11.
- Telefono quieto, conectado a alimentacion, bateria inicial 100 %.
- Cinco flujos inerciales solicitados a 100 Hz y GPS solicitado a 1 Hz.
- Comprobacion ADB aproximadamente cada 45 segundos: estado de pantalla y
  conteos de filas escritas. La prueba no representa uso desconectado ni reposo profundo.
- Se comparan **los primeros 600 segundos del reloj monotono de cada captura**.
  La duracion total incluye el tiempo posterior necesario para desbloquear y cerrar.
- Una captura breve preliminar comprobo inicio/cierre; no forma parte de las cuatro.

No se evalua autonomia: el telefono estuvo cargando. Tampoco se evalua precision
de deteccion de baches, velocidad, comportamiento en movimiento o un recorrido reservado.

## Resultados de captura

La aceleracion total corresponde al acelerometro fisico; la aceleracion lineal,
la gravedad y la orientacion son otros flujos del dispositivo. Los conteos IMU
suman los cinco flujos y excluyen GPS y anotaciones.

| Captura | Pantalla | Duracion total (s) | IMU en 0-600 s | GPS en 0-600 s | Descartes de cola | Calidad del ZIP completo |
|---|---|---:|---:|---:|---:|---|
| 1 | Encendida | 610,179 | 308.555 | 586 | 0 | OK |
| 2 | Bloqueada | 752,011 | 115.892 | 45 | 0 | WARNING |
| 3 | Encendida | 610,189 | 308.611 | 590 | 0 | OK |
| 4 | Bloqueada | 686,949 | 107.563 | 55 | 0 | WARNING |

**Hallazgo confirmado en la captura 2:** dentro del intervalo comparado,
GPS deja de aportar posiciones cerca de 60,88 s; giroscopio y gravedad cerca
de 181,34 s, y orientacion cerca de 181,30 s. La aceleracion lineal conserva
algunas muestras hasta 395,87 s. La aceleracion total sigue hasta el final,
con menor cantidad de registros que en las capturas encendidas.

**Repeticion en captura 4:** la ultima posicion GPS del intervalo comparado
queda en 60,71 s y giroscopio/gravedad llegan hasta 181,33 s. La aceleracion
total presenta un hueco interno de 155,883 s; aceleracion lineal y orientacion
presentan huecos internos de 363,610 y 363,620 s respectivamente. Algunos flujos
se reanudan parcialmente antes del cierre; eso no equivale a continuidad.

El proceso y `RecordingService` seguian presentes en ambas condiciones bloqueadas,
con `isForeground=true`. Los cuatro cierres del escritor fueron `COMPLETED`,
sin error, descartes de cola ni pendientes (0 descartes por 1.000 muestras escritas).
**Cero descartes de cola no acredita continuidad:** ese contador no incluye
muestras que Android no entregue a los callbacks. La causa de la interrupcion
queda pendiente de diagnostico; no se atribuye todavia a una configuracion concreta.

En la captura 2 completa, la reanudacion permite medir un hueco GPS de 548,997 s
y otro de 73,995 s; giroscopio/gravedad/orientacion muestran un hueco cercano
a 421 s. Para comparar condiciones se excluye la cola posterior a los 600 s.
El analisis incluye la falta de muestras al final del intervalo: no basta con
buscar saltos entre dos muestras existentes.

## Exportacion e inspeccion

En cada captura auditada se pulso **Exportar ZIP** en la APK y se cancelo
el selector de compartir. No se enviaron archivos a otras aplicaciones ni se
subieron estas capturas al mapa general.

Se comprobaron CRC, entradas sin duplicados, SHA-256 igual en telefono y PC,
metadatos iguales al cierre, anotaciones iguales al CSV original y lectura
por el adaptador `capture-preview-2`. Los archivos locales se conservaron sin modificar.

| Captura | Bytes del ZIP | SHA-256 |
|---|---:|---|
| 1 | 7.637.134 | `9f2746953fd659ad1acedc4c597d061af1cba9917553aedd14d75137b865d217` |
| 2 | 4.575.204 | `9b78c97c6395b9d6d2617abbebf6e8de6d6c26e7ae755481a9d96d49dfa4973c` |
| 3 | 7.623.074 | `6602496851d14debfbcdc024dcf72aeac67c8d2d96640763586b61f554d50b08` |
| 4 | 3.776.912 | `c42ebe2cc4b6d9020877b33a665a3d417089de1b5f569074291b8e62e8f27d6d` |

Con el ZIP real de la captura 2, `inspect_archive` separa la trayectoria en
tres partes; ninguna une los huecos GPS. Dos consultas de posicion en el
centro de esos huecos producen `GPS_NOT_AVAILABLE`. La inspeccion conserva
`event_count=null`: este ensayo no valida un detector.

## API local, Supabase y cuentas

Supabase estaba `INACTIVE`; se reactivo el proyecto existente y se comprobo
`ACTIVE_HEALTHY`. Antes de arrancar la API, una consulta de solo lectura confirmo
seis trabajos `COMPLETED` y ninguno activo. Las mismas seis filas permanecen
tras las comprobaciones: no se crearon trabajos nuevos.

- API local en `http://127.0.0.1:8001`; `/` y `/health` devuelven 200.
- `/v1/me` y el mapa compartido sin token rechazan acceso con 401.
- Enlace USB `adb reverse tcp:8001 tcp:8001` preparado.
- TLS cliente/pooler y pooler/PostgreSQL comprobado tras la reactivacion.
- Dos cuentas reales existentes: analista y usuario. Identidad, historial,
  mapa compartido, filtro de candidatos y renovacion aprobados.
- Ocho comprobaciones entre cuentas respetan el contrato actual: analista
  consulta resultados ajenos; usuario no los consulta; ZIP original ajeno devuelve
  404 para ambos. Cada ejecucion cerro sus propias sesiones de prueba; la pasada
  final cerro dos sesiones. No se solicito cerrar otras sesiones del titular.
- Login interactivo Google completado por el titular y comprobado en la APK:
  rol Analista visible, espacio de analisis e historial disponibles; mapa con
  teselas/recorridos y 53 candidatos experimentales. La paginacion pasa de cinco
  a seis recorridos. No se subieron ni analizaron cargas nuevas; la sesion del
  titular queda abierta y la aplicacion se deja en Mapa, usando la API local.
- Railway no se desplego en este ensayo.

La comprobacion inicial de aislamiento uso una expectativa anterior a los roles.
Se corrigio el comprobador para aplicar el contrato actual; no se cambiaron los
permisos de la aplicacion ni de las cuentas.

## Pruebas automatizadas del mismo dia

| Suite | Resultado | Limite |
|---|---|---|
| Python | 188 aprobadas, 8 omitidas, 2 avisos | Pruebas PostgreSQL/PostGIS optativas omitidas; no sustituyen una restauracion real. |
| Web | 14 aprobadas | Pruebas de sesion/PKCE; no sustituyen login interactivo en telefono. |
| Android JVM | 30 aprobadas, 0 fallos/errores/omitidas | `--offline :app:testDebugUnitTest --rerun-tasks`; sin reinstalar APK. |

El wrapper Gradle no encontro su distribucion dentro de la ejecucion restringida.
Se ejecuto la distribucion 9.5.0 ya instalada, en modo offline, usando su cache
habitual. La ejecucion final y los ocho XML JUnit confirman los 30 casos.

## Evidencia privada y estado del backlog

ZIP, capturas de la propia app, CSV, metadatos, estados intermedios y comprobadores
permanecen en `.api_local/phone-review-2026-11-22/`, fuera de Git. No publicar
coordenadas, nombres de cuentas, credenciales ni datos de los recorridos originales.

Se consolidaron `results.json` y `sensor_comparison.csv` (24 filas: seis flujos
por cuatro capturas). Se restauro el nombre de recorrido original, se comprobo
que no quedara captura activa y que las 37 entradas originales de la carpeta
del telefono siguieran presentes; ahora hay 51 entradas al agregar los ensayos
y los cuatro ZIP. No se borraron los registros originales.

El diagnostico E3-12 queda ejecutado para continuidad estacionaria, con su limite
de alimentacion/ADB; consumo energetico sigue sin evaluar. No equivale a una
correccion: T-04/T-06 permanecen parciales y el recuento conserva **10/18 = 55,6 %**.

Siguiente accion: diagnosticar la entrega de sensores/GPS al bloquear, aplicar
una correccion y repetir el mismo protocolo. Despues medir autonomia sin
alimentacion y realizar la campana en movimiento; conservar esta linea base
para la comparacion antes/despues.
