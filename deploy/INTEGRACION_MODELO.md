# Modelo predictivo en API, web y APK

## Actualizacion de entrega al 04/12/2026

El modelo sigue activo por defecto y con los mismos pesos. Posteriormente al
primer paquete aislado se publico la cola con0003; despliegue vigente
`af952505-b23f-41a1-866a-47412bd9275f`. APK instalada y comprobada con Google,
mapa y reenvio real por4G. La [aceptacion EV-63/64](../docs/etapa3/CIERRE_SIN_TELEFONO_2026_12_02.md)
y el [contrato de cola](CARGAS_REINTENTOS_COLA.md) registran ese cierre.
Las menciones inferiores a instalacion/cola pendientes corresponden al primer
corte del modelo, conservado como antecedente. No cambiaron las metricas ni
los limites cientificos por publicar o integrar el repositorio.

## Primer paquete publicado y funcionamiento

02/12/2026. **Publicado en Railway y activo por defecto** al procesar una
carga o actualizar sus candidatos. Despliegue
`1ae5f99d-1224-4e62-a6c0-cbb4ec217410`, SUCCESS, autorizado expresamente.
`/health` publico confirma enabled=true y la version esperada. APK nueva
compilada; instalacion pendiente porque ADB no detecta telefono.

Version: `mv-event-context-20261202-r1`. SVM aumentado para proponer
`BACHE`/`LOMO_DE_TORO` y Random Forest previo para contexto de senal.
Los pesos son un JSON numerico con SHA-256 fijo; se comprobo equivalencia
con los originales: 867 vectores SVM y 960 RF, mismas clases. No requiere
scikit-learn/joblib en el servidor ni incluye ZIP, cuentas o credenciales.

## Flujo y compatibilidad

1. V0 conserva su umbral compartido 3,5, controles de calidad y GPS.
2. El modelo procesa los candidatos localizados, hasta el limite existente
   de 5.000. No reemplaza la presencia, ubicacion o intensidad de V0.
3. Para traducir el pico automatico a la referencia de entrenamiento se usa
   `centro = pico - mu_entrenamiento`; el ajuste final tiene mu=-2 s.
   La ventana equivalente abarca desde pico-2 hasta pico+6 s: postcaptura.
4. Solo admite el perfil nativo `capture-preview-2`: aceleracion lineal en
   m/s2, gravedad medida, giro rad/s, relojes normalizados y velocidad GPS
   medida en km/h. Filtra bloques continuos, no a traves de cortes.
5. Si falta un sensor, cobertura temporal, GPS o el modelo, conserva el
   candidato sin tipo y declara el motivo. Nunca inventa NORMAL ni un tipo.

`GET /v1/jobs/{job_id}/predictions` entrega clasificaciones ya calculadas:
propietario y analista mantienen su visibilidad actual; otro usuario normal
recibe 404 y sin sesion 401. La actualizacion sigue en el POST existente
`/shared-detections`, exclusivo del analista. No se recalculan todos los
originales al consultar el mapa ni se modifica el resultado de inspeccion.
Las cargas anteriores necesitan actualizar candidatos para obtener el modelo.
`/health` informa `prediction_model.enabled=true` y la version cargada;
rechaza el arranque saludable si no puede verificar el artefacto requerido.

`/v1/map` mantiene `event_type=POSSIBLE_POTHOLE` para compatibilidad y agrega
`properties.classification`: estado, tipo propuesto, contexto, version y
estado experimental. Omite features, scores internos, ventanas, identidades
y diagnosticos privados. Las marcas manuales siguen siendo marcas manuales.

Web y mapa embebido de APK comparten presentacion: rojo posible bache,
violeta posible lomo y gris anomalia V0 sin tipo. El panel de analista de
APK consulta las predicciones y permite actualizar el mapa. El umbral
individual sigue separado del comun. No hay entrenamiento ni SVM nativo en
Android. No es preciso agregar variables para activar el modelo; el valor
explicito `VIAL_EXPERIMENTAL_CLASSIFIER=0` queda solo como corte operativo.

## Evidencia y limite del recorrido automatico

La clasificacion de referencias de entrenamiento evaluada por grupos obtuvo
54/67=80,6% por campana y53/67=79,1% por captura. Recuperacion de lomos60%,
precision40%/37,5%. Es clasificacion binaria condicional, no exactitud del
detector continuo. Quietud de contexto sigue siendo un proxy provisional.

El ensayo de alineacion uso modelos fuera del grupo y genero candidatos
antes de asociarlos con las referencias:16/67 referencias asociadas; ninguna
era lomo. Con reloj traducido13/16 correctas por campana y15/16 por captura;
se conservan las51 sin candidato en el denominador del estudio. En las tres
capturas nativas solo2/37 referencias quedaron asociadas. No se presenta ese
subconjunto como un80% de cobertura del recorrido ni como FP/km medido.
Cambiar el centro no resuelve las omisiones del generador V0. El modelo se
integra y ejecuta, pero esa limitacion sigue pendiente y visible.

## Publicacion

La copia de trabajo incluye tambien cola durable/migracion0003 pendientes.
Para publicar este modelo se preparo un paquete separado sobre la fuente
publicada del25/11: preserva byte a byte base, autenticacion, lector, politica
de calidad, dependencias y configuracion V0. Solo incorpora modelo, endpoint
de lectura, proyeccion y presentacion. No requiere migracion0003 ni modifica
RLS/secretos. El paquete y la APK estan en `.api_local/model-integration-20261202`.
Publicacion aprobada por el titular: "Si, publicar el modelo activo".
Build de contenedor en Railway y salud/recursos web aprobados; rutas privadas
401 sin sesion, pesos/fuente/volumen no expuestos. Sin cargas nuevas ni
reprocesamiento de originales en produccion durante la verificacion. Ocho
assets principales200 y bundle de mapa identico al construido/revisado.
Config14 variables, volumen5GB y limites1CPU/1GB conservados. Version previa
68830780-afb5-47ac-836a-cb6197f2d204 disponible para rollback. Instalar APK
nueva y actualizar candidatos de las cargas antiguas cuando se requiera.
