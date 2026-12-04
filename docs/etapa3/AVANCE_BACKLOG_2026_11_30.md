# Avance local T-07, T-08, T-17 y T-18

30/11/2026, America/Santiago. Autorizacion: Pablo pide avanzar sin telefono y
avisarle para la aceptacion fisica. El corte inicial EV-43 fue local. Luego
Pablo conecto el telefono y autorizo revisarlo: se instalo la APK de prueba
conservando sus datos. Sin migracion remota, despliegue, commit o push.

| Tarea | Implementacion y comprobacion local | Cierre aun pendiente |
|---|---|---|
| T-07 | Contrato aditivo vial-capture-min-1, hashes completos, salida determinista, compatibilidad historica y errores. Dos ZIP reales identicos y nueve hashes verificados. Pablo adopta el contrato minimo tras revisar diferencias de V1 (EV-45). | Verificada para el alcance adoptado; no aprobacion docente atribuida. |
| T-08 | Ficha editable previa a captura, copia inmutable en metadata, UUID/versiones y consulta por recorrido; desconocidos explicitos. La captura propia conserva su ficha A tras guardar una ficha B para el futuro. | Datos reales de vehiculo/montaje y ficha completa de la campana. |
| T-17 | Repeticion propia por hash, respuestas 200/202, cuota/capacidad, cola en base y recuperacion tras matar/reiniciar un proceso real; migracion probada en PostgreSQL local. | Respaldo actualizado, revision/aplicacion de 0003 y despliegue autorizados, aceptacion del flujo remoto con APK actualizada. |
| T-18 | Web ya tenia filtros. APK incluye fecha de carga, capa, tipo y area; helpers/API y telefono con Google/datos reales aprobados. Paginacion conserva filtros; limpiar restablece el mapa. | Cierre tecnico verificado EV-44; no acredita calidad del detector ni precision vial. |

EV-43 mantenia 10/18; EV-44 cerro T-18 (11/18). EV-45 verifica recuperacion
tras cierre forzado y registra las decisiones de Pablo: T-05 (CSV + ZIP,
Room sustituido) y T-07 (contrato minimo) quedan verificadas. Recuento actual:
**13 V, 4 P, 1 N (13/18 = 72,2 %)** de implementacion tecnica; no porcentaje
global de Etapa 4 ni aprobacion academica. EV-46 investiga continuidad:
41 JVM/build/lint aprobados, pero el ensayo bloqueado sigue fallando incluso
con wake lock parcial. T-04/T-06 siguen parciales. Permiso denegado comprobado,
resto de T-03 pendiente. T-08 queda pendiente por solicitud de Pablo.
Ver [ensayos adicionales](VERIFICACIONES_ADICIONALES_2026_11_30.md). No se modifico el
detector, Random Forest, umbrales o tratamiento de las referencias.

## Evidencia

- Suite Python: 212 aprobadas, 8 omitidas optativas y 2 avisos conocidos;
  build/lint web y 17 pruebas JavaScript aprobadas.
- APK debug compilada; 37 pruebas JVM, lint sin errores. Persisten avisos
  de lint/deprecacion; no se presenta como ausencia total de advertencias.
- Ficha/formato nuevos: [contrato](../../deploy/CONTRATO_EXPORTACION_MINIMO.md).
- API/migracion/cola: [contrato y puesta posterior](../../deploy/CARGAS_REINTENTOS_COLA.md).
- Recibos, copia del estado previo, ZIP JVM, APK y hashes en
  `.api_local/backlog-20261130`. Datos sinteticos separados del producto.
- PostgreSQL de prueba escucha solo en loopback y quedo detenido. El ensayo
  de caida y el navegador tambien detuvieron sus APIs locales al terminar.

## Protocolo cuando el telefono este disponible

1. Guardar evidencia de version y verificar que no haya captura activa.
   Actualizar la APK conservando datos, sin desinstalar ni borrar recorridos.
2. Cuenta -> Ficha: ingresar datos reales; recorrido corto estacionario,
   dos marcas y deshacer una; finalizar. Consultar la ficha guardada.
3. Editar la ficha para la proxima captura y comprobar que la anterior no
   cambio. Exportar dos veces, verificar mismos bytes, nueve hashes y lectura
   del ZIP real en Python. Integridad no acredita continuidad ni precision vial.
4. Mapa: aplicar y limpiar fecha/capa/tipo/area; verificar vacio y paginacion.
   Las fechas son de carga en la zona horaria del telefono, hasta inclusivo.
5. Los reintentos idempotentes en Railway se prueban despues de la migracion
   y despliegue del servidor nuevo; no reenviar la misma captura varias veces
   al servidor anterior para simular una garantia que aun no tiene.

Esta aceptacion corta es independiente del ensayo prolongado bloqueado y de
autonomia, que necesita su propio protocolo. No declarar T-04/T-06 reparadas.

## Resultado fisico de captura, ficha y exportacion

Telefono M2007J3SY, APK debug con certificado coincidente con la version
anterior, actualizada mediante `adb install -r`. Sus 151 archivos originales
conservan el mismo SHA-256. Se guardo copia privada de la APK anterior.

Ensayo `VALIDACION_BACKLOG_20261130`: 45 segundos, pantalla encendida,
estacionario. Se registraron dos marcas OTRO y se deshizo una; el CSV final
conserva inicio, una marca y fin. Los cinco sensores IMU registraron entre
4625 y 4632 muestras, sin intervalos mayores de 100 ms. GPS: cero posiciones;
no acredita trayectoria ni precision. No se subio la captura ni se incluye
en entrenamiento: sus notas la identifican como ensayo tecnico.

La ficha A se copio al iniciar, incluyendo UUID y version de la app. Se
consulto desde el detalle, se cambio la preferencia a ficha B y se cotejaron
los bytes de metadata: permanecieron identicos. Los campos desconocidos
permanecen null. Al terminar se retiro solo la preferencia de prueba que
antes no existia; servidor y preferencias originales se conservaron.

Los dos botones de exportacion generaron ZIP de 575623 bytes con diez
entradas. CRC valido, nueve hashes verificados y metadatos RAW identicos al
original; SHA-256 comun:
`3db1494fc2915a0fc3cca8bfcaf87f001a543ad66dff1ae7276440c5cc24901f`.
Se cerro el selector Android sin compartir el archivo. Evidencia privada en
`.api_local/backlog-20261130/phone`: capturas de pantalla, copias de ambos
ZIP y recibos `export-verification.private.json`,
`profile-snapshot-result.private.json`, `preservation.private.json`.

## Resultado fisico del mapa y filtros

Pablo inicio Google de forma interactiva; se consulto el mapa publicado con
GET autenticados, sin subir archivos ni cambiar recursos de Railway/Supabase.
En la primera pagina: 59 candidatos experimentales, diez marcas y cinco
cargas consultadas. La etiqueta existente "Recorridos" cuenta las cargas
consultadas (`trips_in_page`), no solo las geometrías que sobreviven al filtro.
Puede haber cero elementos en una pagina y quedar mas paginas por consultar.

- Fecha futura 01/01/2027: vacio. Desde/hasta 26/11/2026: una carga y diez
  marcas, comprobando el dia final inclusivo en la zona del telefono.
- Capa manual: diez marcas y ningun candidato. Tipo BACHE: cero; tipo lomo:
  siete. La siguiente pagina conserva capa/tipo y acumula ocho cargas
  consultadas con siete marcas de lomo.
- Area incompleta: error explicito, sin aplicar el filtro. Area 0,0,1,1:
  vacio. Area continental amplia de Chile (-76,-56,-66,-17): conserva los
  59 candidatos y diez marcas de la pagina inicial.
- Capa candidatos: 59 y cero marcas. Limpiar recupera 59/10/5, con el mapa,
  leyenda y atribucion visibles. Se deja la app en Mapa, sesion iniciada,
  sin filtros y sin captura activa; nombre de futura captura restituido.

Recibo privado `phone/map-verification.private.json` y capturas por caso.
Con pruebas API/web/JVM previas e integracion fisica, T-18 queda verificada.
La captura tecnica no valida GPS (cero posiciones) ni repara T-04/T-06.
La idempotencia/cola T-17 siguen sin activacion remota.
