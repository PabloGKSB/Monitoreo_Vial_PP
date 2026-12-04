# Acceso con Google

Preparado localmente el 18 de octubre de 2026. La consulta de solo lectura a
`/auth/v1/settings` del proyecto confirma `external.google=true` y
`external.email=true`. Esto no comprueba el Client Secret ni acredita un
inicio de sesion real con Google. No se modificaron recursos remotos.

La interfaz mantiene el acceso por correo y agrega «Continuar con Google».
El flujo web usa OAuth con PKCE: Google vuelve a Supabase y Supabase devuelve
un codigo de un solo uso a la raiz de nuestra aplicacion. El cliente lo canjea
y pasa la sesion al cliente habitual; la API sigue verificando JWT de Supabase.
El codigo y los errores del proveedor se quitan de la URL antes del canje.

Los tokens y el usuario se mantienen en memoria. Solo el verificador PKCE y
la hora del intento se conservan temporalmente en sessionStorage de la
pestana. Caducan a los diez minutos y se eliminan al terminar el retorno,
fallar o iniciar otro intento. Si se abandona Google, el navegador elimina
sessionStorage al cerrar la pestana; la aplicacion descarta valores vencidos
cuando se intentan utilizar. No se usa localStorage ni se guarda el secreto
OAuth en el repositorio, frontend o configuracion publica de la API.

Antes de probar, configurar en Supabase Auth Site URL y Redirect URLs con el
origen exacto que se usara, incluido `/` final para el retorno. Para desarrollo,
autorizar solo el origen local usado realmente, por ejemplo
`http://127.0.0.1:8001/`; al publicar, agregar el origen HTTPS de Railway.
En Google, el callback autorizado es el que muestra el proveedor en Supabase:
`https://<project-ref>.supabase.co/auth/v1/callback`. No confundir ambos retornos.
Si Google esta en modo de pruebas, agregar las cuentas del piloto como usuarios
de prueba en Google Auth Platform. El Client Secret se guarda solo en Supabase.

Validacion manual pendiente con el titular de la cuenta Google:

1. Entrar con Google desde el navegador y verificar `/v1/me` e historial propio.
2. Para una cuenta existente con el mismo correo confirmado, comparar el UUID
   del usuario antes y despues; no basta con comparar el correo visible.
   Un correo diferente puede crear otro usuario: no se migran datos ni se
   fusionan cuentas de forma improvisada.
3. Cerrar sesion, comprobar que desaparece el historial y volver a entrar.
4. Cancelar en Google, repetir el acceso y comprobarlo en telefono.

Los tests automatizados usan el SDK instalado y respuestas sinteticas para
comprobar el desafio PKCE, canje, limpieza y ausencia de tokens en Web Storage;
no equivalen a esta aceptacion real. La integracion nativa del APK es otra tarea.

Validacion local realizada: `npm.cmd --prefix web test` (14 pruebas aprobadas)
y `npm.cmd --prefix web run build` (compilacion aprobada). Un ensayo en Edge
con respuestas sinteticas comprobo retorno PKCE, transferencia de sesion al
cliente habitual, consulta de identidad e historial simulado, cierre de sesion,
recarga, acceso por correo y ancho de telefono sin desbordamiento. No utilizo
Google real ni modifico Supabase. Evidencia privada local:
`.api_local/deploy/google-browser-report.json`.

Referencias: [Google](https://supabase.com/docs/guides/auth/social-login/auth-google),
[PKCE](https://supabase.com/docs/guides/auth/sessions/pkce-flow),
[vinculacion de identidades](https://supabase.com/docs/guides/auth/auth-identity-linking).
