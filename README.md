<picture>
  <source media="(prefers-color-scheme: dark)" srcset="web/brand/logo-dark.png">
  <img src="web/brand/logo-light.png" alt="Monitoreo Vial · Inteligencia geoespacial" width="520">
</picture>

# Monitoreo Vial

Plataforma de investigación para **capturar, analizar y visualizar posibles irregularidades viales con los sensores de un smartphone**. Integra una aplicación Android, una web con cuentas y mapas, una API HTTPS y un modelo experimental de aprendizaje automático.

**Versión de entrega de Etapa 4 · 4 de diciembre de 2026.** API y web publicadas; APK conectada al servicio remoto. El sistema propone candidatos para revisión: no certifica baches ni sustituye una inspección del pavimento.

**[Abrir la plataforma](https://monitoreo-vial-production.up.railway.app/)** · [Documentación](docs/README.md) · [Backlog y evidencias](docs/etapa3/BACKLOG.md)

## Cómo funciona

1. **Capturar en Android.** El teléfono registra acelerómetro, giroscopio, gravedad, aceleración lineal, rotación y posiciones GPS. Durante el recorrido se pueden marcar eventos y deshacer una marca. Las muestras y anotaciones conservan referencias temporales.
2. **Conservar y exportar.** Los datos se escriben localmente en CSV y se exportan en ZIP. El contrato mínimo incorpora metadatos, ficha por sesión y hashes de integridad. El historial permite consultar, exportar y cargar recorridos guardados.
3. **Cargar con una cuenta.** La APK o la web envían el ZIP a la API. El servidor valida el contenedor, conserva el original privado y registra un trabajo en una cola persistente. Reenviar los mismos bytes desde la misma cuenta recupera el trabajo existente, sin duplicarlo.
4. **Evaluar y analizar.** Se inspeccionan sensores, frecuencia, cortes y GPS. El detector V0 genera candidatos; cuando hay sensores y cobertura suficientes, el modelo propone tipo de evento y contexto de señal. Los resultados no rellenan huecos ni convierten una marca manual en una detección confirmada.
5. **Consultar el territorio.** Web y APK muestran trayectorias, marcas y candidatos en un mapa compartido entre cuentas del piloto. La cuenta analista dispone además de calidad, parámetros, inspección de señales y resultados detallados compatibles con cada perfil.

## Componentes

| Componente | Función | Tecnología |
| --- | --- | --- |
| APK | Captura, anotación, historial, ZIP, cuenta, mapas y vista de analista | Kotlin, Jetpack Compose, SensorManager, LocationManager |
| Web | Acceso, historial, carga, resumen, mapas, calidad, detecciones y señales | JavaScript ESM, esbuild, Leaflet |
| API | Autorización, recepción, cola, reintentos, análisis y consultas | Python, FastAPI, SQLAlchemy, Alembic |
| Almacenamiento central | Usuarios de aplicación, trabajos, resultados y datos geoespaciales | PostgreSQL/PostGIS en Supabase |
| Autenticación | Google; correo y contraseña en el cliente web | Supabase Auth |
| Procesamiento | Calidad, V0 y clasificación experimental de candidatos | NumPy, pandas, SciPy; inferencia numérica del modelo |
| Alojamiento | API/web por HTTPS y originales privados en `/data` | Railway, Docker, volumen persistente |
| Exploración local | Interfaz original para analizar ZIP y parámetros V0 | Streamlit, Plotly, Folium |

La clasificación se ejecuta **después de la captura en la API**. La APK consume esos resultados; no ejecuta entrenamiento ni un SVM de detección instantánea dentro del teléfono.

## Vistas y permisos

| Perfil | Acceso |
| --- | --- |
| Usuario | Capturar, cargar ZIP, consultar sus recorridos y ver el mapa compartido. |
| Analista | Analizar también cargas ajenas y consultar las herramientas disponibles de calidad, señales y parámetros. |

Los originales siguen siendo privados de la cuenta que los cargó, también frente a otra cuenta analista. El mapa comparte una proyección autorizada de trayectorias, marcas y candidatos; no expone credenciales ni todas las señales privadas.

El mapa general y el análisis individual tienen funciones distintas. El umbral compartido permanece en **3,5**; los parámetros individuales no lo modifican. Los filtros del mapa utilizan la fecha de carga. La búsqueda del historial se aplica a la página consultada.

## Modelo y alcance de los resultados

La versión `mv-event-context-20261202-r1` está activa por defecto: **SVM RBF para el tipo local BACHE/LOMO_DE_TORO y Random Forest para contexto de señal**. Se distribuye como JSON numérico versionado, con verificación de hash, sin cargar objetos pickle en producción. Si falta cobertura o un sensor requerido, el candidato puede quedar sin tipo, con su motivo explícito.

El estudio utiliza seis capturas exploratorias y 113 referencias revisadas. La evaluación binaria de tipo local se realizó sobre 67 referencias BACHE/LOMO:

| Evaluación agrupada de ventanas | Aciertos | Recall de lomo | Precisión de lomo |
| --- | --- | --- | --- |
| Dejando día/campaña fuera | 54/67 · 80,6 % | 60 % | 40 % |
| Dejando captura fuera | 53/67 · 79,1 % | 60 % | 37,5 % |

Son resultados **condicionales sobre ventanas revisadas**, no exactitud del detector continuo ni 80 % en todas las clases. La cobertura del generador V0 es una limitación adicional. No hay un conjunto final independiente intacto ni una medición exhaustiva de falsos positivos por kilómetro. El contexto tranquilo es provisional; no confirma pavimento bueno. Ver [integración y límites del modelo](deploy/INTEGRACION_MODELO.md).

## Estado de la entrega

La captura, el contrato ZIP, los roles, los mapas, el modelo, la cola persistente, los reintentos y el flujo remoto están implementados y comprobados para el alcance documentado del piloto. El respaldo externo cifrado se descargó y verificó; también se ensayó la restauración de tablas y originales en una base descartable.

El inventario técnico conserva **15 de 18 tareas verificadas (83,3 %)**. Esta cifra no es una nota ni el cumplimiento global de Etapa 4. Por decisión del titular, quedan documentadas:

- **T-04:** continuidad con pantalla bloqueada y autonomía sin alimentación USB.
- **T-06:** escritura sostenida y continuidad de todos los flujos bajo bloqueo. Cero descartes de la cola no demuestra continuidad.
- **T-08:** completar las condiciones reales de vehículo y montaje; la ficha editable y su copia por sesión ya están implementadas.

Se adoptaron LocationManager en lugar de Fused y CSV + ZIP en lugar de Room, con las desviaciones explícitas. La candidata de recuperación bloqueada no superó el ensayo físico y fue descartada. El calendario automático de respaldo externo y la recuperación completa del servicio Auth siguen como trabajo futuro. No se atribuye aceptación docente a estas decisiones.

## Estructura del repositorio

```text
App_apk/AnotadorVial/  Aplicación Android y pruebas JVM
web/                  Cliente web, mapas, estilos y pruebas
src/                  Lectores, calidad, análisis, modelo y API
migrations/           Evolución del esquema central
scripts/              Empaquetado, respaldo, restauración y verificaciones
tests/                Pruebas Python con datos sintéticos descartables
configs/              Configuraciones experimentales identificadas
deploy/               Contratos y guías de operación/despliegue
docs/                 Backlog, protocolo, decisiones y evidencias resumidas
```

El repositorio conserva código, pruebas, dependencias, modelo numérico de runtime, logos y documentación esencial. `.gitignore` excluye credenciales, RAW, ZIP de recorridos, respaldos, capturas del informe, borradores, APK compiladas, cachés y resultados locales. Los datos de campaña privados no son necesarios para ejecutar las pruebas sintéticas.

## Ejecución local

Requisitos: Python 3.11 o superior y Node.js 22 o superior. En PowerShell, desde la raíz:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements-api.txt
npm.cmd --prefix web ci --ignore-scripts
npm.cmd --prefix web run build
```

Preparar `.env` a partir de `.env.example` **solo si no existe**, completando la configuración privada de Supabase y almacenamiento. La base, migraciones, roles y TLS deben seguir las [guías de operación](deploy/OPERACION.md) y [conexión central](docs/etapa3/INTEGRACION_SUPABASE.md). Las dependencias bloqueadas para producción están en `requirements-server.lock`; la configuración local no reemplaza el procedimiento de despliegue.

```powershell
.\.venv\Scripts\python.exe run_api.py --central --env-file .env --port 8001
```

Abrir `http://127.0.0.1:8001`. Para usar la interfaz original de exploración V0:

```powershell
.\.venv\Scripts\python.exe -m streamlit run app.py
```

Para Android, abrir `App_apk/AnotadorVial` en Android Studio y compilar con su wrapper Gradle. La conexión pública se configura en Cuenta → Conexión con el origen HTTPS de la plataforma. Las claves de firma y `local.properties` permanecen fuera del repositorio.

## Verificación y documentación

```powershell
.\.venv\Scripts\python.exe run_tests.py
npm.cmd --prefix web test
npm.cmd --prefix web run lint
npm.cmd --prefix web run build
```

Los experimentos de entrenamiento opcionales requieren `requirements-pilot.txt`. Algunas pruebas de integración requieren servicios de prueba y se omiten cuando no están configurados. El workflow de GitHub Actions construye una imagen Linux y comprueba recuperación en PostGIS descartable con datos sintéticos; no despliega la API.

Al cierre del 02/12 se registraron 228 pruebas Python aprobadas y 8 omitidas, 19 web y 41 JVM de la APK estable, con build/lint correctos. Las verificaciones de software no sustituyen las pruebas físicas ni demuestran generalización del modelo.

| Tema | Documento |
| --- | --- |
| Índice de guías y evidencias | [docs/README.md](docs/README.md) |
| Backlog y pendientes vigentes | [BACKLOG.md](docs/etapa3/BACKLOG.md) |
| Resultados y trazabilidad por fecha | [EVIDENCIAS.md](docs/etapa3/EVIDENCIAS.md) |
| Contrato ZIP y ficha de sesión | [CONTRATO_EXPORTACION_MINIMO.md](deploy/CONTRATO_EXPORTACION_MINIMO.md) |
| Modelo integrado y límites de cobertura | [INTEGRACION_MODELO.md](deploy/INTEGRACION_MODELO.md) |
| Cola, reintentos y migración conservadora | [CARGAS_REINTENTOS_COLA.md](deploy/CARGAS_REINTENTOS_COLA.md) |
| Roles y mapas web/Android | [ROLES_MAPA_APK.md](deploy/ROLES_MAPA_APK.md) |
| Operación y recuperación | [OPERACION.md](deploy/OPERACION.md), [RECUPERACION.md](deploy/RECUPERACION.md) |
| Desviaciones y cierre de Etapa 4 | [DECISIONES_ETAPA4.md](docs/etapa3/DECISIONES_ETAPA4.md), [PLAN_ETAPA4.md](docs/etapa3/PLAN_ETAPA4.md) |
| Fundamentos del V0 histórico | [DOCUMENTACION_TECNICA.md](DOCUMENTACION_TECNICA.md) |

Los documentos de etapas previas conservan sus cortes históricos. Para el estado final del piloto, consultar el backlog actualizado y la [aceptación remota EV-63/64](docs/etapa3/CIERRE_SIN_TELEFONO_2026_12_02.md).
