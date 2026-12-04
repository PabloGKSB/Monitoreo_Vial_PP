# Usuarios, analistas y mapa compartido

Actualizacion del 25/11/2026: API y web publicadas en Railway; Google en web/APK
y mapa web confirmados por el titular. Origen y comprobaciones en
[DESPLIEGUE_RAILWAY.md](DESPLIEGUE_RAILWAY.md).
El titular autorizo compartir tambien las trayectorias completas y permitir
al analista consultar las cargas de los demas usuarios.

Correccion Android del 25/11: la subida creaba un archivo temporal vacio antes
de llamar al exportador, que exige una ruta nueva para no sobrescribir datos.
Fallaba localmente con "No se pudo preparar la carga", antes del POST.
`ImuArchive.createTemporary` ahora elige una ruta UUID nueva en cache y deja
que el exportador cree el archivo. Se limpia el aviso previo al intentar de
nuevo y se conserva la limpieza temporal al terminar. No hay reintento de POST.
32 pruebas JVM aprobadas (dos regresiones nuevas), APK compilada e instalada
como actualizacion; 54 entradas de documentos, anotaciones de la captura y
origen Railway conservados. ZIP de prueba verificado por CRC y copia privada
previa a actualizar. El titular volvio a entrar con Google y subio la captura
estatica: verificada en Railway con estado COMPLETED, 916.695 bytes, calidad
OK, 56 posiciones GPS y conteos de sensores iguales a la copia local.
Incluida en el mapa (un tramo y seis candidatos experimentales); APK visible
con siete recorridos. La cuenta analista de verificacion pertenece a otro
propietario: no se descargo el original ni se cambiaron permisos. Ninguna
carga repetida por el comprobador. Origen HTTPS Railway, API local detenida y
sin adb reverse; cable conectado para revision, desenchufe fisico no observado.
La prueba estatica acredita el flujo; sus seis candidatos no validan baches.

## Permisos

El verificador lee exclusivamente `app_metadata.vial_role` del JWT firmado
de Supabase. El valor `analyst` habilita analisis; cualquier otro valor o ausencia
da permiso normal. `user_metadata`, correo visible, parametros del cliente y
controles de pantalla no conceden privilegios. La cuenta elegida se configuro
por identificador verificado mediante una actualizacion administrativa acotada;
su correo no queda incorporado al codigo. Se verifico que solo hay un analista.
Al cambiar permisos hay que renovar la sesion: un JWT ya emitido conserva sus
claims hasta renovarse o vencer.

`GET /v1/me` devuelve rol y capacidades. Usuarios normales mantienen sus cargas,
inspeccion, mapa y ZIP originales propios. Analistas pueden listar todas las
cargas, consultar sus resultados e invocar las cuatro rutas V0. Todas las rutas
V0 comprueban el rol en el servidor, incluidas senales y exportaciones. Los ZIP
originales descargables siguen limitados a sus propietarios. `JobView` agrega
`archive_download_allowed` para que la interfaz oculte una descarga no permitida.

## Mapa general

`GET /v1/map?limit=20&offset=0` requiere usuario autenticado; no hay mapa anonimo.
Comparte trayectorias completas de inspecciones terminadas y marcas manuales
con GPS a hasta dos segundos de su referencia temporal. No incluye correos,
propietarios, nombres de archivo, ZIP, datos IMU ni tokens. Omite inicio/fin del
monitoreo y marcas sin localizacion cercana; informa cuantas no pudo ubicar.
Las marcas manuales se etiquetan como reportes por revisar. Ademas, las nuevas
cargas ejecutan el detector V0 con umbral comun 3,5 y publican sus posibles
baches en rojo, diferenciados de las marcas manuales naranjas. Son candidatos
experimentales por revisar: no confirman un bache ni su gravedad fisica.

Filtros opcionales (T-18, 14/11/2026), combinables y validados con 422:

| Parametro | Formato | Efecto |
|---|---|---|
| `since`, `until` | ISO 8601 con zona horaria | Fecha de **carga** del trabajo, `since <= fecha < until`. Se aplica en SQL, asi que la paginacion por recorridos sigue siendo exacta. |
| `kind` | repetible: `route`, `report`, `candidate` | Tipos de elemento del mapa. |
| `event_type` | repetible, hasta 10, 64 caracteres | Tipo de marca o candidato (por ejemplo `BACHE`, `CAMINO_MALO`, `POSSIBLE_POTHOLE`). No afecta a las trayectorias. |
| `bbox` | `min_lon,min_lat,max_lon,max_lat` (WGS84) | Area. Un punto debe quedar dentro; una trayectoria se conserva completa si algun vertice queda dentro (no se recorta). |

Los filtros de tipo y area se aplican a los elementos de cada pagina: una pagina
puede traer recorridos sin elementos visibles y `next_offset` sigue avanzando por
recorridos. La respuesta incluye `filters` con los valores aplicados. La fecha es
la de carga, no la de captura. Web y APK aun no ofrecen controles para estos
filtros.

El analisis del mapa activa expresamente el modo experimental para capturas
`capture-preview-2`. Los valores por defecto del V0 individual y el contrato de
inspeccion conservan su politica anterior. El modo comunitario mantiene el
bloqueo de datos requeridos invalidos, capturas nativas incompletas, ventanas
insuficientes y cortes de senal/GPS. Nunca interpola un punto durante un corte.
Un recorrido no evaluable no se presenta como cero baches.

La proyeccion `shared_detection` se guarda dentro del JSON existente del trabajo,
sin tablas ni permisos nuevos. Incluye version del algoritmo, parametros, estado
de evaluacion y hasta 5000 puntos ubicados; informa truncamiento y detecciones
sin GPS. No almacena senales ni cuentas en el mapa. Si falla este analisis, se
conservan la inspeccion, trayectoria y ZIP; el mapa informa el fallo.
Las detecciones siguen disponibles despues de reiniciar o expirar el ZIP.

El analista puede recalcular un recorrido existente con
`POST /v1/jobs/{id}/shared-detections` o el boton «Actualizar posibles baches del
mapa», en web y APK. Requiere original disponible y usa el mismo trabajador y
limite de capacidad. Reemplaza la proyeccion anterior sin duplicar puntos. Los
usuarios normales no pueden modificar parametros ni pedir ese recalculo.

Hay paginacion con limite maximo de 50 recorridos; la web carga 20 por pagina
y la APK 5, con boton para cargar mas. El mapa se construye desde el JSON de
inspeccion ya persistido: sigue disponible tras expirar originales y no requiere
tablas nuevas. Se conserva la politica de teselas OSM y Referer solo del origen.
El alcance actual abarca las cuentas autenticadas de este proyecto Supabase.

## Android

Inicio conserva captura sin conexion y agrega cuenta/mapa. Se mantiene historial
local, eventos, preferencias y se agrega la pestana Mapa. La pestana Analista
solo aparece si `/v1/me` concede la capacidad; presenta hasta 100 cargas recientes,
parametros, resultados, eventos y graficas de aceleracion/giroscopio en ±5 s.
La API vuelve a comprobar el permiso en cada operacion.

Google se abre en el navegador externo con PKCE S256. El retorno es
`monitoreovial://auth/callback`, que el titular agrego a la lista Supabase.
Un intento dura hasta diez minutos. Tokens y verificador quedan en memoria:
si Android termina el proceso durante el acceso, se debe repetir el intento.
Cerrar sesion limpia mapa, usuario y permiso y solicita revocacion local remota.
El mapa WebView solo recibe geometria, nunca credenciales; no hay puente JavaScript
nativo, acceso a archivos, contenido local ni geolocalizacion WebView. Sus
recursos se limitan a assets de la API y teselas OSM.

Desde el detalle de una captura con sensores, «Subir ZIP al mapa general» crea
una copia temporal, la envia y conserva intactos los archivos locales. La carga
no se reintenta automaticamente, porque la API todavia no tiene idempotencia.
Tras hasta 30 s de espera, si sigue en proceso se avisa para actualizar luego.
El historial de captura local pertenece al dispositivo; el propietario central
se asigna al subir con la sesion activa. No se implemento una cola offline de
sincronizacion ni mapas descargados para uso sin red.

## Prueba local historica en telefono (23/10)

En esta prueba historica la API escuchaba solo en la PC, `http://127.0.0.1:8001`.
Para usarla desde un telefono conectado por USB con depuracion habilitada:

```powershell
& "$env:LOCALAPPDATA\Android\Sdk\platform-tools\adb.exe" reverse tcp:8001 tcp:8001
```

Instalar la APK de prueba, usar ese origen en Inicio y entrar con Google.
Para emulador tambien se admite `http://10.0.2.2:8001`.
Solo la variante debug admite HTTP en esos destinos locales; release exige
HTTPS. Para trabajar sin USB se necesita el dominio HTTPS del servicio alojado.
No se abrio el servidor a la red local ni se cambiaron reglas del firewall.

Validacion: pruebas Python de permisos/aislamiento/paginacion/localizacion,
cliente web, ensayo Edge con JWT sinteticos y API/SQLite reales, compilacion
Android y pruebas unitarias, incluidas PKCE RFC7636 y restricciones de origen.
La aceptacion de Google y renderizado del mapa en un telefono real se completo.
La aceptacion estatica de una captura nueva y su carga se completo el 25/11
contra Railway, despues de la correccion descrita al inicio. Ensayo vial pendiente.
Las pruebas locales de este registro historico no acreditaban aquel despliegue.
