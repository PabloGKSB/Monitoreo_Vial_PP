# Ensayo de anotacion, deshacer y exportacion

Fecha: 30/10/2026. Estado: **ejecutado y auditado**.
El [resultado real](RESULTADO_ANOTACION_2026_10_30.md) registra dos sesiones,
interfaz/burbuja, snapshots, hashes, lectura V0 y limitacion GPS.
Subtarea E3-02; evidencia candidata para T-09 y para parte del criterio T-07.

## Alcance

Ensayo funcional con el vehiculo detenido. Las etiquetas son marcas de prueba;
no representan baches o lomos reales ni sirven para medir precision del detector.
No reemplaza continuidad con pantalla bloqueada, bateria o validacion de terreno.
La captura local y el ZIP exportado se conservan fuera del repositorio publico.

## Secuencia propuesta

1. Comprobar conexion ADB y que no haya una captura activa. Registrar version de
   APK y nombre de sesion nuevo. Usar GPS disponible si se quiere comprobar
   tambien la lectura completa nativa; registrar su estado real.
2. Iniciar una captura nueva. Comprobar inicio y avance del contador.
3. Registrar una marca BACHE. Conservar captura de pantalla y copia de lectura
   del CSV de anotaciones: debe contener inicio y una marca de usuario.
4. Registrar LOMO_DE_TORO como segunda marca, en un instante posterior.
   Conservar evidencia de dos marcas en la misma sesion y una nueva copia CSV.
5. Deshacer la ultima marca una sola vez. Comprobar que queda BACHE y desaparece
   LOMO_DE_TORO; conservar copia CSV posterior y evidencia visible.
6. Finalizar la captura. Comprobar fin de sesion y estado COMPLETED del escritor.
7. Abrir el detalle y exportar el ZIP mediante la accion de la propia APK.
   Cancelar el selector de compartir si solo se necesita recuperar el ZIP por
   USB; no enviarlo a terceros ni subirlo a servicios publicos.
8. Recuperar una copia privada del ZIP, sin modificar datos del telefono.
   Calcular SHA-256 y comprobar CRC; identificar metadata, sensores y anotaciones.
9. Auditar las cuatro instantaneas (primera marca, dos marcas, deshacer y cierre)
   y el ZIP. Verificar ID comun, conservacion de la primera marca, ausencia de la
   segunda y mantenimiento de las marcas de inicio/fin y relojes coherentes.
10. Leer la misma copia en el V0/loader nativo y comprobar que reconoce el perfil,
    sensores, sesion cerrada y anotacion conservada. Registrar avisos de calidad;
    no ocultar un estado no evaluable ni presentar un punto manual como deteccion.

## Criterio de registro

El ZIP final por si solo no demuestra que existio una segunda marca ni que
Deshacer la elimino. Por eso se preservan instantaneas intermedias, version de APK
y secuencia observada. Si no pueden obtenerse, se registra el limite en lugar de
declarar una prueba completa.

El cierre de T-07 requiere ademas resolver documentalmente el contrato de entrega
capture-preview-2 frente al V1 previsto. El ensayo no implementa por si mismo V1.

| Comprobacion | Resultado |
| --- | --- |
| Conexion y version de APK | Comprobadas, APK 1.0/versionCode 1. |
| Una marca inicial conservada | Aprobada en ambas sesiones. |
| Dos marcas en la misma sesion | Aprobada con snapshot intermedio. |
| Deshacer elimina solo la segunda | Aprobada en interfaz y burbuja; inicio protegido sin marcas. |
| Cierre, ID y relojes coherentes | Aprobados; COMPLETED, desfase observado de anotaciones 1 ms. |
| ZIP exportado, CRC y SHA-256 | Aprobados en ambos ZIP exportados por la APK. |
| Lectura V0 e interpretacion de calidad | Aprobada la lectura; INVALID y bloqueo de deteccion por GPS sin fijaciones. |

La prueba acredita anotacion/exportacion. El recorrido georreferenciado nuevo,
el contrato V1 completo y la precision del detector no quedan aprobados por ella.
