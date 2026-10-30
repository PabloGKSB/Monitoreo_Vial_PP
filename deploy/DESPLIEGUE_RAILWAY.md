# Preparacion real de Railway

Fecha local: 25 de octubre de 2026 (America/Santiago).
Estado: infraestructura creada; aplicacion todavia sin desplegar.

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
