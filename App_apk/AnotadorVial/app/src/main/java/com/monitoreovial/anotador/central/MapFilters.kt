package com.monitoreovial.anotador.central

import java.net.URLEncoder
import java.time.LocalDate
import java.time.ZoneId

data class MapFilters(val since: String = "", val until: String = "", val kind: String = "",
                      val eventType: String = "", val bbox: String = "") {
    fun query(zone: ZoneId = ZoneId.systemDefault()): String {
        fun date(value: String): LocalDate? = try { value.takeIf { it.isNotBlank() }?.let { LocalDate.parse(it) } }
            catch (_: java.time.DateTimeException) { throw IllegalArgumentException("Usa fechas válidas con formato AAAA-MM-DD") }
        val start = date(since)
        val end = date(until)
        require(start == null || end == null || !end.isBefore(start)) { "La fecha final debe ser igual o posterior a la inicial" }
        require(kind in listOf("", "route", "report", "candidate")) { "Capa no válida" }
        require(eventType in listOf("", "BACHE", "LOMO_DE_TORO", "CAMINO_MALO", "GIRO", "OTRO")) { "Tipo de marca no válido" }
        val values = mutableListOf<Pair<String,String>>()
        start?.let { values.add("since" to it.atStartOfDay(zone).toInstant().toString()) }
        end?.let { values.add("until" to it.plusDays(1).atStartOfDay(zone).toInstant().toString()) }
        if (kind.isNotEmpty()) values.add("kind" to kind)
        if (eventType.isNotEmpty()) values.add("event_type" to eventType)
        if (bbox.isNotBlank()) {
            val b = bbox.split(',').map { it.trim().toDoubleOrNull() }
            require(b.size == 4 && b.all { it != null && it.isFinite() }) { "Completa las cuatro coordenadas del área" }
            val x = b.map { it!! }
            require(x[0] >= -180 && x[2] <= 180 && x[0] < x[2] && x[1] >= -90 && x[3] <= 90 && x[1] < x[3]) { "Revisa los límites del área" }
            values.add("bbox" to x.joinToString(","))
        }
        return values.joinToString("&") { (key,value) -> key + "=" + URLEncoder.encode(value,"UTF-8") }
    }
}
