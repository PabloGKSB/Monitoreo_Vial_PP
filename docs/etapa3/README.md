# Etapa 3: mejoras, pruebas y validacion preliminar

Inicio de la revision: 2026-10-09. Entrega: **2026-10-30**, segun Pablo.
Responsable del proyecto: Pablo Javier Gomez Quidel.

| Documento | Uso |
|---|---|
| [Backlog](BACKLOG.md) | Inventario de 26 HU y 18 T, criterios de cierre, porcentaje de implementacion y subtareas de Etapa 3. |
| [Evidencias](EVIDENCIAS.md) | Fuentes inspeccionadas, pruebas y limitaciones que sustentan los estados. |
| [Plan de trabajo](PLAN_TRABAJO.md) | Prioridades, dependencias, fechas y evidencias para los seis criterios de la rubrica. |
| [Ensayo real del 30/10](RESULTADO_ANOTACION_2026_10_30.md) | UI y burbuja, marcas/deshacer/ZIP/V0 e integridad; T-09 verificada y limitacion GPS registrada. |
| [Contrato de API](CONTRATO_API.md) | Perfiles ZIP, relojes, endpoints, estados, limites y ejecucion local. |
| [Revision de API local](REVISION_API_LOCAL.md) | Resultado del ZIP real, comprobaciones y siguientes pasos de revision. |
| [Politica de calidad](POLITICA_CALIDAD.md) | Bloqueo INVALID, continuidad, cobertura GPS y significado de no evaluado. |
| [Integracion Supabase](INTEGRACION_SUPABASE.md) | Conexion real del 16/10, migraciones PostGIS, rol backend, JWT, permisos y limites de validacion. |
| [Cuentas y cliente web](VALIDACION_CUENTAS_CLIENTE.md) | Dos cuentas confirmadas, prueba ZIP integrada, navegador, cuotas, respaldo y limites de despliegue. |
| [Contexto inicial](CONTEXTO_ETAPA_3.md) | Nota historica del 28/09; su tabla de proveedores y pendientes no es una evaluacion actual. |

El borrador del informe, su generador, la agenda del dia y los Word/PDF quedan
locales, fuera de Git. El repositorio conserva aqui el backlog, los contratos,
los resultados y las evidencias esenciales para revisar el trabajo.

El corte del 10/10 reconoce 6 tareas con implementacion tecnica verificada,
9 parciales y 3 pendientes: **6/18 = 33,3 %**. El umbral de referencia del
50 % requiere 9 tareas verificadas. Este recuento local usa las tareas originales
de [Etapa 2](../etapa2/BACKLOG.md), heredadas de Etapa 1, y criterios operativos
explicitos. No es una calificacion academica ni aceptacion completa de las HU.

El 30/10 Pablo transcribio la retroalimentacion de Etapa 2: valoracion positiva
y nota 7.0, sin correcciones especificas. Se registra en EVIDENCIAS.md; las
mejoras internas no se atribuyen al profesor.

El primer incremento implementa la API local de inspeccion y mapa, accesible en
el puerto configurado (8000 por defecto; revision del 10/10 en 8001) mientras
el servidor este activo. E3-03/E3-04 estan verificadas. Desde el 16/10,
`monitoreo-vial` esta conectado: migraciones, PostGIS, rol backend y operaciones
del repositorio comprobados en la instancia real con rollback (EV-15).
Cuentas Auth y cliente web quedaron verificados en EV-16 con dos identidades
reales y ZIP propio. T-16 pasa a verificada: **7/18 = 38,9 %**, ocho parciales y
tres pendientes. T-17 sigue parcial por despliegue, idempotencia y cola durable.
Actualizacion del 30/10: TLS completo y restauracion sintetica PostGIS fueron
aprobados el 18/10; Google, roles, mapa compartido y APK evolucionaron el 23/10;
Railway quedo preparado el 25/10, sin publicacion. Persisten pendientes de
respaldo completo, idempotencia, cola durable, filtros y aceptacion integrada.
EV-17 a EV-23 actualizan esos incrementos y las pruebas nuevas del 30/10.
El ensayo fisico del 30/10 verifica T-09/E3-02: **8/18 = 44,4 %**, siete
parciales y tres pendientes. T-07 sigue parcial por el contrato V1. Los dos ZIP
de ensayo conservaron marcas y relojes; el V0 bloqueo deteccion por GPS sin
fijaciones. Este resultado no acredita un recorrido georreferenciado nuevo.

Revision del 22/11 (Etapa 4): T-12 y T-11 quedaron verificadas el 14/11,
por lo que el avance en ese corte era **10/18 = 55,6 %**, seis parciales y dos
no evidenciadas. El [ensayo de continuidad del 22/11](ENSAYO_CONTINUIDAD_2026_11_22.md)
completa el diagnostico estacionario E3-12, pero reproduce cortes de sensores/GPS
con pantalla bloqueada. T-04/T-06 siguen parciales. Supabase fue reactivado y
la API local responde; Railway conserva su preparacion, sin despliegue operativo.

Actualizacion 30/11: Railway ya funciona desde el 25/11 (EV-28/29). El
incremento EV-43 incorpora contrato minimo/ficha, filtros APK y cola/reintentos
locales. EV-44 verifica captura/exportacion/ficha en telefono y cierra T-18 con
mapa/filtros reales (11/18 en ese corte). EV-45 verifica recuperacion y adopcion
de CSV + ZIP/contrato minimo: **13/18 = 72,2 % tecnico**, cuatro parciales y una
no evidenciada. No es el porcentaje global de Etapa 4. Esta revision no despliega
el incremento del servidor ni repara continuidad bloqueada. Ver
[detalle y limites](AVANCE_BACKLOG_2026_11_30.md).
