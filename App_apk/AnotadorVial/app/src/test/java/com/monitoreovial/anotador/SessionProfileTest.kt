package com.monitoreovial.anotador

import com.monitoreovial.anotador.capture.SessionProfile
import org.junit.Assert.*
import org.junit.Test

class SessionProfileTest {
    @Test fun blanksAreExplicitlyUnknown() {
        val json = SessionProfile().toJson()
        assertTrue(json.contains("\"vehicle_model\":null"))
        assertTrue(json.contains("\"missing_fields\":[\"vehicle_id\""))
        assertFalse(json.contains("2.5"))
    }
    @Test fun validatesPassAndEscapesFreeText() {
        val json = SessionProfile(mapOf("vehicle_model" to "Modelo \"A\"", "pass_index" to "2", "notes" to "Uno\nDos")).toJson()
        assertTrue(json.contains("\"pass_index\":2"))
        assertTrue(json.contains("Modelo \\\"A\\\""))
        assertTrue(json.contains("Uno\\nDos"))
        for (value in listOf("-1", "0", "abc", "1.5")) {
            try { SessionProfile(mapOf("pass_index" to value)).validate(); fail("Invalid pass accepted") }
            catch (_: IllegalArgumentException) { }
        }
    }
}
