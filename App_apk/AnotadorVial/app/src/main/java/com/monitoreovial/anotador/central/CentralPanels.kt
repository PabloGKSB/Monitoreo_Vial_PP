package com.monitoreovial.anotador.central

import android.content.Intent
import android.net.Uri
import android.webkit.WebResourceRequest
import android.webkit.WebResourceResponse
import android.webkit.WebView
import android.webkit.WebViewClient
import android.webkit.WebResourceError
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.draw.clip
import androidx.compose.ui.draw.rotate
import androidx.compose.ui.text.style.TextOverflow
import androidx.compose.ui.text.font.FontWeight
import com.monitoreovial.anotador.ui.*
import kotlinx.coroutines.delay
import androidx.compose.foundation.Canvas
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.lazy.LazyColumn
import androidx.compose.foundation.lazy.items
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.geometry.Offset
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import androidx.compose.ui.viewinterop.AndroidView
import kotlinx.coroutines.launch
import org.json.JSONArray
import org.json.JSONObject
import java.io.ByteArrayInputStream

@Composable fun CentralFeedback(showSuccess: Boolean = false) {
    val text = CentralSession.message
    var details by remember(text) { mutableStateOf(false) }
    if (CentralSession.busy) {
        LinearProgressIndicator(Modifier.fillMaxWidth())
    } else if (CentralSession.operationFailed && text.isNotBlank()) {
        Surface(color = MaterialTheme.colorScheme.errorContainer.copy(alpha = .45f), shape = RoundedCornerShape(14.dp)) {
            Column(Modifier.fillMaxWidth().padding(14.dp), verticalArrangement = Arrangement.spacedBy(6.dp)) {
                Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(8.dp)) {
                    Icon(Icons.Default.Info, null, Modifier.size(18.dp), tint = MaterialTheme.colorScheme.error)
                    Text("No se pudo completar", Modifier.weight(1f), style = MaterialTheme.typography.titleSmall)
                    IconButton(onClick = { CentralSession.dismissMessage() }, modifier = Modifier.size(32.dp)) {
                        Icon(Icons.Default.Close, "Cerrar aviso", Modifier.size(17.dp))
                    }
                }
                Text(if (details) text else "Ver detalle", modifier = Modifier.clickable { details = !details },
                    style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
            }
        }
    } else if (showSuccess && text.isNotBlank()) {
        Text(text, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
    }
}

@Composable fun CentralAccountPanel(compact: Boolean = false, onOpenAccount: (() -> Unit)? = null) {
    val context = LocalContext.current
    val scope = rememberCoroutineScope()
    var address by remember(CentralSession.origin) { mutableStateOf(CentralSession.origin) }
    if (compact) {
        VialCard(Modifier.clickable { onOpenAccount?.invoke() }) {
            Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                VialIconTile(Icons.Default.Person)
                Column(Modifier.weight(1f)) {
                    Text("Conecta tu cuenta", style = MaterialTheme.typography.titleSmall)
                    Text("Comparte tus rutas y explora el mapa", style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme.onSurfaceVariant)
                }
                Icon(Icons.Default.KeyboardArrowDown, null, Modifier.size(20.dp).rotate(-90f))
            }
        }
        return
    }
    VialCard {
        if (CentralSession.userId == null) {
            VialIconTile(Icons.Default.Person)
            Text("Tus rutas, conectadas", style = MaterialTheme.typography.headlineSmall)
            Text("Accede al mapa y comparte tus recorridos.", style = MaterialTheme.typography.bodyMedium,
                color = MaterialTheme.colorScheme.onSurfaceVariant)
            Button(enabled = !CentralSession.busy, modifier = Modifier.fillMaxWidth().heightIn(min = 52.dp),
                shape = RoundedCornerShape(14.dp), onClick = {
                    scope.launch {
                        CentralSession.operation { CentralSession.setOrigin(context, address) }
                        if (CentralSession.origin == address.trim().trimEnd('/')) CentralSession.beginGoogle(context)
                    }
                }) {
                Icon(Icons.Default.AccountCircle, null, Modifier.size(20.dp)); Spacer(Modifier.width(8.dp)); Text("Continuar con Google")
            }
            Text("Puedes capturar sin iniciar sesión.", style = MaterialTheme.typography.bodySmall,
                color = MaterialTheme.colorScheme.onSurfaceVariant)
        } else {
            Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                Box(Modifier.size(48.dp).background(MaterialTheme.colorScheme.primaryContainer, RoundedCornerShape(16.dp)),
                    contentAlignment = Alignment.Center) {
                    Text(CentralSession.email.take(1).uppercase(), style = MaterialTheme.typography.titleLarge,
                        color = MaterialTheme.colorScheme.onPrimaryContainer)
                }
                Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(5.dp)) {
                    Text(CentralSession.email, style = MaterialTheme.typography.titleSmall, maxLines = 1, overflow = TextOverflow.Ellipsis)
                    VialPill(if (CentralSession.analyst) "Analista" else "Cuenta personal")
                }
            }
            TextButton(onClick = { scope.launch { CentralSession.signOut() } }, modifier = Modifier.align(Alignment.End)) {
                Text("Cerrar sesión")
            }
        }
        CentralFeedback()
    }
    Spacer(Modifier.height(12.dp))
    VialDisclosure("Conexión", "Configuración del servidor") {
        OutlinedTextField(address, { address = it }, label = { Text("Dirección del servidor") },
            singleLine = true, shape = RoundedCornerShape(12.dp), modifier = Modifier.fillMaxWidth(),
            textStyle = MaterialTheme.typography.bodySmall)
        TextButton(enabled = !CentralSession.busy, onClick = { scope.launch {
            CentralSession.operation { CentralSession.setOrigin(context, address) }
        } }) { Text("Guardar conexión") }
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable fun CentralMapPanel(modifier: Modifier = Modifier, compact: Boolean = false,
                               onOpenAccount: () -> Unit = {}, onOpenMap: () -> Unit = {}) {
    val context = LocalContext.current
    val scope = rememberCoroutineScope()
    val data = CentralSession.map
    var showInfo by remember { mutableStateOf(false) }
    LaunchedEffect(CentralSession.userId) {
        if (CentralSession.userId != null) CentralSession.operation { CentralSession.loadMap() }
    }
    VialCard {
        Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(8.dp), verticalAlignment = Alignment.CenterVertically) {
            Column(Modifier.weight(1f), verticalArrangement = Arrangement.spacedBy(3.dp)) {
                Text(if (compact) "Mapa comunitario" else "Estado de las rutas", style = MaterialTheme.typography.titleMedium)
                if (compact) Text("Eventos experimentales · por revisar", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
            }
            if (compact) TextButton(onClick = onOpenMap) { Text("Ampliar", style = MaterialTheme.typography.labelMedium) }
            else {
                IconButton(onClick = { showInfo = true }) { Icon(Icons.Default.Info, "Información del mapa", Modifier.size(20.dp)) }
                IconButton(enabled = CentralSession.userId != null && !CentralSession.busy,
                    onClick = { scope.launch { CentralSession.operation { CentralSession.loadMap() } } }) {
                    Icon(Icons.Default.Refresh, "Actualizar mapa", Modifier.size(21.dp))
                }
            }
        }
        if (!compact && CentralSession.userId != null) MapFilterPanel()
        if (CentralSession.userId == null) {
            VialEmpty("Explora tu comunidad", "Inicia sesión para ver las rutas compartidas.", MapSymbol)
            OutlinedButton(onClick = onOpenAccount, modifier = Modifier.fillMaxWidth(), shape = RoundedCornerShape(12.dp)) { Text("Conectar cuenta") }
        } else if (data == null) {
            Box(modifier.fillMaxWidth().clip(RoundedCornerShape(14.dp)).background(MaterialTheme.colorScheme.surfaceVariant), contentAlignment = Alignment.Center) {
                if (CentralSession.busy) CircularProgressIndicator(Modifier.size(26.dp), strokeWidth = 2.dp)
                else Column(horizontalAlignment = Alignment.CenterHorizontally) {
                    Text("Mapa no disponible", style = MaterialTheme.typography.titleSmall)
                    TextButton(onClick = { scope.launch { CentralSession.operation { CentralSession.loadMap() } } }) { Text("Reintentar") }
                }
            }
            CentralFeedback()
        } else key(CentralSession.userId, data) {
            val features = objects(data.getJSONArray("features"))
            val candidates = features.count { it.optJSONObject("properties")?.optString("kind") == "candidate" }
            val manual = features.count { it.optJSONObject("properties")?.optString("kind") == "report" }
            if (!compact && features.isEmpty()) Text("Sin elementos para estos filtros.", style = MaterialTheme.typography.bodySmall)
            if (!compact) {
                Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                    VialMetric(candidates.toString(), "Candidatos", Modifier.weight(1f))
                    VialMetric(manual.toString(), "Marcas manuales", Modifier.weight(1f))
                    VialMetric(data.optInt("trips_in_page").toString(), "Recorridos", Modifier.weight(1f))
                }
                VialPill("Experimental", color = VialAmber)
            } else Text("$candidates candidatos · $manual marcas", style = MaterialTheme.typography.labelMedium,
                color = MaterialTheme.colorScheme.onSurfaceVariant)
            val classified = features.mapNotNull { it.optJSONObject("properties") }
                .filter { it.optString("kind") == "candidate" }
                .mapNotNull { it.optJSONObject("classification") }
                .filter { it.optString("status") == "CLASSIFIED" }
            if (!compact && classified.isNotEmpty()) {
                val baches = classified.count { it.optString("proposed_event_type") == "BACHE" }
                val lomos = classified.count { it.optString("proposed_event_type") == "LOMO_DE_TORO" }
                Text("$baches baches propuestos · $lomos lomos propuestos · ${candidates - baches - lomos} sin tipo",
                    style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
            }
            val mapOrigin = CentralSession.origin
            val json = data.toString().replace("<", "\\u003c").replace("&", "\\u0026")
            // Fixed positioning also works when Android reports a zero percentage-height viewport.
            val html = """<!doctype html><html lang="es"><head><meta name="viewport" content="width=device-width,initial-scale=1"><meta name="referrer" content="no-referrer"><link rel="stylesheet" href="$mapOrigin/assets/mobile-map.css"><style>html,body{margin:0;background:#e8eef2}#mobile-map{position:fixed;inset:0}</style></head><body><div id="mobile-map"></div><script id="mobile-map-data" type="application/json">$json</script><script type="module" src="$mapOrigin/assets/mobile-map.js"></script></body></html>"""
            var ownedView by remember { mutableStateOf<WebView?>(null) }
            var webReady by remember { mutableStateOf(false) }
            var webFailed by remember { mutableStateOf(false) }
            LaunchedEffect(data) { delay(15000); if (!webReady) webFailed = true }
            DisposableEffect(Unit) { onDispose { ownedView?.stopLoading(); ownedView?.destroy(); ownedView = null } }
            Box(modifier.fillMaxWidth().heightIn(min = 220.dp).clip(RoundedCornerShape(14.dp))
                .background(MaterialTheme.colorScheme.surfaceVariant)) {
                AndroidView(modifier = Modifier.fillMaxSize(), factory = {
                    WebView(it).apply {
                        ownedView = this
                        settings.javaScriptEnabled = true
                        settings.allowFileAccess = false; settings.allowContentAccess = false
                        settings.domStorageEnabled = false; settings.setGeolocationEnabled(false)
                        settings.mixedContentMode = android.webkit.WebSettings.MIXED_CONTENT_NEVER_ALLOW
                        fun critical(request: WebResourceRequest) = request.isForMainFrame ||
                            request.url.toString().startsWith("$mapOrigin/assets/mobile-map.")
                        webViewClient = object : WebViewClient() {
                            override fun onReceivedError(view: WebView?, request: WebResourceRequest, error: WebResourceError?) {
                                if (critical(request)) webFailed = true
                            }
                            override fun onReceivedHttpError(view: WebView?, request: WebResourceRequest, response: WebResourceResponse?) {
                                if (critical(request)) webFailed = true
                            }
                            override fun onPageFinished(view: WebView, url: String?) {
                                view.evaluateJavascript("Boolean(document.querySelector('.leaflet-container'))") { ready ->
                                    webReady = ready == "true"
                                    webFailed = !webReady
                                }
                            }
                            override fun shouldInterceptRequest(view: WebView?, request: WebResourceRequest): WebResourceResponse? {
                                val url = request.url.toString()
                                return if (url.startsWith("$mapOrigin/assets/") || url.startsWith("https://tile.openstreetmap.org/")) null
                                else WebResourceResponse("text/plain", "UTF-8", ByteArrayInputStream(ByteArray(0)))
                            }
                            override fun shouldOverrideUrlLoading(view: WebView?, request: WebResourceRequest): Boolean {
                                if (request.isForMainFrame && request.url.toString() == "https://www.openstreetmap.org/copyright")
                                    context.startActivity(Intent(Intent.ACTION_VIEW, Uri.parse(request.url.toString())))
                                return true
                            }
                        }
                        // Map geometry only; credentials and authenticated requests stay native.
                        loadDataWithBaseURL("$mapOrigin/", html, "text/html", "UTF-8", null)
                    }
                })
                if (!webReady || webFailed) Column(Modifier.fillMaxSize().background(MaterialTheme.colorScheme.surfaceVariant),
                    horizontalAlignment = Alignment.CenterHorizontally, verticalArrangement = Arrangement.Center) {
                    if (webFailed) {
                        VialIconTile(MapSymbol)
                        Spacer(Modifier.height(12.dp))
                        Text("Mapa sin conexión", style = MaterialTheme.typography.titleSmall)
                        Text("Comprueba la conexión e intenta de nuevo.", style = MaterialTheme.typography.bodySmall,
                            color = MaterialTheme.colorScheme.onSurfaceVariant)
                        TextButton(onClick = {
                            webReady = false; webFailed = false
                            ownedView?.loadDataWithBaseURL("$mapOrigin/", html, "text/html", "UTF-8", null)
                        }) { Text("Reintentar") }
                    } else {
                        CircularProgressIndicator(Modifier.size(26.dp), strokeWidth = 2.dp)
                        Spacer(Modifier.height(10.dp))
                        Text("Cargando mapa", style = MaterialTheme.typography.bodySmall)
                    }
                }
            }
            if (!compact && !data.isNull("next_offset")) OutlinedButton(enabled = !CentralSession.busy,
                modifier = Modifier.fillMaxWidth(), shape = RoundedCornerShape(12.dp),
                onClick = { scope.launch { CentralSession.operation { CentralSession.moreMap() } } }) { Text("Cargar más recorridos") }
            if (!compact) CentralFeedback()
        }
    }
    if (showInfo) ModalBottomSheet(onDismissRequest = { showInfo = false }) {
        Column(Modifier.padding(horizontal = 24.dp).padding(bottom = 32.dp), verticalArrangement = Arrangement.spacedBy(16.dp)) {
            Text("Cómo leer el mapa", style = MaterialTheme.typography.titleLarge)
            Text("Rojo: posible bache. Violeta: posible lomo de toro. Gris: anomalía V0 sin tipo. Naranja: marca manual. Azul: recorrido.", style = MaterialTheme.typography.bodyMedium)
            Text("Las detecciones son experimentales y requieren revisión. No confirman un bache ni su gravedad.", style = MaterialTheme.typography.bodyMedium)
            Text("El tipo es una propuesta del modelo. El contexto describe la señal; no confirma el estado del pavimento.", style = MaterialTheme.typography.bodyMedium)
            TextButton(onClick = { showInfo = false }) { Text("Entendido") }
            data?.optJSONObject("detection_summary")?.let { summary ->
                Text("${summary.optInt("evaluated_trips")} recorridos evaluados", style = MaterialTheme.typography.bodySmall)
                val messages = listOf("not_evaluated_trips" to "sin datos suficientes o aptos", "pending_trips" to "pendientes de análisis",
                    "failed_trips" to "no pudieron analizarse", "unlocated_candidates" to "detecciones sin GPS cercano",
                    "truncated_trips" to "recorridos con más de 5000 detecciones")
                messages.forEach { (key, label) -> if (summary.optInt(key) > 0) Text("${summary.optInt(key)} $label", style = MaterialTheme.typography.bodySmall) }
            }
            if ((data?.optInt("unlocated_reports") ?: 0) > 0) Text("${data?.optInt("unlocated_reports")} marcas manuales sin GPS cercano.", style = MaterialTheme.typography.bodySmall)
        }
    }
}

@OptIn(ExperimentalMaterial3Api::class)
@Composable fun CentralAnalystPanel() {
    val scope = rememberCoroutineScope()
    var jobs by remember(CentralSession.userId) { mutableStateOf<List<JSONObject>>(emptyList()) }
    var selected by remember(CentralSession.userId) { mutableStateOf<JSONObject?>(null) }
    var choosing by remember { mutableStateOf(false) }
    var query by remember { mutableStateOf("") }
    var threshold by remember { mutableFloatStateOf(3.5f) }
    var segment by remember { mutableStateOf("20") }
    var result by remember(CentralSession.userId) { mutableStateOf<JSONObject?>(null) }
    var predictions by remember(CentralSession.userId) { mutableStateOf<JSONObject?>(null) }
    var signal by remember(CentralSession.userId) { mutableStateOf<JSONObject?>(null) }
    var applied by remember { mutableStateOf(JSONObject()) }
    fun refresh() { scope.launch { CentralSession.operation {
        jobs = objects(CentralSession.request("/v1/jobs?limit=100").getJSONArray("items"))
    } } }
    LaunchedEffect(CentralSession.userId, CentralSession.analyst) { if (CentralSession.analyst) refresh() }
    if (!CentralSession.analyst) { Text("La vista de analista requiere una cuenta autorizada."); return }
    LazyColumn(Modifier.fillMaxSize(), contentPadding = PaddingValues(20.dp), verticalArrangement = Arrangement.spacedBy(18.dp)) {
        item { VialCard {
            Row(verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(12.dp)) {
                VialIconTile(Icons.Default.Build)
                Column(Modifier.weight(1f)) {
                    Text("Espacio de análisis", style = MaterialTheme.typography.titleLarge)
                    Text("Calidad, eventos y señales", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                }
                IconButton(enabled = !CentralSession.busy, onClick = { refresh() }) { Icon(Icons.Default.Refresh, "Actualizar cargas", Modifier.size(20.dp)) }
            }
            VialPill("Experimental", color = VialAmber)
            OutlinedButton(onClick = { choosing = true }, modifier = Modifier.fillMaxWidth().heightIn(min = 52.dp), shape = RoundedCornerShape(12.dp)) {
                Text(selected?.let { friendlyTripName(it.getString("filename")) } ?: "Elegir recorrido", Modifier.weight(1f),
                    maxLines = 1, overflow = TextOverflow.Ellipsis)
                Icon(Icons.Default.KeyboardArrowDown, null, Modifier.size(20.dp))
            }
        } }
        selected?.let { job ->
            item { VialDisclosure("Parámetros del análisis", "Umbral ${"%.1f".format(threshold)} · segmentos de $segment m") {
                Text("Umbral: ${"%.1f".format(threshold)}", style = MaterialTheme.typography.titleSmall)
                Slider(value = threshold, onValueChange = { threshold = it }, valueRange = 2f..8f, steps = 59)
                OutlinedTextField(segment, { segment = it }, label = { Text("Longitud del segmento (m)") },
                    supportingText = { Text("10 a 100 m, en pasos de 5") }, singleLine = true,
                    modifier = Modifier.fillMaxWidth(), shape = RoundedCornerShape(12.dp))
            } }
            item { Column(verticalArrangement = Arrangement.spacedBy(8.dp)) {
                Button(enabled = !CentralSession.busy && job.getString("status") == "COMPLETED", modifier = Modifier.fillMaxWidth().heightIn(min = 52.dp),
                    shape = RoundedCornerShape(14.dp), onClick = { scope.launch { CentralSession.operation {
                        val owner = CentralSession.userId
                        val id = job.getString("job_id")
                        val length = segment.toIntOrNull() ?: 0
                        require(length in 10..100 && length % 5 == 0) { "La longitud debe estar entre 10 y 100 m, en pasos de 5 m" }
                        val parameters = JSONObject().put("threshold", kotlin.math.round(threshold * 10) / 10.0).put("segment_meters", length)
                        val data = CentralSession.request("/v1/jobs/$id/analysis", "POST", parameters)
                        val modelResult = runCatching { CentralSession.request("/v1/jobs/$id/predictions") }.getOrNull()
                        if (owner == CentralSession.userId && selected?.optString("job_id") == id) { result = data; signal = null; applied = parameters; predictions = modelResult }
                    } } }) { Text("Analizar recorrido") }
                OutlinedButton(enabled = !CentralSession.busy && job.getString("status") == "COMPLETED", modifier = Modifier.fillMaxWidth(),
                    shape = RoundedCornerShape(14.dp), onClick = { scope.launch { CentralSession.operation {
                        val id = job.getString("job_id")
                        val owner = CentralSession.userId
                        val updated = CentralSession.request("/v1/jobs/$id/shared-detections", "POST")
                        if (owner == CentralSession.userId && selected?.optString("job_id") == id) predictions = updated
                        CentralSession.loadMap()
                    } } }) { Text("Actualizar detecciones del mapa") }
                Text("El mapa compartido usa un umbral común de 3,5.", style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant)
            } }
        }
        predictions?.let { data ->
            item { VialDisclosure("Modelo predictivo del mapa", "Tipo de evento y contexto · experimental") {
                val model = data.optJSONObject("classification")
                val proposals = data.optJSONArray("events")?.let { objects(it) }
                    ?.mapNotNull { it.optJSONObject("classification") }
                    ?.filter { it.optString("status") == "CLASSIFIED" } ?: emptyList()
                Text("${proposals.count { it.optString("proposed_event_type") == "BACHE" }} posibles baches · ${proposals.count { it.optString("proposed_event_type") == "LOMO_DE_TORO" }} posibles lomos",
                    style = MaterialTheme.typography.bodyMedium)
                when (model?.optString("status")) {
                    "EVALUATED" -> Text("El modelo clasifica los candidatos del mapa. Puede omitir eventos; sus propuestas requieren revisión.", style = MaterialTheme.typography.bodySmall)
                    "PENDING_REANALYSIS" -> Text("Actualiza las detecciones del mapa para procesar esta carga con el modelo.", style = MaterialTheme.typography.bodySmall)
                    else -> Text("No se pudo clasificar: revisa que la captura incluya giroscopio, gravedad y una ventana completa con GPS.", style = MaterialTheme.typography.bodySmall)
                }
                model?.optString("model_version")?.takeIf { it.isNotBlank() }?.let { Text(it, style = MaterialTheme.typography.labelSmall) }
                Text("La intensidad de señal y el umbral individual de V0 se mantienen separados del tipo propuesto.", style = MaterialTheme.typography.bodySmall)
            } }
        }
        result?.let { data ->
            item { VialCard {
                val summary = data.getJSONObject("summary")
                val evaluated = summary.optString("detection_status") == "EVALUATED"
                Text("Resumen", style = MaterialTheme.typography.titleMedium)
                Row(Modifier.fillMaxWidth(), horizontalArrangement = Arrangement.spacedBy(16.dp)) {
                    VialMetric(if (evaluated) summary.optInt("event_count").toString() else "—", "Detecciones", Modifier.weight(1f))
                    VialMetric(data.getJSONArray("annotations").length().toString(), "Anotaciones", Modifier.weight(1f))
                }
                VialPill(when(summary.optString("quality_status")) { "OK" -> "Calidad adecuada"; "WARNING" -> "Calidad con avisos"; else -> "Revisar calidad" })
                if (!evaluated) Text("Inspección de captura. Detección individual no evaluada.", style = MaterialTheme.typography.bodySmall,
                    color = MaterialTheme.colorScheme.onSurfaceVariant)
            } }
            item { VialDisclosure("Calidad por sensor") {
                val sensors = data.getJSONObject("quality").getJSONObject("sensors")
                sensors.keys().forEach { name -> Text("$name · ${sensors.getJSONObject(name).optString("status")}", style = MaterialTheme.typography.bodySmall) }
            } }
            if (data.getJSONArray("events").length() > 0) item { VialSection("Eventos detectados") }
            items(objects(data.getJSONArray("events"))) { event ->
                OutlinedButton(enabled = !CentralSession.busy, modifier = Modifier.fillMaxWidth(), shape = RoundedCornerShape(14.dp),
                    onClick = { scope.launch { CentralSession.operation {
                        val id = selected?.getString("job_id") ?: return@operation
                        val owner = CentralSession.userId
                        val view = CentralSession.request("/v1/jobs/$id/analysis/events/${event.getString("event_id")}/signal", "POST", applied)
                        if (owner == CentralSession.userId && selected?.optString("job_id") == id && result === data) signal = view
                    } } }) {
                    Text(event.getString("event_id"), Modifier.weight(1f), style = MaterialTheme.typography.labelMedium)
                    Text("Ver señal", style = MaterialTheme.typography.labelMedium)
                }
            }
        }
        signal?.let { view ->
            item { VialCard {
                Text("${view.getString("event_id")} · señal", style = MaterialTheme.typography.titleMedium)
                SignalChart(view.getJSONArray("acceleration"), listOf("dynamic_magnitude", "smoothed_magnitude"), view.getDouble("center_seconds"), "Aceleración (m/s²)")
                SignalChart(view.getJSONArray("gyroscope"), listOf("magnitude"), view.getDouble("center_seconds"), "Giroscopio (rad/s)")
            } }
        }
        item { CentralFeedback() }
    }
    if (choosing) ModalBottomSheet(onDismissRequest = { choosing = false }) {
        Column(Modifier.fillMaxWidth().padding(horizontal = 20.dp).padding(bottom = 24.dp), verticalArrangement = Arrangement.spacedBy(12.dp)) {
            Row(verticalAlignment = Alignment.CenterVertically) {
                Text("Elegir recorrido", Modifier.weight(1f), style = MaterialTheme.typography.titleLarge)
                IconButton(onClick = { choosing = false }) { Icon(Icons.Default.Close, "Cerrar recorridos") }
            }
            OutlinedTextField(query, { query = it }, label = { Text("Buscar recorrido") }, singleLine = true,
                leadingIcon = { Icon(Icons.Default.Search, null) }, modifier = Modifier.fillMaxWidth(), shape = RoundedCornerShape(14.dp))
            Text("Hasta 100 cargas recientes", style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
            LazyColumn(Modifier.heightIn(max = 440.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) {
                val filtered = jobs.filter { it.getString("filename").contains(query, ignoreCase = true) }
                if (filtered.isEmpty()) item { VialEmpty("Sin recorridos", "Actualiza las cargas o cambia la búsqueda.", RouteSymbol) }
                items(filtered) { job ->
                    TextButton(onClick = { selected = job; result = null; signal = null; predictions = null; choosing = false }, modifier = Modifier.fillMaxWidth()) {
                        Column(Modifier.fillMaxWidth().padding(vertical = 8.dp), verticalArrangement = Arrangement.spacedBy(4.dp)) {
                            Text(friendlyTripName(job.getString("filename")), style = MaterialTheme.typography.titleSmall, maxLines = 1, overflow = TextOverflow.Ellipsis)
                            Text(when(job.getString("status")) { "COMPLETED" -> "Disponible"; "FAILED" -> "Requiere revisión"; else -> "En proceso" },
                                style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
                        }
                    }
                }
            }
        }
    }
}

private fun objects(array: JSONArray): List<JSONObject> = (0 until array.length()).map { array.getJSONObject(it) }

@Composable private fun SignalChart(rows: JSONArray, columns: List<String>, center: Double, title: String) {
    Text(title, style = MaterialTheme.typography.labelLarge)
    if (rows.length() == 0) { Text("Sin datos de este sensor en el intervalo."); return }
    val points = objects(rows)
    val values = points.flatMap { row -> columns.map { row.optDouble(it, Double.NaN) } }.filter { it.isFinite() }
    val low = minOf(0.0, values.minOrNull() ?: 0.0)
    val high = maxOf(1.0, values.maxOrNull() ?: 1.0)
    Text("Rango: ${"%.2f".format(low)} a ${"%.2f".format(high)}. Azul: magnitud; naranja: suavizada.", style = MaterialTheme.typography.bodySmall)
    val colors = listOf(Color(0xFF315D86), Color(0xFFD26B32))
    Canvas(Modifier.fillMaxWidth().height(190.dp)) {
        fun point(row: JSONObject, value: Double) = Offset(((row.getDouble("seconds_elapsed") - center + 5) / 10 * size.width).toFloat(), ((high - value) / (high - low) * size.height).toFloat())
        drawLine(Color.Gray, Offset(size.width / 2, 0f), Offset(size.width / 2, size.height), 1f)
        columns.forEachIndexed { index, column ->
            points.zipWithNext().forEach { (a, b) ->
                val av = a.optDouble(column, Double.NaN); val bv = b.optDouble(column, Double.NaN)
                if (av.isFinite() && bv.isFinite() && a.optInt("continuous_block") == b.optInt("continuous_block") && b.getDouble("seconds_elapsed") - a.getDouble("seconds_elapsed") <= 1)
                    drawLine(colors[index % colors.size], point(a, av), point(b, bv), 2f)
            }
        }
    }
    Text("${"%.1f".format(center-5)} s — ${"%.1f".format(center+5)} s", style = MaterialTheme.typography.bodySmall)
}
