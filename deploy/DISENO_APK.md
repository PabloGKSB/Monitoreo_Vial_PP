# Diseño de la aplicación Android

Revisión local del 23 de octubre de 2026, a partir de seis capturas facilitadas
por el titular. Las fotos permanecen en `.api_local/design-references`, fuera
del repositorio y del paquete de despliegue.

## Navegación y jerarquía

Cuatro destinos principales: Inicio, Mapa, Recorridos y Cuenta. Eventos se abre
desde Recorridos; el espacio de Analista, desde Cuenta, únicamente cuando la
API concede ese permiso. Volver lleva a la sección de origen de esas vistas.

Inicio prioriza nombre, estado resumido de sensores/GPS e inicio de captura.
Los estados detallados del dispositivo y de la adquisición se despliegan bajo
demanda. La captura sin conexión y los controles de registro, deshacer y cierre
conservan su comportamiento. El nombre del archivo se conserva íntegro; las
listas muestran un nombre legible y la fecha, sin repetir identificadores largos.

El detalle coloca «Subir al mapa» y la exportación antes de la calidad técnica.
La explicación del alcance compartido permanece junto al botón de subida.
Los metadatos, avisos y exportación CSV siguen disponibles en desplegables.

Cuenta reúne acceso Google, sesión, preferencias, conexión y diagnóstico del
dispositivo. La dirección del servidor queda dentro de Conexión. Los avisos de
error muestran una cabecera breve con detalle desplegable; las confirmaciones
de sesión ya no se repiten en cada pantalla.

Analista ofrece un selector de recorridos con búsqueda, parámetros desplegables,
resumen y acceso a señales. El cambio es de presentación: no modifica los
permisos del servidor ni los parámetros comunes del mapa comunitario.

## Apariencia y mapa

`ui/VialDesign.kt` centraliza la paleta verde petróleo y azul profundo, temas
claro/oscuro, tipografía, tarjetas y símbolos vectoriales. No añade librerías
ni imágenes externas. Respeta la escala de texto del dispositivo.

El mapa conserva los posibles baches experimentales en rojo, marcas manuales
en naranja y recorridos azules. Los contadores sustituyen los párrafos repetidos;
la información de evaluación y limitaciones se abre con el icono de información.
El alto se adapta al espacio disponible. Se mantienen el aislamiento del WebView,
la ausencia de credenciales y puentes JavaScript y el Referer de teselas por origen.

Si los recursos del mapa no cargan, se presenta un estado de conexión y un botón
Reintentar. La prueba local necesita mantener el enlace USB `adb reverse`; al
desconectar el teléfono puede perderse ese enlace aunque la sesión siga abierta.

## Verificación

APK compilada y 30 pruebas unitarias aprobadas. Revisión directa en el teléfono
de Inicio claro/oscuro, listas de recorridos y eventos, acción de subida visible,
acceso Google, información del mapa y conexión plegada; se restauró el tema del
titular. No se iniciaron capturas ni se enviaron archivos durante esa revisión.

Las dos pruebas de instrumentación compilaron, pero su ejecución no terminó:
se interrumpió y el segundo intento alcanzó el límite de 180 segundos. No se
registran como aprobadas. Se completó la revisión visual mediante ADB sobre la
propia aplicación. El mapa con sesión y el espacio de analista requieren una
nueva aceptación tras iniciar sesión; la actualización no conserva tokens.
Los resultados y capturas quedan en `.api_local/design-review`.

No se cambia la base de datos, no se sube código a GitHub ni se despliega Railway.
