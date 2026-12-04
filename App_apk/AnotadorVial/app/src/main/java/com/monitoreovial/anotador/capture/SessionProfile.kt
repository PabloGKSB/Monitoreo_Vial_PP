package com.monitoreovial.anotador.capture

/** Operator-provided facts, preserved as unknown when blank. No invented defaults. */
data class SessionProfile(val fields: Map<String, String> = emptyMap()) {
    companion object {
        val labels = linkedMapOf(
            "vehicle_id" to "Vehículo (identificador sin patente)", "vehicle_model" to "Modelo del vehículo",
            "mount_position" to "Ubicación del soporte", "mount_orientation" to "Orientación del teléfono",
            "mount_tightness" to "Fijación del soporte", "corridor_id" to "Ruta o corredor",
            "direction" to "Sentido", "pass_index" to "Número de pasada",
            "operator_role" to "Rol de quien marca", "annotation_semantics" to "Momento del marcado (durante/después)",
            "notes" to "Observaciones")
    }
    fun validate() {
        require(fields.keys.all { it in labels }) { "Campo de ficha desconocido" }
        for ((key, value) in fields) require(value.length <= if (key == "notes") 1000 else 200) { "Texto demasiado largo" }
        val pass = fields["pass_index"].orEmpty().trim()
        require(pass.isEmpty() || (pass.toIntOrNull() ?: 0) > 0) { "La pasada debe ser un entero positivo" }
    }
    fun toJson(): String {
        validate()
        val items = labels.keys.map { key ->
            val value = fields[key].orEmpty().trim()
            ImuArchive.jsonText(key) + ":" + if (value.isEmpty()) "null" else if (key == "pass_index") value.toInt().toString() else ImuArchive.jsonText(value)
        }
        val missing = labels.keys.filter { fields[it].isNullOrBlank() }.joinToString(",") { ImuArchive.jsonText(it) }
        return "{\"profile_version\":\"session-profile-1\"," + items.joinToString(",") + ",\"missing_fields\":[$missing]}"
    }
}
