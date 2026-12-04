# Preparacion real de Railway

## Estado de entrega al 04/12/2026

Despliegue vigente `af952505-b23f-41a1-866a-47412bd9275f`, SUCCESS, con cola
persistente, revision0003 y el mismo modelo activo. Aceptacion remota y respaldo
posteriores al primer paquete del modelo: [cargas y reintentos](CARGAS_REINTENTOS_COLA.md)
y [EV-63/64](../docs/etapa3/CIERRE_SIN_TELEFONO_2026_12_02.md).
La fuente publicada se versiono y verifico en GitHub Actions el02/12. Las secciones
inferiores conservan el corte previo del paquete aislado y su historial; sus
menciones a cola/instalacion/push pendientes no sustituyen esta actualizacion.

## Primer corte de publicacion del modelo y antecedentes

Actualizacion: **2 de diciembre de 2026** (America/Santiago).
Estado: **API/web publicas con modelo predictivo experimental activo por defecto**.

## Modelo predictivo publicado el 02/12

Autorizacion expresa del titular: "Si, publicar el modelo activo", despues
de revisar paquete aislado151 archivos/18 cambios. Despliegue
`1ae5f99d-1224-4e62-a6c0-cbb4ec217410` SUCCESS; `/health` confirma
`prediction_model.enabled=true`, version `mv-event-context-20261202-r1`.
Guia y limites: [INTEGRACION_MODELO.md](INTEGRACION_MODELO.md).

Fuente aislada sobre la publicada25/11: sin migracion0003/cola durable,
sin cambiar base/auth/lector/politica/calidad/dependencias/config V0. Esos
incrementos del30/11 siguen pendientes. SHA del ZIP aprobado:
`a18e91627d9d702a72407e6823fa571949dfd2f9fbc72ae50b37082dd4ecae9e`.
Sin commit/push, secretos o datos RAW enviados en la fuente. Se mantienen
las14 variables, dominio, volumen5GB,1CPU/1GB y una replica. No hubo staged
changes antes o despues. Despliegue previo68830780 disponible como retorno.

API aislada163 tests aprobados/8 omitidos, web19/lint/build, APK41 JVM,
assembleDebug/lintDebug aprobados. Equivalencia SVM867/RF960 vectores sin
cambios de clases; tres ZIP nativos reales en local con11 candidatos
clasificados (10 B/1 L), no confirmaciones de sus tipos. Ensayo de alineacion
conserva limitacion de presencia:16/67 referencias asociadas y ninguna L.
El80,6% de clasificacion de ventanas no equivale a80% del recorrido automatico.

Lectura publica despues del despliegue: salud y pagina200, ocho assets200,
bundle del mapa igual al build revisado, rutas privadas401 y token invalido
rechazado. Pesos/fuente/.env/volumen no expuestos. No se subieron capturas,
no se recalcularon originales ni se iniciaron sesiones de usuarios en estas
comprobaciones. Google no cambio y su flujo interactivo no se repitio.

El mapa compartido de web/APK carga las nuevas propuestas desde el servidor.
APK nueva compilada en `.api_local/model-integration-20261202`; no instalada,
ADB sin dispositivos. Cargas nuevas usan el modelo; anteriores necesitan
actualizar candidatos con la accion existente del analista. El tipo propuesto,
contexto y version son experimentales; inspeccion individual y umbral comun
3,5 conservan semantica. Recibos privados production-verification.private.json,
railway-production-state.private.json y deployment/manifest-final.json bajo
ese directorio; review conserva la autorizacion y la fuente exacta.

## Rediseno frontend del 25 de noviembre

Publicado por solicitud expresa del titular. Version final
`68830780-afb5-47ac-836a-cb6197f2d204` SUCCESS, origen publico conservado.
Se mantienen servicio, volumen, limites, replica, variables y dominio.
Fuente revisada de 144 archivos, sin hallazgos del escaneo y hashes verificados;
runtime Python y requirements identicos a la version anterior, sin migraciones.

Logos claro/oscuro e icono incorporados; login dividido, sidebar/menu movil,
vistas de resumen/mapas/historial/calidad/detecciones/senales y dialogos de
carga/parametros/exportacion. Filtros conectados a contratos existentes.
Pruebas: build y lint aprobados, 193 Python/8 omitidas y 17 JavaScript;
Edge con API descartable, Google PKCE de prueba, dos roles, carga, filtros,
senal con teclado y exportaciones, en 360/768/1024/1440 px sin overflow global.
Lectura posterior con ambas cuentas reales: acceso, mapas, historial,
descargas propias con SHA-256 y logout aprobados, sin errores JavaScript.
Los siete trabajos y sus metadatos permanecen; cero cargas nuevas en produccion.
Google interactivo de esta presentacion pendiente de confirmacion del titular.
Inventario, archivos, diferencias de la referencia y limites en
[REDISENO_WEB.md](REDISENO_WEB.md). No se hizo commit ni push.

## Activacion inicial del 25 de noviembre

- Origen publico: <https://monitoreo-vial-production.up.railway.app>.
  Despliegue `3ed7ea96-3965-4ad5-98b3-252328165a5b` SUCCESS, una replica,
  region `us-east4-eqdc4a`, volumen `/data` de 5 GB y limites 1 CPU/1 GB.
- Se copiaron los seis originales (114.049.382 bytes) al volumen privado.
  SHA-256 coincide con la base y la copia externa. Se comprobo que tanto el
  marcador como los seis archivos sobreviven a otro despliegue, con uid/gid
  10001 y permisos 0640 en los ZIP. No se sobrescribieron originales existentes.
- Trabajador local detenido antes del cambio. Arranque `python run_server.py`,
  `VIAL_PERSISTENT_STORAGE_CONFIRMED=1`, un proceso API con uid 10001.
  Preflight aprobado: rol limitado y TLS de ambos tramos con CA/verify-full.
- Se corrigio HOME despues de bajar privilegios: el proceso heredaba `/root`
  y libpq no podia consultar su ruta de certificados opcionales. Ahora usa el
  directorio del usuario vial; no se relajo TLS. Doce pruebas de bootstrap y
  despliegue aprobadas, incluida la regresion de privilegios/HOME.
- `/health` 200 en modo `central_inspection`; `/` y cuatro assets 200.
  HSTS y cabeceras privadas presentes, HTTP redirige con 301, rutas privadas
  y token invalido devuelven 401. `.env` y el volumen no se sirven por HTTP.
- Dos cuentas reales: roles analyst/user, historial, mapa compartido, filtro
  de candidatos y renovacion aprobados. Ocho comprobaciones cruzadas aprobadas:
  analista consulta resultados ajenos, originales solo del propietario.
  Descarga propia por ambas cuentas con hash correcto; ZIP invalido rechazado
  con 422 sin crear trabajos. Se cerraron las dos sesiones de comprobacion.
- Llave SSH temporal revocada al terminar; listado del workspace sin llaves.
  La clave administrativa de Supabase y la clave de recuperacion no se
  enviaron al runtime. Se conservan las 14 variables autorizadas.
- El titular confirma Site URL y redirect HTTPS de Supabase configurados,
  conservando localhost y el callback nativo. El 25/11 confirma ademas que
  Google y el mapa funcionan en la web publica, y el ingreso con Google tambien
  funciona en la APK. Es aceptacion manual reportada por el titular, separada
  de las pruebas automatizadas de cuentas.
  Comprobacion posterior: captura estatica nueva subida por el titular desde
  la APK corregida; un trabajo COMPLETED de 916.695 bytes, calidad OK,
  56 posiciones GPS y conteos de sensores iguales a la copia local.
  Ahora hay siete trabajos; el nuevo esta incluido en el mapa compartido.
- Telefono reconectado y APK actualizada conservando datos; correccion de
  preparacion temporal documentada en [ROLES_MAPA_APK.md](ROLES_MAPA_APK.md).
  Origen HTTPS Railway, API local detenida y ningun adb reverse en 8001.
  El cable estaba conectado para revision: no se observo desenchufe fisico.
  El mapa visible en APK muestra siete recorridos. La captura estatica aporta
  seis candidatos experimentales: no son evidencia de baches reales.
  Comparacion por API de resultado/conteos, sin duplicar la carga ni descargar
  su original con una cuenta ajena. No se modificaron permisos de propietario.
- Fuente seleccionada de 136 archivos, escaneo por patrones sin hallazgos y
  extraccion verificada por hash. Despliegue privado por CLI; sin commit/push.

Para la APK instalada: Cuenta > Conexion > Direccion del servidor, guardar
`https://monitoreo-vial-production.up.railway.app`, y entrar nuevamente con
Google. El cambio de origen cierra la sesion local. No requiere recompilar;
el ensayo estatico ya usa el origen publico sin `adb reverse` ni API local.
Quedan el ensayo vial y la correccion de continuidad con pantalla bloqueada.

El respaldo externo cifrado del 22/11 sigue verificado; no hay calendario
automatico ni ensayo de restauracion completa Auth. Antes de borrar originales
o migrar, crear y comprobar una copia nueva del mismo punto base/volumen.
Esa copia externa contiene seis trabajos y precede a la nueva prueba estatica.
El despliegue no corrige los cortes de captura con pantalla bloqueada ni
implementa idempotencia/cola durable. El backlog conserva 10/18 tareas verificadas.

Recibos privados: `public-railway-check.json`, `accounts-railway-readonly.json`,
`volume-import/verify-production.private.json` y `ssh/registration.json`,
todos bajo `.api_local/deploy`, excluidos de Git.

## Avance del 22 de noviembre

Registro historico del arranque en mantenimiento, sustituido por la activacion anterior.

- Fuente revisada de 136 archivos, sin hallazgos del escaneo por patrones;
  extraccion verificada por SHA-256 y construccion Linux/Docker aprobada en Railway.
- Despliegue de mantenimiento `5ecc29e3-9df7-4f8b-bf98-3c9773724ba9`,
  region `us-east4-eqdc4a`, una replica. `/health` HTTPS devuelve 200 en
  modo `storage_maintenance`; `/` y `/v1/me` devuelven 503. No hay trabajador API.
- Modulo temporal `src/storage_bootstrap.py`: prepara el volumen con el usuario
  previsto y conserva un marcador de persistencia. No sirve archivos ni consulta
  la base; la entrada habitual `run_server.py` mantiene sus controles.
- Once pruebas locales de bootstrap/despliegue aprobadas. No se declara una
  aceptacion de produccion por el healthcheck de mantenimiento.
- Respaldo real PostgreSQL/Auth, roles sin contrasenas y snapshot de aplicacion
  con seis originales (114.049.382 bytes). Dos cuentas Auth presentes.
- Copia externa privada en Google Drive, cifrada con age v1.3.2, dividida en
  tres partes por el limite de 100 MiB del conector. Se descargaron las tres,
  se reunieron y descifraron; SHA-256 de partes, cifrado y ZIP recuperado coinciden.
  Carpeta y archivos con permiso solo de propietario. El titular confirma guardar
  la clave fuera del PC; no se subio esa clave ni la contrasena de la base.
- No se ha probado restaurar el servicio completo Supabase Auth a partir de esta
  copia ni se han certificado RPO/RTO. Configuracion externa OAuth y passwords
  de roles se recuperan por separado; las instrucciones privadas lo explicitan.
- API local reiniciada tras el respaldo, `/health` 200. Se mantiene el flag de
  confirmacion de almacenamiento en 0 hasta verificar originales y persistencia.
- Pendiente: acceso temporal autorizado para trasladar originales al volumen,
  comprobar hashes/permisos y persistencia, detener el trabajador local y activar
  la API normal. Despues validar HTTPS/Google/permisos y cambiar la APK al origen publico.

Los archivos de respaldo, recibos, llaves y manifiestos detallados permanecen
en `.api_local`, fuera de Git y del contexto Docker. No se hizo commit ni push.

## Registro historico del 25 de octubre

El registro siguiente conserva el estado y los pendientes de esa fecha;
el avance del 22/11 que aparece arriba lo actualiza.

## Recursos comprobados

- CLI oficial `@railway/cli` 5.71.0 instalada solo en `.api_local/tools/railway`.
  El conector MCP sigue devolviendo `Unknown tool`; la CLI si autentica.
- Workspace personal `pablogksb's Projects`, plan HOBBY, suscripcion ACTIVE.
- Proyecto privado `Monitoreo Vial`: `23655a56-c3c0-4de4-98e9-9d1f6e294bf2`.
- Entorno `production`: `d842d1fb-74ac-4720-b3af-3f201230b353`.
- Servicio vacio `monitoreo-vial`: `6bdf97c9-9b8d-4749-b8ec-4d5ee7fa31eb`.
- Una replica; limites verificados: 1 CPU y 1.000.000.000 bytes de memoria.
- Dockerfile, healthcheck `/health` (300 s), solapamiento 0 s, drenaje 10 s,
  reinicio ON_FAILURE con hasta 3 reintentos; sleep desactivado.
- Volumen `monitoreo-vial-volume`: 5000 MB, estado Ready, montaje `/data`.
- Dominio reservado: `https://monitoreo-vial-production.up.railway.app`.
  Tener un dominio reservado no acredita una web funcionando.
- Alerta de consumo US$5 y corte US$10, autorizados expresamente por el usuario.
  Railway rechazo alerta US$4 y corte US$5 por sus minimos de US$5/US$10.
  No se cambio el plan. El corte detiene cargas de trabajo al alcanzar el limite;
  no equivale a una garantia sobre impuestos u otros cargos de facturacion.
- Consumo informado por Railway en esta revision: US$0. No hay despliegues activos.

El volumen informa region `iad` (US East). La replica se alineo usando
`railway scale`: una en `us-east4-eqdc4a`. No se mantiene la propuesta inicial
US West. El campo legado `serviceInstance.region` devuelve null y no sirve
para acreditar la region efectiva. La CLI 5.71.0 interpreta incorrectamente
`--project` en `scale`; se uso el directorio vinculado con servicio/entorno
explicitos. Confirmar ubicacion y latencia al validar el primer despliegue.

## Fuente, variables y datos

La fuente se preparo con `scripts/prepare_release.py`, mediante lista explicita,
escaneo de patrones de secretos y comprobacion de SHA-256 al extraerla.
La fuente aun no se subio a Railway ni a GitHub en este incremento.
Los archivos de preparacion, manifiestos y credenciales permanecen en
`.api_local/deploy`, excluidos de Git y del contexto Docker.

Se cargaron 14 variables de runtime, con el dominio real y la CA del contenedor.
`VIAL_PERSISTENT_STORAGE_CONFIRMED` sigue en 0. La lectura posterior confirmo
que los 14 valores coinciden con el archivo privado, sin imprimirlos.
La revision automatica rechazo inicialmente el envio por requerir aprobacion
explicita del payload sensible, incluido el DSN. El usuario aprobo expresamente
la seleccion y su destino; despues se ejecuto la misma transferencia con
skipDeploys=true. No arranco ningun despliegue por cargar las variables.
La seleccion sin valores y la aprobacion se detallan en
`.api_local/deploy/revision-variables-railway.md`.

FORWARDED_ALLOW_IPS se preparo como `*` para el unico ingreso HTTP expuesto,
el edge HTTPS administrado de Railway; no se creo proxy TCP ni otro servicio.
Railway documenta X-Forwarded-Proto siempre HTTPS en ese ingreso:
[especificaciones de red](https://docs.railway.com/networking/public-networking/specs-and-limits).
Validar Host, HTTPS y encabezados tras el arranque.

La consulta de solo lectura encontro seis cargas COMPLETED y ninguna activa.
Los ZIP originales siguen en el equipo local; aun no se trasladaron al volumen.
La web local respondio 200 en `/health`; no se detuvo ni se reinicio en esta fase.

## Pendientes para publicar

1. Resolver el respaldo completo PostgreSQL/Auth. El usuario no tiene a mano la
   contrasena de la base. No se reseteo ni se alteraron roles o permisos.
   La conexion `vial_backend` de la API tiene privilegios limitados y no sustituye
   el acceso requerido para un respaldo completo.
2. Configurar y comprobar la copia externa de originales y la recuperacion
   PostgreSQL/Auth conforme a README y OPERACION. El destino R2 sigue siendo
   propuesta; no se creo cuenta, bucket ni calendario de respaldos.
3. Tras una copia consistente, trasladar los seis originales al volumen privado
   conservando rutas y hashes. Usar solo un worker contra la base compartida;
   coordinar el cambio desde la API local antes de arrancar la API de Railway.
4. Agregar en Supabase Auth el origen publico y su redirect exacto con barra final,
   conservando los redirects local y nativo. No se modifico Auth en esta fase.
5. Construir la fuente actual en Linux/Docker. Actions del commit antiguo no
   valida los cambios locales de roles, analisis compartido, Google ni scipy.
6. Acreditar persistencia/respaldo antes de poner el flag de confirmacion en 1.
   Desplegar y verificar HTTPS, 401 sin token, login Google, permisos, mapa,
   cargas/analisis, descargas, hashes y persistencia tras reinicio.

No hay nuevo respaldo, restauracion, build Linux, login publico, migracion de
originales ni validacion de produccion completados por crear estos recursos.
