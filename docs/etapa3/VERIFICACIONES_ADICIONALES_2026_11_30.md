# Verificaciones adicionales del backlog

30/11/2026, America/Santiago. Pablo autoriza continuar con pruebas para
cerrar pendientes. Sin cambios de produccion ni entrenamiento del detector.

## Recuperacion tras cierre forzado: resultado fisico

Telefono M2007J3SY, Android 12, pantalla encendida, estacionario y USB.
Captura tecnica `ENSAYO_RECUPERACION_20261130`: inicio y una marca OTRO.
Se termina exclusivamente el paquete de la app mediante `am force-stop`
mientras su RecordingService captura; no se desinstala ni borra informacion.

Al reabrir, el historial muestra el ensayo con "Requiere revision" y su
detalle "Revisar captura". Conserva una marca y no inventa MONITOREO_FIN.
Metadata RAW conserva RECORDING: falta cierre confirmado. Los cinco CSV IMU
siguen legibles, con 4126-4134 muestras. La antiguedad de su ultima muestra
respecto al intervalo monotono antes/despues de force-stop es de
0,896-1,178 segundos segun flujo. Es una cota observada de cola final no
persistida, no una garantia ante perdida de energia ni una medicion exacta
del numero de muestras descartadas.

Desde el boton real se exporta un ZIP de 508631 bytes, CRC valido, nueve
SHA-256 verificados y lectura Python aprobada. SHA-256 del ZIP:
`a90270d490ae252ab2f62d9cb964ac88314bd1c44a930b01600e57f363773224`.
GPS sin posiciones. API local: calidad INVALID, deteccion bloqueada por
INVALID_REQUIRED_DATA y event_count null; conserva el archivo para inspeccion. No se sube al mapa
ni se incorpora al entrenamiento.

Evidencia privada: `.api_local/backlog-extra-20261130`, recibos del cierre,
fuentes recuperadas, ZIP exportado, inspeccion y pantallas del historial.
Esto verifica recuperacion de CSV en flujo. Room no fue implementado:
Pablo delega la seleccion tras revisar la alternativa y la recuperacion:
se adopta CSV en flujo + ZIP y se cierra T-05 con esta desviacion expresa,
sus motivos y limitaciones. No equivale a aceptacion del profesor.

## Alcance de exportacion ya comprobado

EV-43/44 verificaron el contrato aditivo vial-capture-min-1, conservando
capture-preview-2 y los bytes RAW, incluyendo exportacion repetida identica
y nueve hashes. No introduce streams/ ni sequence_no retroactivo.
Descripcion completa: [contrato minimo](../../deploy/CONTRATO_EXPORTACION_MINIMO.md).
Pablo acepta expresamente el contrato minimo el 30/11; se cierra T-07 con
esa diferencia respecto al V1 original, sin atribuir aprobacion docente.

## Permiso denegado: resultado fisico

Se revocan ubicacion precisa/aproximada del paquete propio, se rechaza el
dialogo Android y se verifica el aviso "Sin permiso preciso". "Continuar
sin GPS" permite capturar los cinco sensores: 7821-7832 muestras por flujo,
cero posiciones GPS. Al finalizar/exportar, CRC y nueve hashes aprobados,
lector Python y API local conservan ausencia de GPS, calidad INVALID y
deteccion bloqueada con event_count null. Se restituyen ambos permisos.
Dos ensayos previos recibieron autorizacion de ubicacion antes de controlar
el dialogo; sus datos se conservan, pero no se cuentan como denegacion.

Esta comprobacion avanza T-03. La sustitucion Fused/LocationManager, GPS
apagado con fijaciones reales, tiempo de primer fix y precision de campana
siguen pendientes. T-08 se deja pendiente por solicitud de Pablo; los modelos
y montajes especificos se informaran despues.

## Continuidad con pantalla apagada: investigacion en curso

RecordingService no mantenia un PARTIAL_WAKE_LOCK. Android indica que los
sensores no-wake-up necesitan mantener el procesador despierto para entregar
eventos con pantalla apagada. Es una hipotesis fundada para los cortes de
EV-27; no se declara corregida hasta ejecutar la comparacion fisica.
Fuentes primarias: [SensorManager](https://developer.android.com/reference/android/hardware/SensorManager),
[suspension y sensores](https://source.android.com/docs/core/interaction/sensors/suspend-mode).
La autonomia desconectada requiere una medicion separada.

Correccion local: permiso normal WAKE_LOCK y lease PARTIAL_WAKE_LOCK de
120 segundos renovada cada 30 durante la captura; no enciende la pantalla
ni cambia las optimizaciones globales de bateria. Se libera al finalizar,
fallar o destruir el servicio; si la proteccion expira, la captura no sigue
afirmando continuidad silenciosamente. Metadata registra politica/tiempos y
si cada sensor es wake-up. Los cinco del telefono probado son no-wake-up.
Build/lint aprobados, 41 pruebas JVM (cuatro nuevas de renovacion, expiracion,
adquisicion fallida y destruccion antes de inicializar). Lint: cero errores,
39 avisos. APK instalada mediante install -r, mismo certificado.

Resultado: **no aprobado**. Las observaciones llegan a 601,08 s de pantalla
apagada comprobada. Pese a servicio foreground y wake lock activos, los
conteos de acelerometro/giroscopio/gravedad/orientacion se estancan entre las
observaciones de 182,30 y 274,68 s; despues se reanudan parcialmente. En la
ultima observacion hay unos 38539-40301 registros por flujo, frente a los
aproximadamente 61700 esperados en 600 s a la frecuencia medida. El lock
parcial solo no corrige la continuidad. No se atribuye aun una causa definitiva
a MIUI ni se cambiaron ajustes globales de bateria. El modo activo de sensores,
servicio foreground y appop WAKE_LOCK permitido quedaron documentados.

Se solicito desbloqueo para cerrar y revisar la configuracion particular de
la app; la continuacion recibio despues dos capturas viales nuevas con
pantalla encendida y ADB ya sin dispositivo. No se pudo comprobar por ADB el
cierre del ensayo ni terminar la auditoria de sus archivos o de los ajustes
del telefono. No se reclama recuperacion fisica ni restauracion final nuevas.
T-04/T-06 siguen parciales; se conserva el resultado fallido y la correccion
local como trabajo pendiente de aceptacion, no como solucion validada.
