package com.monitoreovial.anotador.central

import android.content.Context
import android.content.Intent
import android.net.Uri
import android.os.SystemClock
import androidx.compose.runtime.getValue
import androidx.compose.runtime.mutableStateOf
import androidx.compose.runtime.setValue
import com.monitoreovial.anotador.BuildConfig
import kotlinx.coroutines.Dispatchers
import kotlinx.coroutines.delay
import kotlinx.coroutines.sync.Mutex
import kotlinx.coroutines.sync.withLock
import kotlinx.coroutines.withContext
import org.json.JSONObject
import java.io.File
import java.io.ByteArrayOutputStream
import java.net.HttpURLConnection
import java.net.URL

/** OAuth uses the external browser and PKCE. Tokens never enter WebView or preferences. */
object CentralSession {
    const val CALLBACK = "monitoreovial://auth/callback"
    var origin by mutableStateOf("")
        private set
    var userId by mutableStateOf<String?>(null)
        private set
    var email by mutableStateOf("")
        private set
    var analyst by mutableStateOf(false)
        private set
    var message by mutableStateOf("")
        private set
    var busy by mutableStateOf(false)
        private set
    var operationFailed by mutableStateOf(false)
        private set
    var map by mutableStateOf<JSONObject?>(null)
        private set
    var mapFilters by mutableStateOf(MapFilters())
        private set
    private var access: String? = null
    private var refresh: String? = null
    private var supabase = ""
    private var publishable = ""
    private var generation = 0
    private val refreshing = Mutex()
    private data class Pending(val verifier: String, val created: Long, val generation: Int)
    private var pending: Pending? = null

    fun initialize(context: Context) {
        if (origin.isEmpty()) origin = context.getSharedPreferences("central_config", Context.MODE_PRIVATE)
            .getString("origin", if (BuildConfig.DEBUG) "http://127.0.0.1:8001" else "") ?: ""
    }
    fun setOrigin(context: Context, input: String) {
        val value = normalizedOrigin(input, BuildConfig.DEBUG)
        signOutLocal()
        origin = value
        context.getSharedPreferences("central_config", Context.MODE_PRIVATE).edit().putString("origin", value).apply()
    }
    fun normalizedOrigin(input: String, debug: Boolean): String {
        val uri = java.net.URI(input.trim())
        require(uri.host != null && uri.userInfo == null && uri.query == null && uri.fragment == null && (uri.path.isNullOrEmpty() || uri.path == "/")) { "Usa el origen de la API, sin rutas ni parámetros" }
        require(uri.port == -1 || uri.port in 1..65535) { "Puerto de API no admitido" }
        require(uri.scheme == "https" || (debug && uri.scheme == "http" && uri.host in listOf("127.0.0.1", "localhost", "10.0.2.2"))) { "La API requiere HTTPS; HTTP local solo se admite en la APK de prueba" }
        return input.trim().trimEnd('/')
    }
    suspend fun beginGoogle(context: Context) = operation {
        normalizedOrigin(origin, BuildConfig.DEBUG)
        val config = http(origin + "/v1/client-config")
        val url = java.net.URI(config.getString("supabase_url"))
        require(url.scheme == "https" && url.host?.endsWith(".supabase.co") == true && url.userInfo == null && url.query == null && url.fragment == null && url.path.isNullOrEmpty()) { "Configuración de acceso no admitida" }
        supabase = url.toString()
        publishable = config.getString("publishable_key")
        require(publishable.startsWith("sb_publishable_")) { "Clave pública no admitida" }
        val verifier = OAuthPkce.verifier()
        pending = Pending(verifier, SystemClock.elapsedRealtime(), generation)
        val challenge = OAuthPkce.challenge(verifier)
        val login = Uri.parse(supabase + "/auth/v1/authorize").buildUpon()
            .appendQueryParameter("provider", "google").appendQueryParameter("redirect_to", CALLBACK)
            .appendQueryParameter("code_challenge", challenge).appendQueryParameter("code_challenge_method", "s256")
            .appendQueryParameter("prompt", "select_account").build()
        context.startActivity(Intent(Intent.ACTION_VIEW, login))
        message = "Completa el acceso en Google para volver a la aplicación."
    }
    suspend fun finishGoogle(uri: Uri?) {
        if (uri == null || uri.scheme != "monitoreovial" || uri.host != "auth" || uri.path != "/callback") return
        operation {
            val attempt = pending
            pending = null
            require(attempt != null && attempt.generation == generation && SystemClock.elapsedRealtime() - attempt.created in 0..600000) { "El intento venció. Inicia el acceso con Google nuevamente." }
            require(uri.getQueryParameter("error") == null) { "No se completó el acceso con Google." }
            val code = uri.getQueryParameter("code") ?: error("No se recibió el código de acceso")
            require(code.length in 1..2048)
            val result = http(supabase + "/auth/v1/token?grant_type=pkce", "POST",
                JSONObject().put("auth_code", code).put("code_verifier", attempt.verifier), publicKey = true)
            require(attempt.generation == generation) { "La cuenta cambió" }
            access = result.getString("access_token")
            refresh = result.getString("refresh_token")
            val who = request("/v1/me")
            userId = who.getString("user_id")
            analyst = who.getJSONObject("permissions").optBoolean("analyze_v0")
            email = result.getJSONObject("user").optString("email", "Cuenta autenticada")
            message = "Sesión iniciada."
            loadMap()
        }
    }
    suspend fun request(path: String, method: String = "GET", body: JSONObject? = null): JSONObject {
        require(path.startsWith("/v1/") && !path.contains("..") && !path.contains('\\'))
        val current = generation
        val first = access ?: error("Inicia sesión con Google")
        try { return http(origin + path, method, body, bearer = first).also { check(current == generation) { "La cuenta cambió" } } }
        catch (error: HttpFailure) {
            if (error.status != 401) throw error
        }
        try { refreshing.withLock {
            check(current == generation) { "La cuenta cambió" }
            if (access == first) {
                val updated = http(supabase + "/auth/v1/token?grant_type=refresh_token", "POST",
                    JSONObject().put("refresh_token", refresh ?: error("Inicia sesión nuevamente")), publicKey = true)
                check(current == generation) { "La cuenta cambió" }
                access = updated.getString("access_token"); refresh = updated.getString("refresh_token")
            }
        } } catch (error: HttpFailure) { if (error.status == 401) signOutLocal(); throw error }
        try { return http(origin + path, method, body, bearer = access).also { check(current == generation) { "La cuenta cambió" } } }
        catch (error: HttpFailure) { if (error.status == 401) signOutLocal(); throw error }
    }
    suspend fun loadMap(filters: MapFilters = mapFilters) {
        val current = generation
        val query = filters.query()
        val data = request("/v1/map?limit=5" + if (query.isEmpty()) "" else "&$query")
        if (current == generation) { mapFilters = filters; map = data }
    }
    suspend fun moreMap() {
        val before = map ?: return
        if (before.isNull("next_offset")) return
        val current = generation
        val query = mapFilters.query()
        val next = request("/v1/map?limit=5&offset=${before.getInt("next_offset")}" + if (query.isEmpty()) "" else "&$query")
        if (current != generation) return
        val combined = JSONObject(before.toString())
        val features = combined.getJSONArray("features")
        val added = next.getJSONArray("features")
        for (index in 0 until added.length()) features.put(added.getJSONObject(index))
        combined.put("trips_in_page", before.optInt("trips_in_page") + next.optInt("trips_in_page"))
        combined.put("unlocated_reports", before.optInt("unlocated_reports") + next.optInt("unlocated_reports"))
        val summary = combined.optJSONObject("detection_summary") ?: JSONObject()
        next.optJSONObject("detection_summary")?.let { incoming ->
            incoming.keys().forEach { key -> summary.put(key, summary.optInt(key) + incoming.optInt(key)) }
        }
        combined.put("detection_summary", summary)
        combined.put("next_offset", next.opt("next_offset"))
        map = combined
    }
    suspend fun upload(file: File) = operation {
        val current = generation
        val token = access ?: error("Inicia sesión antes de subir un ZIP")
        // No automatic upload retries: a response lost in transit may already have created a job.
        val job = withContext(Dispatchers.IO) {
            val connection = URL(origin + "/v1/jobs").openConnection() as HttpURLConnection
            try {
                connection.instanceFollowRedirects = false; connection.connectTimeout = 15000; connection.readTimeout = 60000
                connection.requestMethod = "POST"; connection.doOutput = true
                val boundary = "mv-${java.util.UUID.randomUUID()}"
                connection.setRequestProperty("Authorization", "Bearer $token")
                connection.setRequestProperty("Content-Type", "multipart/form-data; boundary=$boundary")
                val name = file.name.replace(Regex("[^A-Za-z0-9._-]"), "_")
                connection.setChunkedStreamingMode(64 * 1024)
                connection.outputStream.use { output ->
                    output.write(("--$boundary\r\nContent-Disposition: form-data; name=\"file\"; filename=\"$name\"\r\nContent-Type: application/zip\r\n\r\n").toByteArray())
                    file.inputStream().use { it.copyTo(output) }
                    output.write("\r\n--$boundary--\r\n".toByteArray())
                }
                if (connection.responseCode !in listOf(200, 202)) throw HttpFailure(connection.responseCode)
                JSONObject(connection.inputStream.bufferedReader().use { it.readText() })
            } finally { connection.disconnect() }
        }
        check(current == generation) { "La cuenta cambió" }
        message = "ZIP recibido. Esperando la inspección…"
        for (attempt in 0 until 30) {
            delay(1000)
            val status = request("/v1/jobs/${job.getString("job_id")}").getString("status")
            if (status == "COMPLETED") { loadMap(); message = "Recorrido disponible en el mapa general."; return@operation }
            if (status == "FAILED") error("El ZIP no pudo inspeccionarse. Revisa el recorrido en la web.")
        }
        message = "El ZIP sigue en proceso. Puedes actualizar el mapa más tarde."
    }
    suspend fun signOut() {
        val token = access
        signOutLocal()
        if (token != null) try { http(supabase + "/auth/v1/logout?scope=local", "POST", bearer = token, publicKey = true) }
        catch (_: Exception) { operationFailed = true; message = "Sesión local cerrada; no se pudo confirmar la revocación remota." }
    }
    fun signOutLocal() {
        generation++; pending = null; access = null; refresh = null; userId = null
        analyst = false; email = ""; map = null; message = "Sesión cerrada."; operationFailed = false
        mapFilters = MapFilters()
    }
    fun dismissMessage() { if (!busy) { message = ""; operationFailed = false } }
    suspend fun operation(action: suspend () -> Unit) {
        if (busy) return
        busy = true
        operationFailed = false
        message = ""
        try { action() }
        catch (cancelled: kotlinx.coroutines.CancellationException) { throw cancelled }
        catch (error: Exception) { operationFailed = true; message = when(error) {
            is HttpFailure -> error.message ?: "No se pudo completar"
            is IllegalArgumentException -> error.message ?: "Revisa los datos ingresados"
            else -> "No se pudo confirmar la operación. Revisa la conexión y el historial antes de repetir una carga."
        } }
        finally { busy = false }
    }
    private class HttpFailure(val status: Int): Exception(when(status) {
        401 -> "La sesión venció. Inicia sesión nuevamente."; 403 -> "Esta herramienta requiere permiso de analista."
        429 -> "Capacidad o cuota alcanzada. Inténtalo más tarde."; else -> "No se pudo completar la solicitud ($status)."
    })
    private suspend fun http(url: String, method: String = "GET", body: JSONObject? = null,
                             bearer: String? = null, publicKey: Boolean = false): JSONObject = withContext(Dispatchers.IO) {
        val connection = URL(url).openConnection() as HttpURLConnection
        try {
            connection.instanceFollowRedirects = false; connection.connectTimeout = 15000; connection.readTimeout = 120000
            connection.requestMethod = method
            bearer?.let { connection.setRequestProperty("Authorization", "Bearer $it") }
            if (publicKey) connection.setRequestProperty("apikey", publishable)
            if (body != null) {
                connection.doOutput = true; connection.setRequestProperty("Content-Type", "application/json")
                connection.outputStream.use { it.write(body.toString().toByteArray(Charsets.UTF_8)) }
            }
            if (connection.responseCode !in 200..299) throw HttpFailure(connection.responseCode)
            if (connection.responseCode == 204) JSONObject() else {
                val bytes = connection.inputStream.use { input ->
                    val output = ByteArrayOutputStream()
                    val buffer = ByteArray(64 * 1024)
                    while (true) {
                        val count = input.read(buffer)
                        if (count < 0) break
                        require(output.size() + count <= 32 * 1024 * 1024) { "La respuesta supera el tamaño admitido" }
                        output.write(buffer, 0, count)
                    }
                    output.toByteArray()
                }
                val text = String(bytes, Charsets.UTF_8)
                if (text.trimStart().startsWith("[")) JSONObject().put("items", org.json.JSONArray(text)) else JSONObject(text)
            }
        } finally { connection.disconnect() }
    }
}
