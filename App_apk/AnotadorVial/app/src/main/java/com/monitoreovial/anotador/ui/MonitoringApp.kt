package com.monitoreovial.anotador.ui

import android.content.ClipData
import android.Manifest
import android.net.Uri
import androidx.activity.compose.rememberLauncherForActivityResult
import androidx.activity.result.contract.ActivityResultContracts
import android.content.Context
import android.content.Intent
import android.hardware.Sensor
import android.hardware.SensorManager
import android.os.Environment
import android.os.SystemClock
import android.provider.Settings
import android.widget.Toast
import androidx.activity.compose.BackHandler
import androidx.compose.foundation.background
import androidx.compose.foundation.rememberScrollState
import androidx.compose.foundation.verticalScroll
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.automirrored.filled.ArrowBack
import androidx.compose.material.icons.automirrored.filled.List
import androidx.compose.material.icons.filled.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.ui.Alignment
import androidx.compose.ui.draw.rotate
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.platform.testTag
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp
import androidx.core.content.FileProvider
import androidx.lifecycle.Lifecycle
import androidx.lifecycle.LifecycleEventObserver
import androidx.compose.ui.platform.LocalLifecycleOwner
import com.monitoreovial.anotador.*
import com.monitoreovial.anotador.central.CentralSession
import com.monitoreovial.anotador.central.CentralAccountPanel
import com.monitoreovial.anotador.central.CentralMapPanel
import com.monitoreovial.anotador.central.CentralAnalystPanel
import com.monitoreovial.anotador.capture.CaptureState
import com.monitoreovial.anotador.capture.GpsAccess
import com.monitoreovial.anotador.capture.CaptureSchema
import com.monitoreovial.anotador.capture.ImuArchive
import com.monitoreovial.anotador.history.SavedEvent
import com.monitoreovial.anotador.history.SavedTrip
import com.monitoreovial.anotador.history.TripHistory
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.CancellationException
import kotlinx.coroutines.delay
import kotlinx.coroutines.launch
import kotlinx.coroutines.withContext
import org.json.JSONObject
import java.io.File
import java.text.SimpleDateFormat
import java.util.Date
import java.util.Locale

private val Good = Color(0xFF16805D)
private val Amber = Color(0xFFA56500)
private data class SensorInfo(val name: String, val available: Boolean, val deviceName: String)

@OptIn(ExperimentalMaterial3Api::class)
@Composable
fun MonitoringApp() {
    val context = LocalContext.current
    val prefs = remember { context.getSharedPreferences("monitoring_ui", Context.MODE_PRIVATE) }
    var dark by rememberSaveable { mutableStateOf(prefs.getBoolean("dark", false)) }
    SideEffect {
        (context as? android.app.Activity)?.let { activity ->
            androidx.core.view.WindowCompat.getInsetsController(activity.window, activity.window.decorView).apply {
                isAppearanceLightStatusBars = !dark
                isAppearanceLightNavigationBars = !dark
            }
        }
    }
    var overlay by rememberSaveable { mutableStateOf(prefs.getBoolean("overlay", true)) }
    var overlayPermission by remember { mutableStateOf(Settings.canDrawOverlays(context)) }
    var gpsEnabled by rememberSaveable { mutableStateOf(GpsAccess.requested(context)) }
    var gpsReadiness by remember { mutableStateOf(GpsAccess.readiness(context)) }
    var pendingGpsStart by rememberSaveable { mutableStateOf(false) }
    var gpsPermissionReturned by rememberSaveable { mutableStateOf(false) }
    var gpsWarning by rememberSaveable { mutableStateOf<String?>(null) }
    var tab by rememberSaveable { mutableIntStateOf(0) }
    var selectedPath by rememberSaveable { mutableStateOf<String?>(null) }
    var refresh by remember { mutableIntStateOf(0) }
    var history by remember { mutableStateOf<List<SavedTrip>>(emptyList()) }
    var loading by remember { mutableStateOf(true) }
    var loadError by remember { mutableStateOf<String?>(null) }
    var actionError by remember { mutableStateOf<String?>(null) }
    var annotating by rememberSaveable { mutableStateOf(false) }
    var confirmingStop by rememberSaveable { mutableStateOf(false) }
    var elapsed by remember { mutableLongStateOf(0) }
    val scope = rememberCoroutineScope()
    LaunchedEffect(CentralSession.analyst) { if (!CentralSession.analyst && tab == 5) tab = 0 }
    val active = SesionActual.activa
    val capture = CaptureState.snapshot
    val documents = remember { context.getExternalFilesDir(Environment.DIRECTORY_DOCUMENTS) }
    val sensors = remember {
        val manager = context.getSystemService(Context.SENSOR_SERVICE) as SensorManager
        listOf("Acelerómetro" to Sensor.TYPE_ACCELEROMETER, "Giroscopio" to Sensor.TYPE_GYROSCOPE,
            "Gravedad" to Sensor.TYPE_GRAVITY, "Aceleración lineal" to Sensor.TYPE_LINEAR_ACCELERATION,
            "Vector de rotación" to Sensor.TYPE_ROTATION_VECTOR).map { (name, type) ->
            val sensor = manager.getDefaultSensor(type)
            SensorInfo(name, sensor != null, sensor?.name ?: "No disponible")
        }
    }
    val owner = LocalLifecycleOwner.current
    DisposableEffect(owner) {
        val observer = LifecycleEventObserver { _, event ->
            if (event == Lifecycle.Event.ON_RESUME) {
                overlayPermission = Settings.canDrawOverlays(context)
                gpsReadiness = GpsAccess.readiness(context)
                refresh++
            }
        }
        owner.lifecycle.addObserver(observer)
        onDispose { owner.lifecycle.removeObserver(observer) }
    }
    LaunchedEffect(active, SesionActual.tiempoInicioElapsed) {
        if (active) { tab = 0; selectedPath = null }
        while (SesionActual.activa) {
            elapsed = SystemClock.elapsedRealtime() - SesionActual.tiempoInicioElapsed
            delay(500)
        }
        annotating = false
        confirmingStop = false
    }
    LaunchedEffect(refresh, active, capture.busy) {
        loading = true
        loadError = null
        val excluded = SesionActual.archivo.takeIf { active || capture.busy }
        try {
            history = withContext(Dispatchers.IO) {
                TripHistory.load(documents ?: error("Almacenamiento no disponible"), excluded)
            }
        } catch (cancelled: CancellationException) { throw cancelled }
        catch (error: Exception) { loadError = error.message ?: "No se pudo cargar el historial" }
        finally { loading = false }
    }
    val selected = history.firstOrNull { it.file.absolutePath == selectedPath }
    fun startCapture(includeGps: Boolean) {
        if (SesionActual.activa || CaptureState.snapshot.busy || CaptureState.exporting) return
        actionError = null
        if (SesionActual.finalizada) limpiarParaNuevoRecorrido()
        if (!iniciarNuevaSesion(context, SesionActual.nombreBase, gpsRequested = includeGps)) actionError = "No se pudo iniciar el recorrido"
        else if (overlay && Settings.canDrawOverlays(context)) iniciarOverlayService(context)
    }
    val locationPermission = rememberLauncherForActivityResult(ActivityResultContracts.RequestMultiplePermissions()) {
        gpsReadiness = GpsAccess.readiness(context)
        gpsPermissionReturned = true
    }
    LaunchedEffect(pendingGpsStart, gpsPermissionReturned) {
        if (pendingGpsStart && gpsPermissionReturned) {
            while (!CaptureState.uiVisible) delay(100)
            if (pendingGpsStart) {
                pendingGpsStart = false
                gpsPermissionReturned = false
                gpsReadiness = GpsAccess.readiness(context)
                if (gpsReadiness == "Disponible") startCapture(true) else gpsWarning = gpsReadiness
            }
        }
    }
    fun requestStart() {
        gpsReadiness = GpsAccess.readiness(context)
        when {
            !gpsEnabled -> startCapture(false)
            !GpsAccess.precise(context) -> {
                pendingGpsStart = true
                gpsPermissionReturned = false
                locationPermission.launch(arrayOf(Manifest.permission.ACCESS_FINE_LOCATION, Manifest.permission.ACCESS_COARSE_LOCATION))
            }
            gpsReadiness != "Disponible" -> gpsWarning = gpsReadiness
            else -> startCapture(true)
        }
    }
    BackHandler(selectedPath != null || tab != 0) {
        if (selectedPath != null) selectedPath = null else tab = when (tab) { 2 -> 1; 5 -> 3; else -> 0 }
    }
    fun export(trip: SavedTrip) {
        if (CaptureState.exporting || (trip.file == SesionActual.archivo && (active || capture.busy))) return
        scope.launch {
            CaptureState.exporting = true
            actionError = null
            try {
                val file = withContext(Dispatchers.IO) {
                    if (trip.imuDirectory.isDirectory) {
                        val output = File(trip.file.parentFile, "${trip.imuDirectory.name}_${System.currentTimeMillis()}.zip")
                        ImuArchive.create(trip.imuDirectory, trip.file, output)
                        output
                    } else trip.file
                }
                val uri = FileProvider.getUriForFile(context, "com.monitoreovial.anotador.fileprovider", file)
                val intent = Intent(Intent.ACTION_SEND).setType(if (file.extension == "zip") "application/zip" else "text/csv")
                    .putExtra(Intent.EXTRA_STREAM, uri).addFlags(Intent.FLAG_GRANT_READ_URI_PERMISSION)
                intent.clipData = ClipData.newUri(context.contentResolver, "Recorrido", uri)
                context.startActivity(Intent.createChooser(intent, "Exportar recorrido"))
            } catch (cancelled: CancellationException) { throw cancelled }
            catch (error: Exception) { actionError = error.message ?: "No se pudo exportar" }
            finally { CaptureState.exporting = false }
        }
    }
    fun uploadCentral(trip: SavedTrip) {
        if (CentralSession.busy || CaptureState.exporting) return
        if (CentralSession.userId == null) { actionError = "Inicia sesión en Inicio antes de subir un ZIP"; return }
        if (!trip.imuDirectory.isDirectory) { actionError = "Este registro solo contiene anotaciones; no tiene una captura de sensores para subir"; return }
        scope.launch {
            var temporary: File? = null
            actionError = null
            try {
                CaptureState.exporting = true
                val archive = withContext(Dispatchers.IO) {
                    ImuArchive.createTemporary(trip.imuDirectory, trip.file, context.cacheDir)
                        .also { temporary = it }
                }
                CaptureState.exporting = false
                CentralSession.upload(archive)
            } catch (cancelled: CancellationException) { throw cancelled }
            catch (_: Exception) { actionError = "No se pudo preparar la carga. El recorrido local se conserva." }
            finally { CaptureState.exporting = false; temporary?.delete() }
        }
    }
    VialTheme(dark) {
        Scaffold(
            containerColor = MaterialTheme.colorScheme.background,
            topBar = { TopAppBar(
                title = { Text(if (selectedPath != null) "Tu recorrido" else when (tab) {
                    1 -> "Recorridos"; 2 -> "Eventos"; 3 -> "Tu cuenta"; 4 -> "Mapa vial"; 5 -> "Análisis"; else -> "Monitoreo Vial"
                }, style = MaterialTheme.typography.titleLarge) },
                navigationIcon = {
                    if (selectedPath != null) ToolButton("Volver", Icons.AutoMirrored.Filled.ArrowBack) { selectedPath = null }
                    else Box(Modifier.padding(start = 16.dp, end = 8.dp)) { VialIconTile(RouteSymbol, Modifier.size(34.dp)) }
                },
                actions = {
                    if (selectedPath == null && (tab == 1 || tab == 2)) ToolButton("Actualizar", Icons.Default.Refresh) { refresh++ }
                    if (tab != 3) ToolButton("Mi cuenta", Icons.Default.Person) { tab = 3; selectedPath = null }
                }, colors = TopAppBarDefaults.topAppBarColors(containerColor = MaterialTheme.colorScheme.background)) },
            bottomBar = {
                Surface(color = MaterialTheme.colorScheme.surface) {
                    Column {
                        HorizontalDivider(color = MaterialTheme.colorScheme.outlineVariant.copy(alpha = .6f))
                        NavigationBar(containerColor = MaterialTheme.colorScheme.surface, tonalElevation = 0.dp) {
                            val destinations = listOf(0 to "Inicio", 4 to "Mapa", 1 to "Recorridos", 3 to "Cuenta")
                            val icons = listOf(Icons.Default.Home, MapSymbol, RouteSymbol, Icons.Default.Person)
                            destinations.forEachIndexed { index, (destination, label) ->
                                val highlighted = if (tab == 2) 1 else if (tab == 5) 3 else tab
                                NavigationBarItem(selected = highlighted == destination,
                                    onClick = { tab = destination; selectedPath = null },
                                    icon = { Icon(icons[index], null, Modifier.size(23.dp)) },
                                    label = { Text(label, style = MaterialTheme.typography.labelSmall, maxLines = 1) },
                                    colors = NavigationBarItemDefaults.colors(
                                        selectedIconColor = MaterialTheme.colorScheme.primary,
                                        selectedTextColor = MaterialTheme.colorScheme.primary,
                                        indicatorColor = MaterialTheme.colorScheme.primaryContainer,
                                        unselectedIconColor = MaterialTheme.colorScheme.onSurfaceVariant,
                                        unselectedTextColor = MaterialTheme.colorScheme.onSurfaceVariant),
                                    modifier = Modifier.testTag("tab_$destination"))
                            }
                        }
                    }
                }
            }
        ) { padding ->
            Column(Modifier.fillMaxSize().padding(padding)) {
                if (active && (tab != 0 || selectedPath != null)) {
                    Row(Modifier.fillMaxWidth().background(MaterialTheme.colorScheme.primaryContainer)
                        .clickable { tab = 0; selectedPath = null }.padding(horizontal = 20.dp, vertical = 10.dp),
                        verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        Icon(Icons.Default.PlayArrow, null, Modifier.size(16.dp))
                        Text("Capturando · ${formatearTiempo(elapsed)}", style = MaterialTheme.typography.labelMedium)
                    }
                }
                actionError?.let { message ->
                    Row(Modifier.fillMaxWidth().padding(horizontal = 20.dp), verticalAlignment = Alignment.CenterVertically,
                        horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                        Icon(Icons.Default.Warning, null, Modifier.size(18.dp), tint = MaterialTheme.colorScheme.error)
                        Text(message, Modifier.weight(1f), style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.error)
                        ToolButton("Cerrar aviso", Icons.Default.Close) { actionError = null }
                    }
                }
                if (selected != null) {
                    TripDetail(selected, CaptureState.exporting, onExport = { export(selected) },
                        onCsv = { compartirCSV(context, selected.file) }, onUpload = { uploadCentral(selected) })
                } else when (tab) {
                    0 -> LazyColumn(Modifier.fillMaxSize().testTag("home_content"), contentPadding = PaddingValues(20.dp),
                        verticalArrangement = Arrangement.spacedBy(18.dp)) {
                        if (active || capture.busy) {
                            item { VialCard(tint = true) {
                                Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.SpaceBetween,
                                    verticalAlignment = Alignment.CenterVertically) {
                                    VialIconTile(RouteSymbol)
                                    VialPill(if (active) "Capturando" else "Guardando", color = if (active) MaterialTheme.colorScheme.primary else VialAmber)
                                }
                                Text(formatearTiempo(if (active) elapsed else SesionActual.duracionFinalMs),
                                    style = MaterialTheme.typography.headlineLarge)
                                Text(friendlyTripName(SesionActual.idRecorrido), style = MaterialTheme.typography.bodyMedium,
                                    maxLines = 1, overflow = androidx.compose.ui.text.style.TextOverflow.Ellipsis)
                                Text("${cantidadEventosUsuario()} marcas registradas", style = MaterialTheme.typography.bodySmall)
                                Button(onClick = { annotating = true }, enabled = active,
                                    modifier = Modifier.fillMaxWidth().heightIn(min = 52.dp), shape = RoundedCornerShape(14.dp)) {
                                    Icon(Icons.Default.Add, null, Modifier.size(20.dp)); Spacer(Modifier.width(8.dp)); Text("Registrar evento")
                                }
                                OutlinedButton(onClick = { confirmingStop = true }, enabled = active,
                                    modifier = Modifier.fillMaxWidth().heightIn(min = 48.dp), shape = RoundedCornerShape(14.dp)) {
                                    Text(if (active) "Finalizar recorrido" else "Guardando recorrido…")
                                }
                            } }
                            capture.error?.let { item { Text(it, color = MaterialTheme.colorScheme.error, style = MaterialTheme.typography.bodySmall) } }
                            item { VialDisclosure("Estado de captura", "Sensores y señal GPS") { AcquisitionStatus() } }
                            item { Row(verticalAlignment = Alignment.CenterVertically) {
                                Text("Últimas marcas", Modifier.weight(1f), style = MaterialTheme.typography.titleMedium)
                                if (active && cantidadEventosUsuario() > 0) ToolButton("Deshacer Última marca", Icons.Default.Refresh) {
                                    if (!deshacerUltimaAnotacion()) actionError = "No se pudo deshacer la marca"
                                }
                            } }
                            val events = SesionActual.anotaciones.filter { !esEventoSistema(it.tipo) }.take(5)
                            if (events.isEmpty()) item { EmptyState("Todavía no hay marcas", Icons.Default.Edit) }
                            items(events) { e -> EventRow(SavedEvent(e.tipo, e.hora, e.epochMs, e.elapsedMs)) }
                        } else {
                            item { VialCard(tint = true) {
                                Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                                    VialIconTile(RouteSymbol)
                                    Column {
                                        Text("NUEVA CAPTURA", style = MaterialTheme.typography.labelSmall, color = MaterialTheme.colorScheme.primary)
                                        Text("Listo para recorrer", style = MaterialTheme.typography.headlineSmall)
                                    }
                                }
                                OutlinedTextField(value = SesionActual.nombreBase, onValueChange = {
                                    SesionActual.nombreBase = it; guardarNombreBase(context, it)
                                }, label = { Text("Nombre del recorrido") }, singleLine = true, shape = RoundedCornerShape(12.dp),
                                    textStyle = MaterialTheme.typography.bodyMedium,
                                    modifier = Modifier.fillMaxWidth().testTag("trip_name"))
                                Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                                    VialPill(if (sensors.first().available) "${sensors.count { it.available }} sensores" else "Revisar sensores",
                                        color = if (sensors.first().available) MaterialTheme.colorScheme.primary else VialAmber)
                                    VialPill(if (!gpsEnabled) "Sin GPS" else if (gpsReadiness == "Disponible") "GPS listo" else "Revisar GPS",
                                        modifier = Modifier.clickable { tab = 3 },
                                        color = if (gpsEnabled && gpsReadiness == "Disponible") MaterialTheme.colorScheme.primary else VialAmber)
                                }
                                Button(enabled = SesionActual.nombreBase.isNotBlank() && sensors.first().available && !CaptureState.exporting && !pendingGpsStart,
                                    modifier = Modifier.fillMaxWidth().heightIn(min = 54.dp).testTag("start_trip"),
                                    shape = RoundedCornerShape(14.dp), onClick = { requestStart() }) {
                                    Icon(Icons.Default.PlayArrow, null, Modifier.size(22.dp)); Spacer(Modifier.width(8.dp)); Text("Iniciar recorrido")
                                }
                                TextButton(onClick = { tab = 1 }, modifier = Modifier.align(Alignment.CenterHorizontally)) {
                                    Icon(UploadSymbol, null, Modifier.size(17.dp)); Spacer(Modifier.width(8.dp)); Text("Subir un recorrido guardado")
                                }
                            } }
                            if (CentralSession.userId == null) item { CentralAccountPanel(compact = true, onOpenAccount = { tab = 3 }) }
                            if (SesionActual.finalizada) item {
                                history.firstOrNull { it.file == SesionActual.archivo }?.let { trip ->
                                    TextButton(onClick = { tab = 1; selectedPath = trip.file.absolutePath }) {
                                        Icon(Icons.Default.Check, null, Modifier.size(18.dp)); Spacer(Modifier.width(8.dp)); Text("Ver último recorrido guardado")
                                    }
                                }
                            }
                            item { CentralMapPanel(Modifier.height(240.dp), compact = true, onOpenAccount = { tab = 3 }, onOpenMap = { tab = 4 }) }
                            item { VialSection("Recientes", "Ver todos") { tab = 1 } }
                            if (loading) item { LinearProgressIndicator(Modifier.fillMaxWidth()) }
                            if (!loading && history.isEmpty()) item { VialEmpty("Tu primera ruta empieza aquí", "Los recorridos se guardan en este teléfono.", RouteSymbol) }
                            items(history.take(2), key = { it.file.absolutePath }) { trip -> TripRow(trip) { tab = 1; selectedPath = trip.file.absolutePath } }
                            item { VialDisclosure("Estado del dispositivo", "Sensores y ubicación") {
                                sensors.forEach { SensorRow(it.name, if (it.available) "Disponible" else "No disponible", if (it.available) Good else Amber) }
                                SensorRow("GPS", if (gpsEnabled) gpsReadiness else "Deshabilitado", if (gpsEnabled && gpsReadiness == "Disponible") Good else Amber)
                            } }
                        }
                        loadError?.let { item { Text(it, color = MaterialTheme.colorScheme.error, style = MaterialTheme.typography.bodySmall) } }
                    }
                    1 -> LazyColumn(Modifier.fillMaxSize(), contentPadding = PaddingValues(20.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
                        item { Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
                            Column(Modifier.weight(1f)) { SectionTitle("Recorridos guardados")
                                Text("${history.size} en este teléfono", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant) }
                            TextButton(onClick = { tab = 2 }, modifier = Modifier.testTag("tab_2")) { Text("Ver eventos") }
                        } }
                        if (history.isNotEmpty()) item { VialCard {
                            Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                                VialIconTile(UploadSymbol)
                                Column { Text("Comparte una ruta", style = MaterialTheme.typography.titleSmall)
                                    Text("Abre un recorrido para subirlo al mapa.", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant) }
                            }
                        } }
                        if (loading) item { LinearProgressIndicator(Modifier.fillMaxWidth()) }
                        loadError?.let { item { Text(it, color = MaterialTheme.colorScheme.error, style = MaterialTheme.typography.bodySmall) } }
                        if (!loading && history.isEmpty()) item { VialEmpty("Aún no tienes recorridos", "Inicia una captura desde Inicio.", RouteSymbol) }
                        items(history, key = { it.file.absolutePath }) { trip -> TripRow(trip) { selectedPath = trip.file.absolutePath } }
                    }
                    4 -> BoxWithConstraints(Modifier.fillMaxSize().padding(20.dp)) {
                        val mapHeight = (maxHeight - 260.dp).coerceAtLeast(260.dp)
                        LazyColumn(Modifier.fillMaxSize(), verticalArrangement = Arrangement.spacedBy(16.dp)) {
                            item { CentralMapPanel(Modifier.height(mapHeight), onOpenAccount = { tab = 3 }) }
                        }
                    }
                    5 -> CentralAnalystPanel()
                    2 -> {
                        var query by rememberSaveable { mutableStateOf("") }
                        val current = SesionActual.anotaciones.filter { !esEventoSistema(it.tipo) }.map { SavedEvent(it.tipo, it.hora, it.epochMs, it.elapsedMs) }
                        val records = history.flatMap { trip -> trip.events.map { Triple(it, trip.id, trip.file.absolutePath) } } +
                            if (active || capture.busy) current.map { Triple(it, SesionActual.idRecorrido, "") } else emptyList()
                        val filtered = records.filter { eventName(it.first.type).contains(query, true) || it.second.contains(query, true) }.sortedByDescending { it.first.epochMs }
                        LazyColumn(Modifier.fillMaxSize(), contentPadding = PaddingValues(20.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
                            item { SectionTitle("Eventos registrados")
                                Text("Marcas manuales de tus recorridos", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant) }
                            item { OutlinedTextField(query, { query = it }, label = { Text("Buscar evento") }, shape = RoundedCornerShape(14.dp),
                                leadingIcon = { Icon(Icons.Default.Search, null) }, singleLine = true, modifier = Modifier.fillMaxWidth()) }
                            if (loading) item { LinearProgressIndicator(Modifier.fillMaxWidth()) }
                            loadError?.let { item { Text(it, color = MaterialTheme.colorScheme.error, style = MaterialTheme.typography.bodySmall) } }
                            if (!loading && filtered.isEmpty()) item { VialEmpty("Sin marcas por ahora", "Las incidencias que registres aparecerán aquí.", Icons.Default.Edit) }
                            items(filtered) { (event, tripId, path) ->
                                Surface(shape = RoundedCornerShape(16.dp), modifier = Modifier.fillMaxWidth().clickable {
                                    if (path.isBlank()) tab = 0 else { selectedPath = path; tab = 1 }
                                }, color = MaterialTheme.colorScheme.surface) {
                                    Column(Modifier.padding(14.dp)) { EventRow(event, friendlyTripName(tripId)) }
                                }
                            }
                        }
                    }
                    3 -> LazyColumn(Modifier.fillMaxSize(), contentPadding = PaddingValues(20.dp), verticalArrangement = Arrangement.spacedBy(18.dp)) {
                        item { CentralAccountPanel() }
                        if (CentralSession.analyst) item { VialCard {
                            Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                                VialIconTile(Icons.Default.Build)
                                Column(Modifier.weight(1f)) { Text("Espacio de analista", style = MaterialTheme.typography.titleMedium)
                                    Text("Señales, calidad y parámetros", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant) }
                            }
                            Button(onClick = { tab = 5 }, modifier = Modifier.fillMaxWidth().testTag("tab_5"), shape = RoundedCornerShape(12.dp)) { Text("Abrir análisis") }
                        } }
                        item { VialSection("Preferencias") }
                        item { VialCard {
                            SettingSwitch("Tema oscuro", dark) { dark = it; prefs.edit().putBoolean("dark", it).apply() }
                            HorizontalDivider(color = MaterialTheme.colorScheme.outlineVariant)
                            SettingSwitch("Burbuja flotante", overlay) {
                                overlay = it; prefs.edit().putBoolean("overlay", it).apply()
                                if (!it) context.stopService(Intent(context, OverlayService::class.java))
                                else if (Settings.canDrawOverlays(context)) iniciarOverlayService(context) else abrirConfiguracionOverlay(context)
                            }
                            if (overlay && !overlayPermission) TextButton(onClick = { abrirConfiguracionOverlay(context) }) { Text("Permitir burbuja flotante") }
                        } }
                        item { VialCard {
                            SettingSwitch("Registrar GPS", gpsEnabled, enabled = !active && !capture.busy && !pendingGpsStart) {
                                gpsEnabled = it; prefs.edit().putBoolean("gps", it).apply()
                            }
                            Text(if (gpsEnabled) gpsReadiness else "La ruta se capturará sin ubicación", style = MaterialTheme.typography.bodySmall,
                                color = MaterialTheme.colorScheme.onSurfaceVariant)
                            if (gpsEnabled) TextButton(onClick = {
                                if (!GpsAccess.precise(context)) locationPermission.launch(arrayOf(Manifest.permission.ACCESS_FINE_LOCATION, Manifest.permission.ACCESS_COARSE_LOCATION))
                                else context.startActivity(Intent(Settings.ACTION_LOCATION_SOURCE_SETTINGS))
                            }, enabled = !active && !capture.busy) { Text("Permisos de ubicación") }
                        } }
                        item { VialDisclosure("Ficha de sesión", "Vehículo, montaje y recorrido") {
                            com.monitoreovial.anotador.capture.SessionProfilePanel(enabled = !active && !capture.busy && !pendingGpsStart)
                        } }
                        item { VialDisclosure("Sensores del dispositivo", "Disponibilidad y características") {
                            sensors.forEach { sensor -> Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
                                SensorRow(sensor.name, if (sensor.available) "100 Hz solicitados" else "No disponible", if (sensor.available) Good else Amber)
                                Text(sensor.deviceName, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                            } }
                        } }
                        item { VialDisclosure("Acerca de la captura") {
                            Text("Formato ${CaptureSchema.VERSION}", style = MaterialTheme.typography.bodySmall)
                            Text("Captura sin conexión. Los posibles baches se analizan al subir el recorrido.", style = MaterialTheme.typography.bodySmall)
                            Text("Anotaciones retrospectivas · GPS solicitado cada segundo · Vibración desactivada", style = MaterialTheme.typography.bodySmall)
                        } }
                    }
                }
            }
        }
        if (annotating && active) {
            ModalBottomSheet(onDismissRequest = { annotating = false }) {
                Column(Modifier.fillMaxWidth().verticalScroll(rememberScrollState()).padding(horizontal = 20.dp).padding(bottom = 28.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
                    Row(verticalAlignment = Alignment.CenterVertically) {
                        Text("Registrar evento", Modifier.weight(1f), style = MaterialTheme.typography.titleLarge)
                        ToolButton("Cerrar", Icons.Default.Close) { annotating = false }
                    }
                    listOf("BACHE", "LOMO_DE_TORO", "DESVIACION", "CAMINO_MALO", "GIRO", "OTRO").chunked(2).forEach { pair ->
                        Row(horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                            pair.forEach { event -> OutlinedButton(modifier = Modifier.weight(1f).heightIn(min = 72.dp),
                                colors = ButtonDefaults.outlinedButtonColors(contentColor = when (event) {
                                    "BACHE" -> MaterialTheme.colorScheme.error
                                    "LOMO_DE_TORO" -> if (dark) Color(0xFFFFD27E) else Amber
                                    "CAMINO_MALO" -> MaterialTheme.colorScheme.secondary
                                    else -> MaterialTheme.colorScheme.primary
                                }), onClick = {
                                if (registrarEventoSesion(event)) { annotating = false; Toast.makeText(context, "Marca registrada", Toast.LENGTH_SHORT).show() }
                                else { annotating = false; actionError = "No se pudo guardar la anotación" }
                            }) { Column(horizontalAlignment = Alignment.CenterHorizontally, verticalArrangement = Arrangement.spacedBy(4.dp)) {
                                Icon(when (event) { "BACHE", "LOMO_DE_TORO" -> Icons.Default.Warning
                                    "DESVIACION" -> Icons.Default.Place; "GIRO" -> Icons.Default.Refresh
                                    "CAMINO_MALO" -> Icons.Default.Build; else -> Icons.Default.MoreVert }, null, Modifier.size(20.dp))
                                Text(eventName(event))
                            } } }
                        }
                    }
                }
            }
        }
        if (confirmingStop && active) AlertDialog(onDismissRequest = { confirmingStop = false },
            title = { Text("¿Finalizar recorrido…") }, text = { Text("Se cerrará la captura y se guardarán los datos pendientes.") },
            confirmButton = { TextButton(onClick = {
                confirmingStop = false
                if (!finalizarSesion()) actionError = "No se pudo finalizar. La captura sigue activa."
                else if (overlay && Settings.canDrawOverlays(context)) iniciarOverlayService(context)
            }) { Text("Finalizar") } }, dismissButton = { TextButton(onClick = { confirmingStop = false }) { Text("Continuar") } })
        gpsWarning?.let { warning -> AlertDialog(onDismissRequest = { gpsWarning = null },
            title = { Text("GPS no disponible") }, text = { Text("$warning. Puedes revisar la ubicación o continuar solo con sensores.") },
            confirmButton = { TextButton(onClick = { gpsWarning = null; startCapture(false) }) { Text("Continuar sin GPS") } },
            dismissButton = { TextButton(onClick = {
                gpsWarning = null
                if (!GpsAccess.precise(context)) context.startActivity(Intent(Settings.ACTION_APPLICATION_DETAILS_SETTINGS, Uri.parse("package:${context.packageName}")))
                else context.startActivity(Intent(Settings.ACTION_LOCATION_SOURCE_SETTINGS))
            }) { Text("Revisar ajustes") } }) }
    }
}

@Composable private fun SectionTitle(title: String) { Text(title, style = MaterialTheme.typography.titleMedium) }
@OptIn(ExperimentalMaterial3Api::class)
@Composable private fun ToolButton(label: String, icon: ImageVector, onClick: () -> Unit) {
    TooltipBox(positionProvider = TooltipDefaults.rememberPlainTooltipPositionProvider(),
        tooltip = { PlainTooltip { Text(label) } }, state = rememberTooltipState()) {
        IconButton(onClick = onClick) { Icon(icon, contentDescription = label) }
    }
}
@Composable private fun SensorRow(name: String, status: String, color: Color) {
    Row(Modifier.fillMaxWidth().padding(vertical = 10.dp), horizontalArrangement = Arrangement.spacedBy(12.dp), verticalAlignment = Alignment.CenterVertically) {
        Icon(if (color == Good) Icons.Default.Check else Icons.Default.Info, null, Modifier.size(18.dp), tint = color)
        Text(name, Modifier.weight(1f), style = MaterialTheme.typography.bodyMedium)
        Text(status, Modifier.widthIn(max = 180.dp), style = MaterialTheme.typography.bodySmall)
    }
}
@Composable private fun AcquisitionStatus() {
    val s = CaptureState.snapshot
    Column(verticalArrangement = Arrangement.spacedBy(4.dp)) {
        Text(s.phase, color = if (s.error != null) MaterialTheme.colorScheme.error else MaterialTheme.colorScheme.primary,
            style = MaterialTheme.typography.titleMedium)
        SensorRow("Acelerómetro", "${s.accel.count} muestras · ${hz(s.accel.hz)} Hz", if (s.accel.count > 0) Good else Amber)
        SensorRow("Giroscopio", if (s.gyroAvailable) "${s.gyro.count} muestras · ${hz(s.gyro.hz)} Hz" else "Sin datos", if (s.gyro.count > 0) Good else Amber)
        listOf("gravity" to "Gravedad", "linear_acceleration" to "Aceleración lineal", "rotation_vector" to "Vector de rotación").forEach { (key, label) ->
            val stats = s.streams[key]
            val status = s.sensorStates[key]
            SensorRow(label, if (stats != null && stats.count > 0) "${stats.count} muestras · ${hz(stats.hz)} Hz" else status ?: "Sin datos",
                if ((stats?.count ?: 0) > 0) Good else Amber)
        }
        SensorRow("GPS", s.gpsState, if (s.gpsState == "Recibiendo GPS") Good else Amber)
        Text("${s.streams["gps"]?.count ?: 0} fijaciones guardadas", style = MaterialTheme.typography.bodySmall)
        s.gpsAgeSeconds?.let { age ->
            Text("Última fijación: hace ${hz(age)} s · Precisión: ${s.gpsAccuracyM?.let { hz(it.toDouble()) + " m" } ?: "no informada"}", style = MaterialTheme.typography.bodySmall)
            s.gpsSpeedMps?.let { Text("Última velocidad GPS: ${hz(it * 3.6)} km/h", style = MaterialTheme.typography.bodySmall) }
        }
        if (s.dropped > 0) Text("Descartadas: ${s.dropped}", color = MaterialTheme.colorScheme.error)
        s.error?.let { Text(it, color = MaterialTheme.colorScheme.error) }
    }
}
@Composable private fun EmptyState(text: String, icon: ImageVector) {
    Column(Modifier.fillMaxWidth().padding(vertical = 28.dp), horizontalAlignment = Alignment.CenterHorizontally,
        verticalArrangement = Arrangement.spacedBy(10.dp)) {
        Icon(icon, null, Modifier.size(32.dp), tint = MaterialTheme.colorScheme.onSurfaceVariant)
        Text(text, style = MaterialTheme.typography.bodyMedium)
    }
}
@Composable private fun SettingSwitch(title: String, checked: Boolean, enabled: Boolean = true, onChange: (Boolean) -> Unit) {
    Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
        Text(title, Modifier.weight(1f), style = MaterialTheme.typography.titleSmall); Switch(checked, onChange, enabled = enabled)
    }
}
@Composable private fun TripRow(trip: SavedTrip, onClick: () -> Unit) {
    Surface(modifier = Modifier.fillMaxWidth().clickable(onClick = onClick), shape = RoundedCornerShape(16.dp),
        color = MaterialTheme.colorScheme.surface,
        border = androidx.compose.foundation.BorderStroke(1.dp, MaterialTheme.colorScheme.outlineVariant.copy(alpha = .6f))) {
        Row(Modifier.padding(14.dp), horizontalArrangement = Arrangement.spacedBy(12.dp), verticalAlignment = Alignment.CenterVertically) {
            VialIconTile(RouteSymbol)
            Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(5.dp)) {
                Text(friendlyTripName(trip.id), style = MaterialTheme.typography.titleSmall, maxLines = 1,
                    overflow = androidx.compose.ui.text.style.TextOverflow.Ellipsis)
                Text(trip.startedEpochMs?.let { date(it) } ?: "Fecha no disponible", style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant)
                if (trip.error != null || !trip.closed) Text("Requiere revisión", color = MaterialTheme.colorScheme.error,
                    style = MaterialTheme.typography.labelSmall)
            }
            Column(horizontalAlignment = Alignment.End, verticalArrangement = Arrangement.spacedBy(4.dp)) {
                Text("${trip.events.size} marcas", style = MaterialTheme.typography.labelSmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                Icon(Icons.Default.KeyboardArrowDown, null, Modifier.size(19.dp).rotate(-90f), tint = MaterialTheme.colorScheme.onSurfaceVariant)
            }
        }
    }
}
@Composable private fun EventRow(event: SavedEvent, tripName: String? = null) {
    Row(Modifier.fillMaxWidth().padding(vertical = 4.dp), horizontalArrangement = Arrangement.spacedBy(12.dp), verticalAlignment = Alignment.CenterVertically) {
        VialIconTile(if (event.type == "BACHE") Icons.Default.Warning else Icons.Default.Edit,
            color = if (event.type == "BACHE") VialRed else MaterialTheme.colorScheme.primary)
        Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(3.dp)) {
            Text(eventName(event.type), style = MaterialTheme.typography.titleSmall)
            Text(if (tripName == null) "Marca manual · ${time(event.epochMs).take(5)}" else "${time(event.epochMs).take(5)} · $tripName",
                style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant,
                maxLines = 1, overflow = androidx.compose.ui.text.style.TextOverflow.Ellipsis)
        }
        Text("+${formatearTiempo(event.elapsedMs)}", style = MaterialTheme.typography.labelSmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
    }
}
@Composable private fun TripDetail(trip: SavedTrip, exporting: Boolean, onExport: () -> Unit, onCsv: () -> Unit, onUpload: () -> Unit) {
    var metadata by remember(trip.file) { mutableStateOf<JSONObject?>(null) }
    var metadataError by remember(trip.file) { mutableStateOf<String?>(null) }
    LaunchedEffect(trip.file) {
        if (trip.imuDirectory.isDirectory) try {
            metadata = withContext(Dispatchers.IO) { JSONObject(File(trip.imuDirectory, "metadata.json").readText(Charsets.UTF_8)) }
        } catch (cancelled: CancellationException) { throw cancelled }
        catch (_: Exception) { metadataError = "Metadatos de sensores no disponibles" }
    }
    LazyColumn(Modifier.fillMaxSize(), contentPadding = PaddingValues(20.dp), verticalArrangement = Arrangement.spacedBy(18.dp)) {
        item { VialCard {
            Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                VialIconTile(RouteSymbol)
                Column(Modifier.weight(1f)) {
                    Text(friendlyTripName(trip.id), style = MaterialTheme.typography.titleLarge)
                    Text(trip.startedEpochMs?.let { date(it) } ?: "Fecha desconocida", style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme.onSurfaceVariant)
                }
            }
            VialPill(if (trip.closed && trip.error == null) "Guardado en el teléfono" else "Revisar captura",
                color = if (trip.closed && trip.error == null) MaterialTheme.colorScheme.primary else VialAmber)
            Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(20.dp)) {
                VialMetric(trip.durationMs?.let { formatearTiempo(it) } ?: "—", "Duración", Modifier.weight(1f))
                VialMetric(if (trip.error == null) trip.events.size.toString() else "—", "Marcas manuales", Modifier.weight(1f))
            }
        } }
        trip.error?.let { item { Text(it, color = MaterialTheme.colorScheme.error, style = MaterialTheme.typography.bodySmall) } }
        item { VialCard {
            Text("Lleva esta ruta al mapa", style = MaterialTheme.typography.titleMedium)
            Text("Se compartirán la ruta, las marcas y los posibles baches con la comunidad.", style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant)
            Button(onClick = onUpload, enabled = !exporting && !CentralSession.busy && CentralSession.userId != null && trip.imuDirectory.isDirectory,
                modifier = Modifier.fillMaxWidth().heightIn(min = 52.dp), shape = RoundedCornerShape(14.dp)) {
                Icon(UploadSymbol, null, Modifier.size(19.dp)); Spacer(Modifier.width(8.dp)); Text("Subir al mapa")
            }
            if (CentralSession.userId == null) Text("Conecta tu cuenta desde Cuenta para subirlo.", style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant)
            if (!trip.imuDirectory.isDirectory) Text("Este registro solo contiene anotaciones, sin sensores.", style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant)
            OutlinedButton(onClick = onExport, enabled = !exporting, modifier = Modifier.fillMaxWidth(), shape = RoundedCornerShape(14.dp)) {
                Icon(Icons.Default.Share, null, Modifier.size(18.dp)); Spacer(Modifier.width(8.dp))
                Text(if (exporting) "Preparando archivo…" else if (trip.imuDirectory.isDirectory) "Exportar ZIP" else "Exportar CSV")
            }
            if (exporting) LinearProgressIndicator(Modifier.fillMaxWidth())
            com.monitoreovial.anotador.central.CentralFeedback(showSuccess = true)
        } }
        item { VialDisclosure("Calidad de la captura", "Sensores, muestras y precisión") {
            metadataError?.let { Text(it, color = MaterialTheme.colorScheme.error, style = MaterialTheme.typography.bodySmall) }
            metadata?.let { m ->
                Text(when (m.optString("state")) { "COMPLETED" -> "Captura completa"; "INCOMPLETE" -> "Captura incompleta"; else -> "Cierre no confirmado" },
                    style = MaterialTheme.typography.titleSmall)
                listOf("accelerometer" to "Acelerómetro", "gyroscope" to "Giroscopio", "gravity" to "Gravedad",
                    "linear_acceleration" to "Aceleración lineal", "rotation_vector" to "Rotación", "gps" to "GPS").forEach { (key, label) ->
                    m.optJSONObject(key + "_quality")?.let { q ->
                        SensorRow(label, "${q.optLong("samples")} · ${hz(q.optDouble("effective_hz", 0.0))} Hz", if (q.optLong("samples") > 0) Good else Amber)
                        Text("Intervalo máximo: ${hz(q.optDouble("max_gap_ms", 0.0))} ms", style = MaterialTheme.typography.bodySmall,
                            color = MaterialTheme.colorScheme.onSurfaceVariant)
                    }
                }
                Text("Descartadas: ${m.optLong("queue_dropped")} · Sin escribir: ${m.optInt("pending_unwritten")}", style = MaterialTheme.typography.bodySmall)
                if (!m.isNull("error") && m.optString("error").isNotBlank()) Text(m.optString("error"), color = MaterialTheme.colorScheme.error)
                m.optJSONArray("quality_warnings")?.let { warnings ->
                    for (i in 0 until warnings.length()) Text(warnings.getString(i), style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.error)
                }
                if (m.has("gps_final_state")) Text("GPS: ${m.optString("gps_final_state")}", style = MaterialTheme.typography.bodySmall)
            }
            if (metadata == null && metadataError == null) Text("Sin metadatos de sensores", style = MaterialTheme.typography.bodySmall)
        } }
        item { VialDisclosure("Ficha de esta captura", "Datos guardados al iniciar") {
            val profile = metadata?.optJSONObject("session_profile")
            if (profile == null) Text("Esta captura no tiene ficha de sesión.", style = MaterialTheme.typography.bodySmall)
            else com.monitoreovial.anotador.capture.SessionProfile.labels.forEach { (key,label) ->
                Text("$label: ${if (profile.isNull(key)) "Desconocido" else profile.optString(key)}", style = MaterialTheme.typography.bodySmall)
            }
            metadata?.let { m ->
                if (m.has("device")) Text("Dispositivo: ${m.optString("device")}", style = MaterialTheme.typography.bodySmall)
                if (m.has("app_version")) Text("Versión de la app: ${m.optString("app_version")}", style = MaterialTheme.typography.bodySmall)
            }
        } }
        item { VialSection("Marcas manuales") }
        if (trip.events.isEmpty()) item { VialEmpty("Sin marcas registradas", "Las detecciones automáticas se consultan en Mapa.", Icons.Default.Edit) }
        items(trip.events) { EventRow(it) }
        item { VialDisclosure("Información del archivo") {
            Text(trip.id, style = MaterialTheme.typography.bodySmall)
            if (trip.imuDirectory.isDirectory) TextButton(onClick = onCsv, enabled = !exporting) { Text("Exportar anotaciones CSV") }
        } }
    }
}
private fun eventName(type: String): String = when (type) {
    "BACHE" -> "Bache"; "LOMO_DE_TORO" -> "Lomo de toro"; "DESVIACION" -> "Desviación"
    "CAMINO_MALO" -> "Camino irregular"; "GIRO" -> "Giro"; "OTRO" -> "Otro evento"; else -> type
}
private fun hz(value: Double) = String.format(Locale.US, "%.1f", value)
private fun date(value: Long) = SimpleDateFormat("dd MMM yyyy · HH:mm", Locale.forLanguageTag("es-CL")).format(Date(value))
private fun time(value: Long) = SimpleDateFormat("HH:mm:ss", Locale.forLanguageTag("es-CL")).format(Date(value))
