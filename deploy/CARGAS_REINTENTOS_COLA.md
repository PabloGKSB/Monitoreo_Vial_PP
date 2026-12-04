# Reintentos idempotentes y cola persistente

Corte:02/12/2026. Publicadas0003 y cola/reintentos en Railway, deployment
`af952505-b23f-41a1-866a-47412bd9275f`, fuente163 archivos revisados.
Dos capturas reales202/COMPLETED, replay200 APK/4G sin duplicar; reinicio
controlado con cola vacia conserva10 trabajos y originales con SHA verificados.
Muerte abrupta de PROCESSING comprobada localmente; no se afirma ese caso remoto.
Auth, RLS, permisos, volumen, replica y modelo siguen iguales. EV-63.

## Contrato

`POST /v1/jobs` conserva multipart y limite de 64 MiB. Primera carga propia:
202 con el trabajo nuevo. Mismos propietario y SHA-256 de los bytes, con
trabajo QUEUED/PROCESSING/COMPLETED: 200, mismo trabajo, `Idempotent-Replay: true`
y `Location`. No agrega un viaje ni consume otra cuota diaria. El nombre
externo del ZIP no cambia la identidad; el hash si cambia al cambiar sus bytes.

FAILED permite un trabajo nuevo, sujeto a los limites normales. Otra cuenta
crea su propio trabajo, sin revelar la carga previa de otra persona. No hay
deduplicacion publica o por identidad de viaje inferida. Si el original propio
fue retirado por retencion, el reenvio de los mismos bytes puede reponerlo sin
reprocesar el resultado ni sobrescribir un original presente; no reinicia la
edad de retencion basada en la fecha original del trabajo. Su descarga ausente
conserva el 404 previo; no se cambia ese contrato a 410.

La APK nueva admite 200 y 202. Web ya maneja ambos como respuesta correcta.
Se conserva el reintento manual: no se agrega un bucle automatico ante una red
ambigua y la APK mantiene compatibilidad con el servidor anterior. El replay remoto se verifico02/12 con la APK por4G.

## Persistencia y limites

Los bytes se cierran y sincronizan antes del registro QUEUED. La base es la
fuente de trabajos pendientes; un despachador recupera QUEUED, reclama con
actualizacion condicional a PROCESSING y usa el mismo ejecutor de un hilo que
el analisis V0. Las reservas de capacidad se comparten con ese analisis.
Al reiniciar se devuelven PROCESSING a QUEUED y se comprueban tamano/SHA del
original antes de inspeccionarlo. La transaccion de resultado/viaje sigue
siendo atomica. Un original ausente o cambiado falla explicitamente.

Diseno para **un proceso y una replica**, con el volumen persistente confirmado.
No es una cola distribuida ni garantiza supervivencia de una perdida del
volumen; requiere respaldos. El maximo pendiente se verifica en la base.
PostgreSQL serializa admision global y deduplicacion/cuota por propietario
con bloqueos consultivos de transaccion; SQLite de pruebas usa BEGIN IMMEDIATE.
El indice unico parcial `(owner_id, sha256) WHERE status <> 'FAILED' AND replay_canonical = true` protege
la carrera; `ix_jobs_queue` permite consultar la cola en orden estable.

La recepcion HTTP permite al menos dos cargas acotadas aun si existe un unico
cupo de procesamiento, para recibir un reintento simultaneo sin reservar otro
trabajo. Con la configuracion publicada de cuatro cupos no aumenta ese limite.
La reserva de disco usa tambien el limite de recepcion. Se conservan limites
de cuerpo, descompresion, entradas, cuota y tiempo; una carga puede rechazarse
si no es posible recibirla o falta almacenamiento.

## Comprobaciones realizadas

- Python: repeticion/cuota, otra cuenta, carrera de dos cargas, reintento
  tras FAILED, recuperacion desde QUEUED/PROCESSING, original alterado y
  reposicion de original vencido sin nuevo viaje. El analisis conserva su cupo.
- Migracion e indices equivalentes probados en SQLite y PostgreSQL 17.12
  **descartable local**, incluidos concurrencia, reclamo unico y cuota.
  Ensayo de store/migracion, no de Supabase Auth/PostGIS completo ni del rol
  limitado productivo. Se conservan los duplicados historicos completos.
- `python -m scripts.check_durable_queue`: API real en loopback, ZIP/cuenta
  sinteticos; HTTP 202, proceso terminado durante PROCESSING, reinicio y mismo
  trabajo COMPLETED, mismo original y repeticion 200 sin segundo trabajo.
- Edge con API/base descartables: el reenvio web obtiene 200, mantiene dos
  trabajos originales de prueba, permisos, filtros, exportaciones y logout.
  Google de prueba y teselas interceptados; no se accede a produccion.

## Procedimiento de publicacion y rollback

Revisar el paquete exacto y la APK nueva. Hacer respaldo nuevo consistente de
base/archivos; el externo del 22/11 precede a cambios posteriores. Con un unico
trabajador detenido, revisar duplicados sin modificar registros:

```sql
SELECT count(*) AS grupos_duplicados
FROM (
  SELECT 1 FROM vial.jobs WHERE status <> 'FAILED'
  GROUP BY owner_id, sha256 HAVING count(*) > 1
) AS duplicados;
```

El preflight del02/12 encontro un grupo de dos COMPLETED. La revision0003
preparada agrega `replay_canonical` (booleano, por defecto true), conserva
todos los trabajos, viajes, estados, resultados y originales y deja como
referencia el trabajo activo mas antiguo por `(created_at,id)`. Los otros
siguen disponibles en historial y descargas; no se marcan FAILED. Las
busquedas de reintento consultan solo la referencia. No agrega permisos:
el backend conserva SELECT/INSERT existentes y no puede UPDATE de esa columna.
La migracion exige cero QUEUED/PROCESSING antes de cambiar columnas/indices.
Con escritores detenidos y revision concreta autorizada, aplicar la revision
con la cuenta administrativa mediante el flujo Alembic
existente (`python run_migrations.py`), y despues activar el paquete revisado.
No hay migracion automatica al iniciar. La version nueva verifica los indices
y rechaza arrancar sin ellos. Mantener la replica unica y comprobar reintento,
reinicio, cuentas y originales contra el dominio despues del despliegue.

Para volver al servidor anterior, primero dejar terminar la cola y detener
el trabajador. La revision inversa elimina los dos indices y la columna
administrativa, conserva trabajos/viajes/resultados y cambia las garantias
de duplicados; no usarla como rutina automatica. El servidor anterior funciona
con la columna extra; revertir el paquete no exige bajar el esquema enseguida.

## Respaldo y ensayo del02/12

Snapshot consistente de ocho trabajos y ocho ZIP, PostgreSQL/Auth/roles sin
passwords, cifrado age con la clave de recuperacion ya conservada fuera del PC.
Tres partes guardadas en el destino privado acordado y descargadas de nuevo;
hashes de partes y archivo reconstruido verificados. No se subio la clave.
Restauracion real de tablas/originales en PostgreSQL local vacio: ocho IDs,
estados, JSON y originales preservados, incluyendo el grupo duplicado.
Permisos equivalentes de columnas comprobados sin ampliar privilegios.
Ese ensayo no restaura Supabase Auth ni acredita PostGIS completo.

`backup_central` identifica esquemas0002/0003; `restore_application` acepta
ambos. Al restaurar un ZIP0002 en un destino0003 vacio, calcula la misma
referencia determinista en memoria, conservando intacto el respaldo fuente.
No sobrescribe destinos, ni admite la base productiva `postgres` como destino.

Base tecnica: [indices parciales de PostgreSQL](https://www.postgresql.org/docs/17/indexes-partial.html).
No se agregan funciones privilegiadas, roles o permisos publicos.


## Limites observados en la aceptacion02/12

El limite por archivo sigue64MiB, pero el cupo acumulado vigente es32MiB por
propietario/24h y20 trabajos. Un ZIP de43,9MB se rechaza429 incluso con el
cupo diario sin usar: no se elevo ese limite para pasar el ensayo. Las dos
cargas aprobadas pesan14.128.259 y11.014.467 bytes. Repetir bytes propios no
agrega viaje ni consume cuota de nuevo.

Varios reenvios WiFi de PC/APK recibieron408 tras60s con cuerpo incompleto;
no hubo500 ni perdida de originales. El mismo archivo desde APK/4G obtuvo200
en16,6s de peticion y mantuvo10 trabajos. Es un contraste observado, no prueba
una causa especifica del router, ISP o proxy. WiFi y datos moviles se restauraron
al estado previo. Sigue sin haber reintentos automaticos en la APK.

Respaldo posterior0003: diez trabajos/diez originales, PostgreSQL/Auth y roles
sin passwords; cifrado y verificado tras descargar cuatro partes privadas.
Recuperacion completa del servicio Supabase Auth y calendario externo pendientes.
