# T-12 · Matching uno a uno entre detecciones y referencias

Estado: verificada el 14/11/2026 (EV-24): 17 pruebas en verde, suite completa 164 aprobadas/8 omitidas y tabla de la sección 4 reproducida. Pendiente de commit.
Archivos nuevos (no modifican nada existente): `src/matching.py`, `tests/test_matching.py`, `scripts/evaluate_matching.py`.

## 1. Qué resuelve
`annotations.compare_annotations` asigna cada marca al evento más cercano por distancia absoluta en el tiempo. No es uno a uno (un evento puede absorber varias marcas) y no distingue el orden: las marcas manuales se hacen **después** del impacto, con un desfase mediano de unos 2,5 s.

## 2. Regla de emparejamiento
Para cada par (referencia, detección) se define:

```
lag = tiempo de la referencia − tiempo de la detección      (en segundos)
```

- Un par es **válido** si `min_lag_s ≤ lag ≤ max_lag_s` (por defecto 1,0 a 4,5 s).
- Cada referencia y cada detección se usa **a lo sumo una vez**.
- Entre todas las asignaciones válidas se elige la que tiene **más pares** y, a igual número de pares, la de menor costo total, donde el costo de un par es `|lag − expected_lag_s|` (por defecto 2,5 s). Se resuelve con el algoritmo húngaro (`scipy.optimize.linear_sum_assignment`).
- Referencias sin detección: `NO_DETECTION`. Detecciones sin referencia: `UNREFERENCED` (no «falso positivo»: pueden ser baches reales que nadie marcó). Etiquetas excluidas (por ejemplo giros): `EXCLUDED`.

Los parámetros por defecto salen del análisis exploratorio de las marcas de Monte Oscuro y Las Mariposas (desfase mediano 2,5 s; percentiles 10 y 90: 1,4 y 4,8 s). Son experimentales: hay que reestimarlos con el recorrido reservado y no ajustarlos mirando esa prueba.

## 3. Métricas
Con `R` = referencias evaluadas, `D` = detecciones, `M` = pares emparejados y `km` = largo del recorrido:

```
recall                 = M / R        de las marcas, cuántas tienen detección
precisión mínima       = M / D        cota inferior: lo no marcado puede ser real
alertas por km         = D / km
sin referencia por km  = (D − M) / km
fp_por_km              = (D − M) / km    solo si se declara la referencia completa
```

El intervalo de confianza de 95 % del recall usa el método de Wilson. Con `k` = M, `n` = R, `p = k/n` y `z` = 1,96:

```
centro = (p + z² / 2n) / (1 + z² / n)
mitad  = z · √( p(1−p)/n + z² / 4n² ) / (1 + z² / n)
intervalo = [centro − mitad, centro + mitad]
```

Se prefiere a `p ± z·√(p(1−p)/n)` porque se comporta bien con pocas referencias.

## 4. Resultado con el V0 actual (umbral 3,5, parámetros por defecto)
Referencias evaluadas: BACHE y CAMINO_MALO (46). Marcas de giro y otras, excluidas.

| Recorrido | Referencias | Detecciones | Emparejadas | Recall (IC 95 %) | Precisión mínima | Alertas/km | Desfase mediano |
|---|---:|---:|---:|---|---:|---:|---:|
| Monte Oscuro | 28 | 21 | 12 | 42,9 % (26,5 a 60,9) | 57,1 % | 3,07 | 2,39 s |
| Las Mariposas | 18 | 16 | 7 | 38,9 % (20,3 a 61,4) | 43,8 % | 2,34 | 2,29 s |
| **Total** | **46** | **37** | **19** | **41,3 % (28,3 a 55,7)** | **51,4 %** | **2,70** | **2,36 s** |

Lectura: con el umbral actual el V0 es conservador (2,7 alertas por km) y encuentra cuatro de cada diez marcas. Subir el recall exige bajar el umbral o cambiar la señal, y ese compromiso es lo que debe medir el estudio de sensibilidad (T-11).

## 5. Límites
- 46 referencias de un solo corredor (dos pasadas en sentidos opuestos). Los intervalos son anchos.
- La referencia no está revisada sobre toda la ruta: «sin referencia» no equivale a falso positivo.
- Solo se cuentan las ventanas elegibles del V0 (con cobertura GPS); una marca fuera de esas ventanas aparece como `NO_DETECTION` aunque haya habido impacto.
- Las marcas son retrospectivas. Si cambia el protocolo de marcado, reestimar `min_lag_s`, `max_lag_s` y `expected_lag_s`.
- No es una validación científica: son datos de exploración y los parámetros se miraron sobre ellos.

## 6. Cómo ejecutar
```
.\.venv\Scripts\python.exe -m pytest tests\test_matching.py -q
.\.venv\Scripts\python.exe scripts\evaluate_matching.py ^
  Data\processed\uploads\Monte_Oscuro-2026-09-25_21-48-30_b3ce50ea6d8d.zip ^
  Data\processed\uploads\Las_Mariposas-2026-09-25_22-01-43_586cc51efd71.zip ^
  --annotations outputs\reports\campana_2026_09_25\20260926T141000184380Z\annotations.csv ^
  --output-dir outputs\reports\matching
```
El script escribe `metricas_por_evento.csv`, `pares_coincidentes.csv`, las tablas por recorrido y `parametros.json`.

## 7. Texto sugerido para el backlog (después de correr las pruebas)
- **T-12:** cumple el criterio operativo si las pruebas pasan en tu entorno (duplicados, eventos cercanos, ausencia de coincidencia, entradas inválidas y optimalidad comparada con fuerza bruta). Marcar V con la evidencia: este documento, `tests/test_matching.py` y los CSV de resultados.
- **HU-23 y HU-24:** siguen parciales. Las métricas por evento sobre un recorrido reservado y revisado, y el cálculo de FP/km con referencia completa, quedan para la campaña.
- **E3-16:** parcial. El código está; falta aplicarlo al recorrido reservado.
