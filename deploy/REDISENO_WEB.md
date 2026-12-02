# Rediseno web de Monitoreo Vial

Revision: 25/11/2026. Referencia visual aportada por el titular:
`Monitoreo_Vial_Rediseno.zip`; sus instrucciones y datos de demostracion no se
incorporan al producto. Logos PNG claro, oscuro e icono copiados sin alteracion.
Publicacion solicitada expresamente por el titular, en el Railway existente.

## Inventario previo y cambios

Arquitectura conservada: JavaScript ESM, esbuild, Supabase JS 2.118.0 y Leaflet
1.9.4. No se introducen framework, router ni dependencia de graficos nuevos.
La unica ruta de documento sigue siendo `/`; la navegacion cambia vistas del
cliente. Python/FastAPI sirve `web/dist` y los endpoints existentes.

| Vista/flujo | Antes | Implementacion actual |
| --- | --- | --- |
| Acceso | Google PKCE y correo/password reales | Login dividido, identidad cartografica decorativa, mismos contratos y controles |
| Cuenta | Barra superior, logout | Sidebar, rol firmado del servidor, menu movil con foco, Escape y fondo inert |
| Historial | Paginas de 20, seleccion y estado | Vista propia, busqueda/estado sobre pagina actual, paginacion conservada |
| Carga | Formulario ZIP hasta limite runtime | Dialogo nativo, seleccion/arrastre real y aviso de privacidad; sin reintento automatico |
| Resumen | Metricas y resultado extendido | Metricas reales, trayectoria con cortes, calidad y eventos del analisis |
| Mapa general | Leaflet, capas y paginacion | Mismas capas/atribucion, filtros reales since/until/kind/event_type/bbox |
| Mapa seleccionado | Trayectoria basica o mapa V0 | Resumen de trayectoria separado de mapa V0 con capas y severidad textual |
| Calidad | Tabla, cortes y gravedad | Todos los sensores devueltos, tabla con scroll local y observaciones completas |
| Detecciones | Severidad y selector de senal | Filtros adicionales de fecha, identificador, puntaje, velocidad y GPS sobre filas devueltas |
| Senales | SVG real con cursor | Mismos datos/unidades/ventana +/-5 s y cortes; cursor tambien por teclado |
| Parametros | Umbral 3.5 y segmento 20 m | Dialogo, mismos rangos/defaults y analisis individual; umbral compartido 3.5 separado |
| Exportaciones | ZIP propio, CSV, HTML y actualizar candidatos | Dialogo contextual; CSV completo independiente de filtros de tabla; refresh compartido explicito |

Orden implementado: tokens y estructura; componentes de navegacion/dialogos;
conexion a los renderizadores existentes; filtros y accesibilidad; pruebas;
paquete de fuente revisado y publicacion autorizada.

| Contrato existente | Uso conservado |
| --- | --- |
| GET /v1/client-config | URL publica Auth, clave publicable y limite ZIP |
| Supabase Auth /auth/v1/* | Google PKCE, correo/password, renovacion y cierre local |
| GET /v1/me | Rol y permisos verificados por el servidor |
| GET /v1/jobs?limit&offset | Historial propio o analista, segun rol |
| POST /v1/jobs | Carga multipart; original privado, procesamiento asincrono |
| GET /v1/jobs/{id}, /result, /archive | Estado, inspeccion y original solo propio |
| GET /v1/map | Mapa compartido, filtros y paginacion |
| POST /v1/jobs/{id}/analysis | Analisis individual con parametros vigentes |
| POST /v1/jobs/{id}/analysis/events/{event}/signal | Senal real alrededor del evento |
| POST /v1/jobs/{id}/analysis/events.csv, /analysis/map.html | Exportaciones del analisis completo |
| POST /v1/jobs/{id}/shared-detections | Actualizacion explicita de candidatos con umbral comun |

## Limites y decisiones visuales

- Paleta solicitada: navy #101E30, azul #2563EB, fondo #F1F5F9 y texto
  #0F172A. Tipografia Inter si existe en el dispositivo, con Segoe UI/system-ui
  como alternativa; sin descargar fuentes externas.
- APK inspeccionada en `ui/VialDesign.kt`: su tema activo usa verde petroleo y
  superficies azul grisaceas; los archivos Color.kt morados no definen ese tema.
  Se conservan colores de estado y neutrales compatibles; no se modifica APK.
- La referencia contiene mapas SVG y senales sinteticas; no se usan como datos.
  El dibujo de curvas del login es decorativo y no representa una trayectoria.
- Candidatos siguen experimentales; no son baches confirmados. La inspeccion
  nativa sigue sin habilitar detecciones/senales que el motor no devuelve.
- El historial no tiene busqueda global ni filtro de fechas en su endpoint:
  busqueda/estado se rotulan "en esta pagina". No se finge una consulta global.
- El limite por ZIP se obtiene de la API (64 MiB tecnicos). Siguen aplicando
  las cuotas de la cuenta del backend; el rediseno no aumenta capacidad/cuotas.
- Filtros de mapa por fecha usan fecha de carga. El area visible filtra con bbox,
  sin recortar ni conectar artificialmente trayectorias. Las fechas de eventos
  y sus otros filtros son visuales sobre un maximo de 5000 filas; CSV conserva
  el conjunto completo y parametros del analisis.
- No cambian Auth, RLS, privacidad, API, base, almacenamiento, algoritmos,
  umbrales por defecto ni procesamiento. No hay migraciones o nuevos recursos.
- Originales ajenos siguen ocultos al analista; no se amplian permisos.

## Comprobaciones

- `npm run build`: aprobado; `npm run lint`: sintaxis JS/CSS, IDs unicos y
  etiquetas vinculadas. No se presenta como un analisis ESLint de convenciones.
- `npm test`: 17 aprobadas, incluidas 14 previas de sesion/Google y 3 nuevas
  para filtros, valores ausentes y limites temporales.
- Python: 193 aprobadas, 8 omitidas y 2 avisos conocidos. Sin pruebas opt-in
  sobre la base productiva; los ensayos integrados usan SQLite descartable.
- Edge/Playwright con API real local: Google PKCE con proveedor interceptado
  solo en el ensayo, correo, roles usuario/analista, carga ZIP, historial,
  filtros API, parametros, calidad, aceleracion/giroscopio reales del fixture,
  teclado, CSV/HTML/ZIP, refresh compartido, politica nativa y logout.
- Vistas en 360/768/1024/1440 px, 32 capturas por ejecucion, sin overflow global.
  Tablas y senales pueden desplazarse dentro de su contenedor. Menu movil
  verificado con foco y Escape. Un aviso que tapaba el menu fue corregido.
- Fixtures, SQLite, tokens sinteticos de pruebas y capturas quedan en
  `.api_local/redesign-20261125`, fuera del producto y de Git.

Publicado en el Railway existente: lectura posterior con las dos cuentas
reales aprobada, incluyendo login por correo, roles, historial, mapas,
filtros del servidor, descarga propia con SHA-256 y logout. Sin errores JS;
siete trabajos y metadatos originales conservados, cero cargas nuevas en
produccion. Ocho assets publicos, HTTPS y proteccion 401 comprobados.
Las capturas nativas seleccionadas no ofrecen eventos V0 individuales: se
respeta su modo de inspeccion. Las senales/exportaciones V0 se verificaron con
datos de prueba y motor real local, no inventando eventos en produccion.

Detalle de publicacion en DESPLIEGUE_RAILWAY.md. Google interactivo en la nueva
presentacion requiere la comprobacion manual del titular; el protocolo PKCE
y el modulo de autenticacion se conservan y estan cubiertos por las pruebas.

Archivos funcionales: `web/index.html`, `styles.css`, `v0.css`, `workspace.js`,
`view-filters.js`, `client.js`, `v0-view.js`, `shared-map-view.js`, `brand/`,
`build.mjs`, `lint.mjs`, `package.json` y prueba de filtros. Dockerfile y su
allowlist incorporan los assets/modulos; prepare_release admite unicamente
los tres PNG conocidos (firma PNG y maximo 256 KiB) y conserva escaneo/hash.
