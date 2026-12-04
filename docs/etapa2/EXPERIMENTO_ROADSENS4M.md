# RoadSens-4M: ventanas, baseline y transferencia exploratoria

Fecha local: 28/09/2026. Ejecucion UTC: 20260929T002303341381Z.
Estado: implementado y ejecutado; no integrado como detector del V0.

## Objetivo y protocolo

Comparar un umbral de aceleracion con Random Forest en datos externos, manteniendo
la campana propia fuera del entrenamiento. La unidad es una ventana temporal,
no un defecto fisico ni una deteccion en un recorrido continuo.

- Ventanas de 1.5 s, grilla fija por archivo, sin solapamiento.
- Positivas: todas las filas de la ventana llevan Pothole.
- Negativas: archivos de Normal Road, segun declaracion de los autores.
- Bump, vacios, etiquetas mezcladas y ventanas no finitas se excluyen.
- Cobertura minima 80 %, maximo intervalo 100 ms, al menos 5 muestras por ventana.
- Se conservan estados de exclusion, limites de ventana, bloques y hashes.
- 36 features: 12 estadisticas de magnitud para aceleracion lineal, total y
  giroscopio. Se reutiliza summarize_signal del piloto propio. No se usan ejes
  individuales, velocidad, GPS, clima, identificadores ni anotaciones como entrada.
- Cinco folds por archivo; cada sesion permanece completa en train o test.
  Distribucion reproducible por presencia de clase, semilla 42, con una sesion
  normal en cada fold. Esto NO demuestra independencia por corredor geografico.
- Umbral de maximo de magnitud lineal: ajustado para F1 BACHE solo en train,
  conservando el baseline del piloto. No se cambio el objetivo tras ver test.
- Random Forest: 200 arboles, min_samples_leaf=2, class_weight=balanced,
  semilla 42 y decision 0.5. Sin busqueda de hiperparametros ni seleccion de
  features con datos de test. No se imputan ventanas rechazadas.
- Modelo final de transferencia entrenado solo con las ventanas externas;
  campana propia evaluada con retraso fijo de 2.5 s, configuracion ya documentada.

## Auditoria

El paquete original conserva su SHA-256:
`eaf1ce3fa442c9bbeb107ecafa36e47181ff8ccf479c38046dd24090c813abd5`.
Se preserva su licencia CC BY 4.0 y referencia a Figshare version 3:
https://figshare.com/articles/dataset/RoadSens-4M_Dataset/30341143/3

Hallazgo adicional: 47.csv es una copia byte a byte de 46.csv. Se conserva
46.csv y se excluye 47.csv antes de crear ventanas. En esta tarea ambos solo
aportaban etiquetas excluidas, pero el control evita reutilizacion accidental.
99.csv es un resumen agregado, no una serie temporal. No se usa para entrenar.
La primera ejecucion se detuvo al encontrar la copia, antes de entrenar; su
carpeta parcial se conserva y no debe confundirse con un experimento completo.

Tras excluir copia y resumen se auditaron 100 series. Se aceptaron 915 ventanas
procedentes de 55 archivos: 624 BACHE de 50 archivos y 291 NORMAL de 5 archivos.

| Estado de ventana | Cantidad |
|---|---:|
| Aceptada | 915 |
| Etiqueta desconocida o Bump | 2522 |
| Mezcla de etiquetas | 610 |
| Valores no finitos | 1 |

Hay 149 bloques Pothole; 42 no aportan ninguna ventana aceptada bajo la grilla
y reglas elegidas. El benchmark favorece segmentos suficientemente largos y
homogeneos: no mide sensibilidad sobre todos los eventos originales. Las colas
de archivo menores a una ventana se registran en segundos en la auditoria.

La auditoria comprueba estructura, etiquetas, continuidad y contenido duplicado;
NO confirma mediante video que las etiquetas describan correctamente cada evento.

## Resultados externos

Metricas agrupando predicciones fuera del entrenamiento de los cinco folds,
no promedio aritmetico de F1 por fold:

| Modelo | Precision BACHE | Recall BACHE | F1 BACHE | F1 NORMAL | F1 macro |
|---|---:|---:|---:|---:|---:|
| Umbral | 0.682 | 0.998 | 0.810 | 0.000 | 0.405 |
| Random Forest | 0.793 | 0.853 | 0.822 | 0.568 | 0.695 |

El umbral clasifica casi todo como BACHE; su F1 BACHE alto no demuestra utilidad.
Random Forest mejora el equilibrio, pero mantiene 139 falsos positivos de 291
negativas y omite 92 de 624 positivas. F1 BACHE por fold varia de 0.697 a 0.918.
No se interpreta un fold favorable como rendimiento generalizable.

## Transferencia a los tres recorridos propios

Se reconstruyeron 156 ventanas: 39 BACHE y 117 NORMAL candidatas. Ninguna se
uso para entrenar o ajustar umbrales en este experimento. Monte Oscuro y Las
Mariposas se reportan juntas como corredor; Prieto Norte por separado.

| Modelo | TP | FP | FN | TN | Precision BACHE | Recall BACHE | F1 BACHE |
|---|---:|---:|---:|---:|---:|---:|---:|
| Umbral | 39 | 117 | 0 | 0 | 0.250 | 1.000 | 0.400 |
| Random Forest | 38 | 89 | 1 | 28 | 0.299 | 0.974 | 0.458 |

FP/TN se calculan contra etiquetas NORMAL candidatas, no contra inspeccion
independiente del pavimento. Son metricas de ventanas asistidas por anotaciones,
no FP/km ni deteccion continua.

La transferencia directa no es satisfactoria para sustituir al detector actual.
Hay diferencias de dispositivo, vehiculo, montaje, distribucion de eventos y
preprocesamiento: externo combinado a 100 Hz y local en muestras nativas. No se
ha aislado cual causa explica el deterioro. Los normales externos provienen de
solo cinco archivos, con posible sesgo de sesion. La separacion por archivo y
deduplicacion exacta no descartan duplicados parciales o defectos compartidos.

## Artefactos y reproduccion

Codigo: [roadsens.py](../../src/pilot/roadsens.py).
Pruebas: [test_roadsens.py](../../tests/test_roadsens.py).
Informe ejecutado: [INFORME.md](../../outputs/reports/roadsens4m/20260929T002303341381Z/INFORME.md).
La carpeta de ejecucion contiene protocol.json, provenance.json, session_audit.json,
window_audit.csv, label_blocks.csv, external_windows.csv, external_fold_metrics.csv,
external_predictions.csv, external_pooled_metrics.json, local_windows.csv,
local_annotation_review.csv, transfer_metrics.csv y transfer_predictions.csv.
Predicciones incluyen resultado TP/FP/FN/TN e intervalos para revision.

```powershell
.\.venv\Scripts\python.exe -m src.pilot.roadsens --zip "C:\Users\GOMEPAB\Downloads\Combined CSV with GIS and Weather Data.zip" --local-input-dir "C:\Users\GOMEPAB\Downloads"
.\.venv\Scripts\python.exe run_tests.py
```

Requiere dependencias piloto existentes y tar con soporte RAR (disponible en este
Windows). Se crean carpetas nuevas UTC; no se sobrescriben RAW ni ejecuciones.
Los outputs estan ignorados por Git: este resumen conserva resultados y protocolo,
pero el paquete de entrega debe incluir tambien los artefactos reproducibles.

Verificacion: 38 tests aprobados. Dos ejecuciones completas produjeron features,
particiones y metricas identicas; se comprobaron hashes de codigo y separacion
de sesiones. La segunda agrega intervalos y outcomes a las tablas de prediccion.

## Decision

Conservar Random Forest como candidato experimental y RoadSens-4M como referencia
externa. No activar este modelo en app.py ni en la APK. Antes de proponer una
combinacion de datasets, revisar falsos positivos, confirmar normales y semantica
de etiquetas, y fijar un protocolo de compatibilidad de senales. Una campana
reservada futura es necesaria para una evaluacion final no influida por los
resultados ya observados. No se garantiza mejora por agregar mas filas externas.
