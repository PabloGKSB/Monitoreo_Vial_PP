# Documentacion del repositorio

La seleccion conserva codigo reproducible, pruebas, contratos, operacion y
evidencias resumidas. Los datos del telefono, credenciales, capturas originales,
respaldos, resultados generados y entregas Word/PDF permanecen fuera de Git.

## Lectura principal

| Necesidad | Documento |
| --- | --- |
| Instalar y ejecutar el sistema | [README general](../README.md) |
| Entender el procesamiento V0 y sus limites | [Documentacion tecnica](../DOCUMENTACION_TECNICA.md) |
| Estado de tareas y avance verificable | [Backlog de etapa 3](etapa3/BACKLOG.md) |
| Resultados, pruebas y retroalimentacion | [Evidencias de etapa 3](etapa3/EVIDENCIAS.md) |
| Entradas, tiempos, respuestas y errores de API | [Contrato de inspeccion](etapa3/CONTRATO_API.md) |
| Bloqueo por calidad y tratamiento de cortes | [Politica de calidad](etapa3/POLITICA_CALIDAD.md) |
| Permisos y mapa compartido | [Roles y mapa web/Android](../deploy/ROLES_MAPA_APK.md) |
| Integracion del analizador con la web | [Integracion V0](../deploy/INTEGRACION_V0.md) |
| Acceso Google | [Configuracion y aceptacion](../deploy/ACCESO_GOOGLE.md) |
| Estado real del alojamiento | [Preparacion de Railway](../deploy/DESPLIEGUE_RAILWAY.md) |
| Instalar y operar el servicio | [Despliegue](../deploy/README.md), [respaldos](../deploy/OPERACION.md) y [recuperacion](../deploy/RECUPERACION.md) |
| Ensayo real de anotacion/deshacer/exportacion | [Resultado del 30/10](etapa3/RESULTADO_ANOTACION_2026_10_30.md) |
| Continuidad con pantalla encendida y bloqueada | [Ensayo del 22/11](etapa3/ENSAYO_CONTINUIDAD_2026_11_22.md) |

## Referencias necesarias

`etapa2/` conserva la linea base, los contratos de captura, el protocolo y los
incrementos/evaluaciones que sustentan las evidencias actuales. Son documentos
fechados: sus pendientes historicos se contrastan con etapa3 y deploy.
Los diagramas existentes del V0 y de la propuesta de etapa 2 conservan ese
alcance historico; no representan por si solos toda la plataforma actual.

Se excluyen parches ya aplicados y duplicados del codigo actual, comprobantes
visuales generados, ajustes del IDE, borradores del informe y agendas del dia.
Los diagramas nuevos revisados pueden incorporarse en `docs/diagramas/`.

## Preparacion de cambios

Antes de agregar archivos, revisar `git status --short` y la seleccion exacta.
El .gitignore define una lista explicita de documentacion. Los archivos ignorados
no se borran del equipo. Retirar archivos del indice con `git rm --cached` tampoco
los borra localmente ni elimina sus versiones de commits anteriores.

La preparacion del repositorio no equivale a commit, push ni despliegue. El
archivo `deploy/release-files.txt` selecciona el paquete del servidor; el
repositorio completo conserva ademas el proyecto Android y sus pruebas.
