# Exportacion nativa minima y ficha de sesion

Corte: 30/11/2026. Implementado y comprobado localmente y en telefono (EV-44).
No se han modificado ZIP historicos ni desplegado este incremento en Railway.
Tareas T-07/T-08. Seleccion tecnica coherente con el V1 minimo propuesto en
`docs/etapa3/PLAN_ETAPA4.md`, seccion 2.3; no se afirma implementar el V1 completo.
Alcance adoptado por Pablo el 30/11 tras revisar EV-43/44: "Si, adoptar el
contrato minimo". Cierra tecnicamente T-07 con esa desviacion explicita;
no se atribuye aprobacion al profesor. T-08 conserva pendiente la ficha real.

## Contrato aditivo

El perfil de sensores sigue siendo `capture-preview-2`. El exportador agrega
dos entradas planas al ZIP, conservando exactamente los bytes de los CSV y de
`metadata.json`:

- `session.json`: `contract_version=vial-capture-min-1`,
  `capture_profile=capture-preview-2`, `metadata_file=metadata.json` y el
  `annotations_file` correspondiente. La ficha y los relojes estan en metadata.
- `checksums.json`: `contract_version=vial-checksums-1` y `files`, una lista
  `{path, bytes, sha256}` que cubre **todas** las entradas de archivo, incluida
  `session.json`, excepto el propio `checksums.json`.

Una captura con seis CSV, metadata y anotaciones produce diez entradas y nueve
archivos verificados. No se prometen seis sensores disponibles en todo equipo.
Las entradas se ordenan y usan un timestamp ZIP fijo, sin hora de exportacion,
para que la misma fuente y exportador produzcan los mismos bytes al reintentar.
Otra compresion/exportador o contenido distinto puede producir otro hash.
El archivo de salida nuevo no reemplaza uno existente; un fallo borra solo la
salida que esa operacion acababa de crear y conserva las fuentes.

El lector comprueba el contrato antes de interpretar CSV: versiones admitidas,
manifiestos de hasta 64 KiB, nombres planos seguros, archivos no duplicados,
tamano, SHA-256 y cobertura exacta. Rechaza corrupcion, entradas extra,
archivos faltantes, manifiestos parciales y versiones desconocidas. Los hashes
detectan cambios respecto al manifiesto; no son firma de identidad del capturador.
Un ZIP con integridad correcta puede contener una captura incompleta o mala
senal: las politicas de estado/calidad siguen funcionando por separado.

Los preview-2 antiguos sin ambos archivos siguen siendo legibles, sin inventar
una verificacion criptografica. Si aparece uno de los dos, deben estar ambos y
ser validos. Sensor Logger legacy y sus relojes no cambian. El resultado de API
agrega `summary.verified_export_contract` (null en historicos, o version,
numero de archivos y `sha256_verified=true`); no publica la ficha privada.

## Ficha por captura

Cuenta -> Ficha de sesion permite guardar vehiculo seudonimo/modelo, posicion,
orientacion y fijacion del soporte, corredor, sentido, pasada, rol de quien
marca, momento del marcado y observaciones. No se introducen datos del vehiculo
ni retrasos por defecto. Las pasadas deben ser enteros positivos. Los blancos
se guardan como null y se enumeran en `missing_fields`.

Al iniciar, se envia una copia de la ficha al servicio. Metadata conserva
`session_profile` con `profile_version=session-profile-1`, un `session_id` UUID,
version/codigo de la APK y modelo/Android, ademas de sus relojes previos.
Editar la ficha configura proximas capturas y no reescribe una anterior.
Recorridos -> detalle -> Ficha de esta captura consulta esa copia; en historicos
se informa su ausencia. El UUID de sesion no sustituye silenciosamente el
`trip_id` historico de anotaciones: la asociacion permanece explicita en metadata.

Se mantiene la diferencia con el V1 original: no se renombra RAW ni se introducen
carpetas `streams/`, un esquema nuevo de filas o `sequence_no` retroactivo.
Esa diferencia queda registrada; no equivale a aprobar todas las HU academicas.

## Comprobaciones

Pruebas Python de compatibilidad/corrupcion/archivos faltantes y versiones;
JVM de JSON de ficha, validacion de pasada, exportacion determinista e inmutabilidad.
La prueba JVM genera `app/build/contract-fixture/cross-contract.zip` sintetico;
el lector Python verifica sus nueve hashes y carga los seis flujos y anotaciones.
El flujo API local tambien verifica y devuelve el contrato, conservando la
descarga original. No se usaron datos simulados en la aplicacion publicada.

En telefono se guardo una ficha tecnica, se capturaron 45 segundos y se
consulto su copia. Editar la ficha para el futuro conservo los bytes de los
metadatos anteriores. Exportar dos veces produjo ZIP identicos, con CRC y nueve
hashes comprobados por Python; fuentes y 151 archivos previos intactos.
GPS sin posiciones: no se acredita recorrido ni precision. La captura tecnica
no se subio ni se considera entrenamiento. Falta completar los datos reales
de vehiculo/montaje; el alcance minimo fue adoptado por Pablo el 30/11.
Detalle: `docs/etapa3/AVANCE_BACKLOG_2026_11_30.md`.
