# Adaptador nativo V0: inspeccion de trayecto

Implementado el 28/09/2026. Alcance: importar capture-preview-2 en el V0 para
inspeccionar GPS, calidad y anotaciones; no validar deteccion automatica nativa.

## Contrato aplicado

- metadata.json selecciona un adaptador explicito; versiones desconocidas se
  rechazan, sin interpretar silenciosamente el archivo como Sensor Logger.
- Timestamps nativos se leen como enteros. Se verifican seconds_elapsed y
  epoch_ms_derived contra el origen; timestamp UTC conserva precision nanosegundo
  mediante origen epoch + diferencia monotona. location_epoch_ms se conserva.
- linear_acceleration.csv ocupa la entrada canonica accelerometer del V0;
  accelerometer.csv se conserva por separado como total_acceleration. Si falta
  la lineal, se conserva la total con advertencia. No se ejecuta filtrado nativo.
- speed_mps y horizontal_accuracy_m se mapean a las columnas del V0, conservando
  originales y valores opcionales ausentes.
- Anotaciones usan el archivo declarado en metadata, conservan texto original,
  epoch UTC y un tiempo relativo al origen IMU calculado desde el origen monotono
  del anotador. No se desplazan retrospectivamente las marcas de 2-3 segundos.
- Timestamps de sensores no crecientes, relojes incoherentes y columnas
  obligatorias invalidas se rechazan sin ordenar ni deduplicar silenciosamente.
- Descartes y avisos de captura se muestran en la interfaz y exportan al informe.

## Mapa y limites

Intervalos GPS mayores de 2 s separan la trayectoria y no suman distancia entre
extremos. Este es un umbral conservador de visualizacion, no una regla validada
de calidad cientifica. Tambien se aplica a la trayectoria GPS de archivos legacy.
Se marcan inicio y fin GPS; no se inventa el camino durante un corte.

Para el formato nativo no se generan eventos automaticos ni segmentos de estado
vial. El resumen lleva analysis_mode=native_inspection y la interfaz muestra
"No evaluadas", no una conclusion de cero baches. Las anotaciones se muestran
en Eventos como referencias manuales, separadas de detecciones.

## Verificacion

- 28 pruebas Python aprobadas: 22 anteriores y 6 casos nuevos.
- Fixtures sinteticos: version desconocida, relojes incorrectos, tiempo no
  creciente, falta de manifest, sensores separados, anotacion OTRO, GPS opcional,
  distancia sin puente y dos polilineas en el HTML.
- AppTest de Streamlit con el ZIP real: sin excepciones ni errores visibles.
- ZIP test_20260928_140148_062: 1202.477 s, 1127 posiciones, dos tramos,
  distancia GPS observada 7.494463 km, velocidad media de fijaciones 23.677778 km/h.
  No es la distancia total real ni una media temporal corregida por el hueco.
- Mapa: outputs/maps/test_20260928_140148_062.html.
- Copia de entrada en data/raw, ignorada por Git; original de Downloads intacto.

Esto resuelve la lectura y visualizacion del perfil nativo, no cierra HU07 ni
el contrato V1 completo. Pendientes: procesamiento por bloques continuos,
validacion de deteccion/segmentacion nativa, captura Android sin perdidas,
ensayo integrado de anotacion manual real y aceptacion del contrato.
La revision de cierre anterior conserva valor historico; R-01 queda resuelto
para inspeccion, no para analisis automatico integral.
