# Resultado del ensayo de anotacion y exportacion

Fecha: 30/10/2026, America/Santiago. Evidencia EV-23.
Resultado: **anotacion, Deshacer, cierre, exportacion y lectura V0 aprobados**.
T-09 y E3-02 verificadas para su criterio funcional. T-07 conserva pendiente
resolver el contrato de entrega capture-preview-2 frente al V1 previsto.

## Entorno y alcance

Telefono real del titular, APK versionName 1.0/versionCode 1, conectado por USB.
Dos sesiones nuevas identificadas como ensayo, realizadas en reposo. La primera
usa la interfaz principal; la segunda comprueba tambien la burbuja flotante, cuyo
permiso ya estaba concedido. No se instalaron APK, concedieron permisos nuevos,
modificaron originales historicos ni subieron archivos al servidor.

Se conservaron instantaneas CSV antes y despues de cada accion y capturas de la
propia aplicacion. Los ZIP fueron producidos por el boton Exportar ZIP de la APK,
no reconstruidos en el computador. El selector de compartir se cancelo sin enviar
archivos a terceros. Las copias privadas permanecen en `.api_local`.

## Secuencia comprobada en ambas sesiones

| Paso | Contenido del CSV observado | Resultado |
| --- | --- | --- |
| Inicio | MONITOREO_INICIO | Una sesion nueva; sin marcas de usuario. |
| Primera marca | MONITOREO_INICIO, BACHE | Se conserva la marca original con sus campos y tiempos. |
| Segunda marca | MONITOREO_INICIO, BACHE, LOMO_DE_TORO | Dos marcas distintas en el mismo ID de sesion. |
| Deshacer | MONITOREO_INICIO, BACHE | Desaparece solo la segunda; la primera conserva todos sus campos. |
| Finalizar | MONITOREO_INICIO, BACHE, MONITOREO_FIN | Inicio/fin preservados y escritor COMPLETED. |

En la burbuja se pulso ademas Deshacer antes de registrar marcas. El CSV quedo
identico byte a byte al inicio y la pantalla mostro «No hay eventos para deshacer».
Tambien se registraron las dos marcas, se deshizo la segunda y se finalizo desde
esa burbuja. Los fallos de snapshot, colisiones y saltos de reloj cuentan ademas
con pruebas JVM existentes aprobadas nuevamente el 30/10.

## Mediciones y archivos

| Indicador | Interfaz principal | Burbuja y segundo intento GPS |
| --- | ---: | ---: |
| Duracion de sesion | 74,853 s | 223,639 s |
| Muestras inerciales escritas, suma de cinco flujos | 38.415 | 114.974 |
| Descartes de cola declarados | 0 | 0 |
| Muestras pendientes al cierre | 0 | 0 |
| Estado del escritor | COMPLETED | COMPLETED |
| Marcas de usuario conservadas al cerrar | 1 BACHE | 1 BACHE |
| Diferencia maxima epoch/elapsed de anotaciones | 1 ms | 1 ms |
| Tamano del ZIP | 957.764 bytes | 2.777.574 bytes |
| CRC del ZIP | Aprobado | Aprobado |
| SHA-256 telefono/copia PC | Coinciden | Coinciden |
| ZIP sin cambios despues de leer/exportar derivados V0 | Verificado | Verificado |
| Fijaciones GPS recibidas | 0 | 0 |

La diferencia de 1 ms describe consistencia entre relojes de estas anotaciones;
no mide latencia de reaccion humana ni error GPS. Los descartes cero en sesiones
cortas en reposo no equivalen a una mejora demostrada frente al ensayo historico
de 20 minutos: condiciones y duraciones son diferentes.

SHA-256 de originales:

- Interfaz: `f3a09da2ccf58290e4c625a80b3494720cadde44d055fba5fd4bccf7d9af1596`.
- Burbuja: `87b215a05a839f827d15e7dff34c6cba99ad59760957431190e1a233a667ba8b`.

## Lectura V0 y calidad

El TripAnalyzer y lector nativo reconocieron capture-preview-2, los cinco flujos
inerciales, GPS y anotaciones. Se comprobaron ID comun y valores epoch/elapsed
conservados en la importacion. El CSV de anotaciones dentro de cada ZIP coincide
byte a byte con su snapshot final. El ZIP conserva su hash al terminar el analisis.

En ambas sesiones GPS estaba solicitado y registrado, pero no recibio fijaciones.
Su CSV contiene cabecera sin muestras. El V0 devolvio calidad INVALID,
analysis_mode=native_inspection, detection_status=BLOCKED_INVALID y event_count=null.
Este es el bloqueo previsto por falta de datos requeridos, no una deteccion de
cero baches. Las anotaciones manuales permanecen disponibles para inspeccion.

No se declara aprobado un recorrido georreferenciado nuevo, subida integrada o
precision del detector a partir de estos ensayos. El titular solicito conservar
el hallazgo y continuar las comprobaciones funcionales, sin ampliar el diagnostico
GPS durante esta revision.

## Preservacion y trazabilidad

Se conservaron las 16 sesiones previas y se agregaron unicamente los dos ensayos.
La APK se devolvio a Inicio; se restauraron el nombre de recorrido `test` y la
preferencia original de burbuja desactivada. La sesion Google no se cerro.

Evidencias privadas:

- `.api_local/e3-annotation/`: snapshots, fotos, ZIP, derivados V0 y report.json.
- `.api_local/e3-annotation-gps/`: repeticion por burbuja, guardia sin marcas,
  snapshots, fotos, ZIP, derivados V0 y report.json.
- `.api_local/e3-annotation/audit.py`: auditoria de transiciones, relojes, CSV,
  integridad y lectura V0; no modifica las fuentes.

El indicador de implementacion pasa de 7/18 a **8/18 = 44,4 %** al cerrar T-09.
T-07 sigue parcial por el contrato V1; no se declara 50 % por haber probado
unicamente anotacion y exportacion del perfil preview.
