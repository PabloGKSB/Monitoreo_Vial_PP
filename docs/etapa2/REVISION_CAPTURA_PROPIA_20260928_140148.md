# Revision de captura propia: 28/09/2026, 14:01:48

## Fuente y metodo

Archivo: `test_20260928_140148_062_anotaciones_imu_1790636845152.zip`.
SHA-256: `be762e8966e00b0d6417adc0e0186cf1ee98fb87ab988cce2e8295623e914868`.
Tamano: 17 497 742 bytes. Ocho entradas; CRC interno sin errores.
Esquema capture-preview-2, dispositivo M2007J3SY, Android 12.

El usuario declara que mantuvo el telefono bloqueado durante la mayor parte de
la prueba, revisandolo ocasionalmente. El ZIP no registra los cambios de estado
de pantalla: no permite correlacionar exactamente bloqueo y huecos.

Revision directa de CSV con pandas/NumPy y timestamps nanosegundo int64, sin
usar el loader legado, sin modificar RAW y sin publicar coordenadas.
No se ejecuto deteccion ni evaluacion de ML.

## Resultados

Duracion entre marcas del anotador: 1202.477 s (20 min 2.477 s).
Solo existen MONITOREO_INICIO y MONITOREO_FIN; no hay marcas manuales de eventos.

| Flujo | Muestras escritas | Frecuencia efectiva (Hz) | Mayor intervalo (s) | Intervalos >100 ms |
|---|---:|---:|---:|---:|
| Acelerometro total | 121059 | 100.694 | 11.883664 | 14 |
| Giroscopio | 122795 | 102.143 | 1.992071 | 5 |
| Gravedad | 117224 | 97.509 | 38.753140 | 3 |
| Aceleracion lineal | 117202 | 97.490 | 38.928053 | 3 |
| Vector de rotacion | 123690 | 102.888 | 0.009913 | 0 |
| GPS | 1127 | 0.938 | 74.528142 | 1126 |

En GPS, >100 ms no es un umbral util para detectar perdidas: el intervalo
solicitado es 1 s. Su mediana observada es 1 s; existe un intervalo >2 s.
La frecuencia efectiva usa (N-1)/(ultimo timestamp - primero); NO certifica
continuidad. La mediana de intervalo inercial es aproximadamente 9.717 ms.

Los conteos coinciden con metadata. No hay timestamps duplicados/decrecientes
en los seis flujos. XYZ y componentes de cuaternion son finitos. La norma del
cuaternion queda entre 0.999999925 y 1.000000077; no prueba exactitud fisica.
epoch_ms_derived y seconds_elapsed concuerdan con las anclas de metadata en
todas las filas, sin discrepancias observadas.

## Perdidas y localizacion temporal

Estado final COMPLETED, error null y pending_unwritten 0: hubo cierre normal.
Sin embargo, quality_warnings contiene "Descartes por cola llena" y
queue_dropped = 2315. Hay 603097 muestras escritas entre los seis flujos.
Los descartes representan 0.3824 % de escritas + descartadas, NO el porcentaje
total de muestras perdidas por sensores, sistema operativo o GPS.

Tiempos siguientes relativos al origen monotono del servicio:

- GPS: de 830.958078 a 905.486220 s, hueco de 74.528142 s.
- Acelerometro: mayor hueco de 831.098495 a 842.982159 s; otros huecos >100 ms
  hasta 872.008902 s.
- Giroscopio: cinco huecos >100 ms entre 861.317239 y 873.026731 s.
- Gravedad: huecos 831.095995-869.849135, 873.454298-886.475642 y
  890.090524-901.216975 s.
- Aceleracion lineal: huecos 831.095995-870.024048, 873.454298-886.495077 y
  890.090524-901.236410 s.
- Vector de rotacion: sin huecos >100 ms durante toda la captura.

La zona problematica se concentra aproximadamente entre los minutos 13:51 y
15:05. No se trata de una interrupcion uniforme de todos los flujos.
ImuSessionWriter.kt confirma una cola compartida de capacidad 4096, escritura
en hilo dedicado y descarte cuando offer no puede encolar. El contador no
identifica sensor ni instante de cada descarte. Los datos no permiten decidir
cuanto corresponde a rafagas de entrega, suspension del sistema, carga de
escritura, recepcion GPS u otra causa. Aumentar la cola o agregar un wake lock
sin diagnostico no constituye una correccion verificada.

## GPS

Primera fijacion a 1.227446 s; ultima a 1201.954656 s. Precision horizontal
declarada por Android: mediana 3.7900925 m, maximo 5.931994 m. No es una medicion
de error contra una referencia externa. Coordenadas en rangos validos y ninguna
fila declarada simulada. Velocidad informada: mediana 6.95 m/s, maximo 17.09 m/s.
Epoch GPS independiente menos epoch derivado: mediana -181 ms, rango -672 a
-176 ms. Se preservan ambos relojes; no se corrigieron los datos originales.

## Conclusion y siguientes pasos

Evidencia positiva de sesion prolongada, adquisicion de seis flujos y exportacion
con cierre normal, bajo el uso mayormente bloqueado declarado por el usuario.
NO demuestra captura continua sin perdidas con pantalla apagada. Los tramos
conservados son utiles para inspeccion, pero las ventanas que cruzan huecos
deben marcarse o excluirse; no rellenar huecos largos para simular continuidad.
No hay etiquetas para validar deteccion de baches.

Antes de dar por cerrada la prueba de segundo plano:

1. Instrumentar transiciones de pantalla, tiempos de recepcion frente al timestamp
   nativo, ocupacion maxima de cola y descartes por sensor/intervalo.
2. Repetir ensayos comparables con pantalla encendida y bloqueada, documentando
   bateria, ahorro de energia, montaje y acciones del usuario.
3. Aplicar y verificar la correccion segun la causa observada, conservando RAW y
   advertencias de calidad. Los huecos de esta captura no se pueden recuperar.

Esta evidencia complementa la prueba corta del 27/09. No sustituye la correccion
pendiente de compatibilidad Android-Python descrita en REVISION_CIERRE_ETAPA2.md,
ni acredita por si sola el cierre de la etapa academica.
