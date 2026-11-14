# T-11 · Estudio de sensibilidad del detector V0

Estado: protocolo declarado el 14/11/2026, **antes** de ejecutar el barrido. Los resultados se agregan en la sección 7 sin modificar las secciones 1 a 6. Una sola aclaración técnica posterior a la primera ejecución, sin cambiar la rejilla ni la regla: los ZIP de exploración traen aceleración lineal (sin gravedad), así que la dirección vertical se toma del sensor de gravedad del teléfono (`Gravity.csv`), igual que en el análisis exploratorio previo. Si un archivo no trae ni sensor de gravedad ni gravedad en el acelerómetro, el análisis vertical se rechaza en vez de usar la magnitud.

Archivos: `src/sensitivity.py` (barrido y regla), `src/sensitivity_plot.py` (gráfico SVG), `scripts/sensitivity_sweep.py` (ejecución), `tests/test_sensitivity.py` (13 pruebas), opción `signal_component` en `src/config.py` y `src/preprocessing.py`.

Cómo ejecutar:
```
.\.venv\Scripts\python.exe scripts\sensitivity_sweep.py ^
  Data\processed\uploads\Monte_Oscuro-2026-09-25_21-48-30_b3ce50ea6d8d.zip ^
  Data\processed\uploads\Las_Mariposas-2026-09-25_22-01-43_586cc51efd71.zip ^
  --annotations outputs\reports\campana_2026_09_25\20260926T141000184380Z\annotations.csv ^
  --output-dir outputs\reports\sensibilidad --freeze configs\v0_candidata_2026-11-14.json
```
`--freeze` se niega a sobrescribir un archivo existente.

## 1. Pregunta
Con los parámetros actuales (umbral 3,5, ventana 0,5 s, magnitud total) el V0 encuentra 19 de 46 marcas (recall 41,3 %) con 2,70 alertas por km (T-12, EV-24). ¿Cuánto recall se gana al cambiar el umbral, el largo de la ventana o la señal, y cuántas alertas por km cuesta?

## 2. Datos
- **Exploración (se usan aquí):** Monte Oscuro y Las Mariposas del 25/09/2026, 46 marcas BACHE y CAMINO_MALO, 13,68 km en total. Son los mismos datos con que se fijaron el desfase de las marcas y los parámetros del matching.
- **Recorrido reservado (no se usa aquí):** la campaña de la semana del 16/11. No se mira hasta congelar la configuración (sección 6).
- Las marcas son retrospectivas (≈2,5 s después del impacto) y la referencia no está revisada sobre toda la ruta: una detección sin marca es «sin referencia», no un falso positivo.

## 3. Rejilla de configuraciones
| Factor | Valores | Qué significa |
|---|---|---|
| Umbral `u` | 2,50 a 6,00 cada 0,25 (15 valores) | Puntaje mínimo de una ventana para considerarla anómala. |
| Ventana `w` | 0,25 / 0,50 / 1,00 s | Duración de cada trozo de señal sobre el que se calculan las características (traslape fijo 50 %). |
| Señal `s` | magnitud total / componente vertical | Ver abajo. |

Total: 15 × 3 × 2 = **90 configuraciones**. El resto de los parámetros queda fijo en los valores de `AnalysisConfig` (fusión de eventos 1,0 s, pesos del puntaje, filtros). El matching usa siempre la ventana de desfase 1,0 a 4,5 s con desfase esperado 2,5 s (T-12).

**Señales.** Con `ax, ay, az` = aceleración dinámica en los tres ejes del teléfono (ya restada la gravedad) y `g` = gravedad estimada con un filtro pasa bajos:

```
magnitud total     m(t) = raíz( ax² + ay² + az² )
dirección vertical gh(t) = g(t) / |g(t)|                    vector unitario hacia abajo
componente vertical v(t) = | ax·ghx + ay·ghy + az·ghz |      cuánto de la aceleración va arriba-abajo
```

- `m(t)` mezcla vibración vertical con frenadas, curvas y movimiento del soporte.
- `v(t)` conserva solo la parte vertical, que es la que produce un bache. Es la misma definición del análisis exploratorio previo (`analisis_transferencia_roadsens.md`). Se implementa como opción `signal_component="vertical"` de `AnalysisConfig`; el valor por defecto sigue siendo `"magnitude"`, así que el V0 en uso no cambia.

**Puntaje de una ventana** (sin cambios): para cada característica `f` de la ventana (pico, RMS, desviación, jerk máximo y energía), `z_f = (log(1+f) − mediana) / (1,4826 · MAD)`, recortado a [0, 20], donde la mediana y la MAD (mediana de las distancias a la mediana) se calculan sobre todas las ventanas del recorrido. El puntaje es el promedio ponderado de los `z_f`; una ventana es anómala si `puntaje ≥ u`, y las ventanas anómalas a menos de 1 s se funden en un evento.

## 4. Métricas por configuración
Con `R` = marcas evaluadas (46), `D` = detecciones, `M` = pares emparejados uno a uno y `km` = largo recorrido:

```
recall      = M / R              de las marcas, cuántas tienen detección
alertas/km  = D / km             cuántas alertas ve el usuario por kilómetro
sin ref./km = (D − M) / km       alertas que no coinciden con ninguna marca
```

El intervalo de 95 % del recall es el de Wilson (definido en `T12_MATCHING.md`). Se informa el total de ambos recorridos (sumando conteos y kilómetros) y cada recorrido por separado.

## 5. Regla de decisión (declarada antes de ver resultados)
1. **Presupuesto de alertas:** solo se consideran configuraciones con `alertas/km ≤ 5,0` en el total. Motivo: la densidad de marcas es 46 / 13,68 = 3,36 por km; 5 alertas por km (una cada 200 m) es aproximadamente 1,5 veces esa densidad y mantiene el mapa revisable a mano. Se informa también qué se habría elegido con presupuestos de 4,0 y 6,0, para mostrar cuánto depende la elección de este número.
2. **Criterio principal:** entre las que cumplen el presupuesto, la de **mayor recall** total.
3. **Desempate** (diferencia de recall de a lo sumo una marca, 1/46): menos alertas/km; luego la que cambia menos factores respecto del V0 (magnitud, 0,5 s); luego el umbral más alto.
4. **Consistencia:** la configuración elegida no puede tener, en ninguno de los dos recorridos, menos pares que el V0 actual en ese recorrido. Si falla, se pasa a la siguiente del orden anterior.
5. **Mínimo para cambiar:** si la mejor configuración no supera al V0 actual en al menos **3 marcas** (≈6,5 puntos de recall), se congela el V0 actual sin cambios. Con 46 marcas, diferencias menores están dentro del ruido.

Control adicional, solo descriptivo: aplicar la misma regla usando un recorrido y mirar el resultado de esa elección en el otro (en ambos sentidos). Sirve para ver si la elección depende de un recorrido en particular; con 28 y 18 marcas no es una validación.

## 6. Congelamiento
La configuración elegida se guarda en `configs/v0_candidata_2026-11-14.json` con fecha, la rejilla, la regla, el hash SHA-256 de cada ZIP y de las marcas usadas, y la declaración de que se eligió con datos de exploración. Ese archivo no se modifica después de abrir los datos de la campaña; si hubiera que cambiarlo, se crea uno nuevo con fecha y motivo.

## 7. Resultados (ejecutado el 14/11/2026)
Las 90 configuraciones se evaluaron en ambos recorridos; ninguna quedó sin evaluar. La configuración base del barrido reproduce exactamente la tabla de T-12 (46 / 37 / 19), lo que comprueba que el barrido y el V0 dan los mismos eventos.

**Decisión según la regla de la sección 5:** cambiar a **componente vertical, ventana 0,5 s, umbral 3,25**. Ganancia: 11 marcas sobre el V0 actual (mínimo exigido: 3). Ninguna configuración se descartó por la regla de consistencia. Congelada en `configs/v0_candidata_2026-11-14.json`.

| Configuración | Recorrido | Marcas | Detecciones | Emparejadas | Recall (IC 95 %) | Alertas/km | Sin ref./km |
|---|---|---:|---:|---:|---|---:|---:|
| V0 actual (magnitud, 0,5 s, 3,5) | Monte Oscuro | 28 | 21 | 12 | 42,9 % (26,5 a 60,9) | 3,07 | 1,32 |
| | Las Mariposas | 18 | 16 | 7 | 38,9 % (20,3 a 61,4) | 2,34 | 1,32 |
| | **Total** | **46** | **37** | **19** | **41,3 % (28,3 a 55,7)** | **2,70** | **1,32** |
| Elegida (vertical, 0,5 s, 3,25) | Monte Oscuro | 28 | 31 | 16 | 57,1 % (39,1 a 73,5) | 4,53 | 2,19 |
| | Las Mariposas | 18 | 31 | 14 | 77,8 % (54,8 a 91,0) | 4,53 | 2,49 |
| | **Total** | **46** | **62** | **30** | **65,2 % (50,8 a 77,3)** | **4,53** | **2,34** |

Tabla completa: `outputs/reports/sensibilidad/barrido_total.csv` (total) y `barrido_por_recorrido.csv`. Gráfico: `recall_vs_alertas.svg`.

**De dónde sale la ganancia.** Las 11 marcas no se deben solo a la señal vertical: parte es moverse por la curva aceptando más alertas (de 2,70 a 4,53 por km).
- Con magnitud total y el mismo presupuesto (≤ 4,53 alertas/km) lo mejor es 26 marcas (ventana 1,0 s, umbral 2,5): **+7 por bajar el umbral**.
- La componente vertical llega a 30 con ese mismo presupuesto: **+4 por la señal**. En el gráfico, la curva vertical queda por encima de la de magnitud en casi todo el rango, sobre todo con ventanas de 0,25 y 0,5 s; con 1,0 s las curvas casi coinciden.
- Con presupuestos menores la ventaja vertical se reduce: alrededor de 2,6 alertas/km ambas señales encuentran unas 19 marcas.

**Dependencia del presupuesto.** Con 4,0 alertas/km la regla elegiría vertical 0,5 s con umbral 3,5 (27 marcas); con 6,0, vertical 0,5 s con umbral 3,0 (36 marcas). La señal y la ventana se mantienen; solo se mueve el umbral.

**Control cruzado (descriptivo).** Eligiendo solo con Monte Oscuro se obtiene la misma configuración; aplicada en Las Mariposas da 14 de 18 (V0: 7). Eligiendo solo con Las Mariposas se obtiene vertical, 1,0 s, umbral 3,0; aplicada en Monte Oscuro da 15 de 28 (V0: 12) con 4,24 alertas/km. En ambos sentidos la señal vertical mejora al V0 en el otro recorrido; la ventana elegida no es estable.

**Lectura.**
- Los intervalos del V0 (28,3 a 55,7 %) y de la elegida (50,8 a 77,3 %) se solapan poco, pero el recall de la elegida está sesgado hacia arriba porque se eligió y midió con los mismos datos. Es una configuración candidata, no un resultado validado.
- El costo es real: las detecciones sin marca pasan de 1,32 a 2,34 por km. Si son baches no marcados o falsas alarmas solo se sabrá con la referencia completa de la campaña.
- El recall no siempre baja al subir el umbral (por ejemplo vertical 0,25 s: 39 marcas con 2,50 y 40 con 2,75), porque al cambiar el umbral cambian también los eventos que se funden y su instante de pico. Es otro motivo para no ajustar fino el umbral con 46 marcas.
- Lo que se debe confirmar en la campaña: recall y alertas/km de la configuración congelada en el recorrido reservado, comparados con el V0 actual sobre los mismos datos.

## 8. Límites
- 46 marcas de un solo corredor, dos pasadas en sentidos opuestos (cada sentido ve un carril distinto). Los intervalos son anchos y varias configuraciones serán estadísticamente indistinguibles.
- La regla elige sobre los mismos datos con que se mide: el recall de la configuración elegida está sesgado hacia arriba. Su valor real se conocerá solo con el recorrido reservado.
- La velocidad del vehículo cambia la amplitud de la vibración y no se controla aquí.
- «Sin referencia» no es falso positivo; el FP/km requiere la referencia completa de la campaña.
