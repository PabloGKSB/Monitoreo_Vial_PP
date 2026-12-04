# Cierre sin telefono — 02/12/2026

## Corte previo a autorizacion: resultado y alcance

Se congela el entrenamiento y se mantiene el modelo publicado activo por
defecto. Este incremento prepara T-17 y evidencia de Etapa4; no aplica DDL ni
publica otra version. T-08 sigue pendiente por indicacion del titular.
El recuento original sigue13/18: T-03 N; T-04/T-06/T-08/T-17 P.

## EV-61: respaldo, restauracion y migracion preparada

- Snapshot PostgreSQL/Auth/roles sin passwords y ocho originales, mismo
  snapshot exportado para pg_dump y tablas. Cero trabajos pendientes al corte.
- Cifrado age con clave conservada fuera del PC, destino privado existente
  en Google Drive. Tres partes descargadas, hashes individuales y archivo
  cifrado reconstruido coincidentes. Clave no transferida; backup previo conservado.
- Aplicacion real restaurada en PostgreSQL17.12 descartable local: ocho
  trabajos, ocho originales, IDs/estados/resultados y hashes conservados.
  No restaura el servicio Supabase Auth; no verifica PostGIS completo en este ensayo.
- Se encontro un grupo de dos trabajos COMPLETED con mismo propietario/hash.
  Revision0003 preparada conserva ambos, elige el mas antiguo para reintentos
  mediante `replay_canonical`, sin cambiar estados, resultados, permisos o RAW.
- Store/indices/migracion probados en SQLite y PostgreSQL descartable. Se
  comprueba denegacion de UPDATE del indicador con los permisos equivalentes
  del backend, sin necesitar nuevos grants. La migracion exige cola vacia.
- API loopback con proceso terminado abruptamente despues de202: mismo trabajo
  completa tras reinicio, original intacto y reenvio200 sin segundo trabajo.
- Suite Python228 aprobadas/8 omitidas por requisitos externos; web19, lint y
  build aprobados. No se compilo de nuevo Android porque no se modifica su fuente.

Artefactos privados: `.api_local/closure-20261202/backup-location.private.json`,
`drive-backup-receipt.private.json`, `real-backup-restore.private.json`,
`postgres-verification.private.json`, `python-tests.xml` y
`.api_local/backlog-20261130/durable-765926e812/report.json`.
No publicar estos respaldos, trayectorias, credenciales o datos de cuentas.

## EV-62: rendimiento y cobertura

Seis ZIP reales, seis trabajos COMPLETED y seis reenvios200 del mismo trabajo,
en API HTTP loopback con SQLite descartable y JWT sintetico. Un trabajador,
limites originales64MiB comprimidos/256MiB descomprimidos, sin modificarlos.
Tiempo carga->COMPLETED observado:2,93–15,89s, mediana4,48s. Pico acumulado
de working set del CPython servidor:397,8MiB; se excluye el lanzador Windows.
Sondeo0,2s y seis casos seriales: no acreditan p95/SLA, concurrencia, red movil
ni memoria/tiempo de procesamiento en Railway. Entorno exacto y hashes en
`.api_local/closure-20261202/performance.private.json`.

Diez GET publicos de health en Railway:200 y modelo activo; mediana caliente
0,68s. Sin JWT jobs/map401, secretos y pesos404. No hubo cargas/escrituras
productivas. Metricas de recursos del conector Railway no disponibles;
no se atribuye la memoria local a la nube.

Comparacion finita, sin reentrenar ni buscar nuevos umbrales: V0 publicado
(magnitud3,5) frente a candidata ya congelada14/11 (vertical3,25).
Emparejamiento temporal uno-a-uno posterior a propuestas independientes,
sin seleccionar por clase o acierto. Mismos modelos fuera de grupo y67
referencias revisadas retenidas en el denominador.

| Medida | V0 publicado | Candidata congelada |
|---|---:|---:|
| Candidatos localizados, seis capturas offline | 64 | 136 |
| Referencias asociadas /67 | 16 | 26 |
| Referencias sin candidato /67 | 51 | 41 |
| Aciertos clasificados, dejando dia fuera | 13/16 | 21/26 |
| Aciertos /67 referencias, dejando dia fuera | 13/67 | 21/67 |
| Referencias nativas asociadas /37 | 2 | 5 |

La candidata mejora cobertura pero duplica propuestas; no se conocen falsos
positivos de propuestas no anotadas. Solo cinco referencias nativas cubiertas
no permiten declarar solucion. Las tres capturas legadas se analizan offline
con su convencion de entrenamiento; no prueban soporte productivo de ese perfil.
Las capturas ya se inspeccionaron repetidamente: no queda holdout independiente.
No se cambia V0/umbral3,5, modelo ni datos productivos por esta comparacion.
Resultado/protocolo/hashes en `.api_local/closure-20261202/coverage-frozen/`;
baseline en `.api_local/candidate-alignment-20261202/`.

## Siguiente cierre

Preparar paquete exacto y procedimiento de migracion/rollback, revisar y
autorizar publicacion por separado: la autorizacion anterior excluia0003.
Despues comprobar idempotencia, originales, permisos y reinicio en Railway.
Cuando se conecte el telefono: instalar APK ya compilada, comprobar carga y
predicciones reales; seguir con GPS/continuidad/autonomia. No hace falta
otra campana para entrenar. Vehiculo y montaje se completan cuando los aporte
el titular, sin inventarlos. Informe final conserva las brechas cientificas.


## Actualizacion con telefono y autorizacion (EV-63/64)

El titular autoriza aplicar/publicar y comprobar la APK. Se aplica0003 en
mantenimiento con firmas de las cuatro tablas intactas y politicas iguales;
replay_canonical=false solo para el segundo duplicado historico. Publicacion
`af952505-b23f-41a1-866a-47412bd9275f`, modelo activo y pesos identicos.
Dos ZIP nativos reales202 -> COMPLETED; predicciones10 y0 respectivamente.
Google analista real en APK confirmado y observado. Replay del primero desde
APK/4G: HTTP200, total10 sin cambio. Reinicio controlado con cola vacia conserva
IDs, resultados y SHA de ambos originales; otra cuenta404 en cinco privados y
403 al intentar refresco, mapa compartido200. No reanalisis masivo ni datos
sinteticos de producto. CierreT-17 para ese alcance; corte15/18 conT-03.

Recursos Railway desde19:50UTC: maximo observado0,461vCPU y361,03MB (unidad
MB de la CLI), volumen241,47MB/5000MB. No son un SLA ni una prueba de saturacion.
Metricas obtenidas mediante la CLI oficial.
Cupo32MiB/cuenta/24h y20 trabajos. WiFi dejo cuerpos incompletos y408 a60s;
por4G el mismo reenvio termino200 en16,6s HTTP. No se elevo ningun limite.
Se uso una sola transferencia movil autorizada de unos14MB y se restauraron
WiFi y datos moviles. No se determina una causa especifica del trayecto de red.

Respaldo posterior: diez trabajos/originales, esquema0003, PostgreSQL/Auth,
roles sin passwords, cuatro partes cifradas en Drive privado y descarga/hash
comprobados. Las credenciales generadas de prueba se rotaron y verificaron; no se publican
valores ni se cambia Google. El registro sensible permanece en archivos privados.

Control GPS estacionario:397,35s de sensores,329 fixes reales no simulados,
primer fix37,56s; precision reportada mediana20,40m (14,39?61,45m), no error
espacial absoluto. Apagar/activar el proveedor produce gapGPS25,0s, sin gapsIMU
mayores de9,73ms ni descartes. LocationManager se adopta como desviacion
tecnica bajo la delegacion del titular, conservando Fused no implementado y
sin atribuir aprobacion docente. Permiso denegado ya comprobadoEV-46.

Ensayo bloqueadoEV-64:882,297s sin sondeos ADB regulares. Servicio/lease activos.
Acelerometro: maxgap80,44ms; giro/gravedad/lineal/rotacion: cortes574,43?575,45s.
Cero descartes/pendientes no equivale a continuidad. T-04/T-06 siguenP.
La candidata de recuperacion reactiva paso47 pruebas JVM/build/lint, pero no
el ensayo fisico:627,75s bloqueados, giro/gravedad con446,94s finales sin datos,
acelerometro con hueco47,42s y lineal78,29s. Se registraron111 intentos durante
toda la captura. Se retiro esa candidata y se restauro la implementacion estable;
no se fabrican muestras ni se declara resuelta la continuidad bloqueada.

Artefactos privados adicionales: `migration-applied.private.json`,
`production-acceptance.private.json`, `production-resource-metrics.private.json`,
`postqueue-backup-location.private.json`, `drive-backup-postqueue-receipt.private.json`
y `phone/gps-control-analysis.private.json`, `phone/blocked-final-analysis.private.json`,
`phone/recovery-final-analysis.private.json`,
todos bajo `.api_local/closure-20261202/`. No subirlos a Git ni a Actions.
