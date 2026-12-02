package com.monitoreovial.anotador.capture

import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.platform.LocalContext
import androidx.compose.ui.unit.dp
import android.content.Context

@Composable fun SessionProfilePanel(enabled: Boolean) {
    val prefs = LocalContext.current.getSharedPreferences("session_profile", Context.MODE_PRIVATE)
    var fields by remember { mutableStateOf(SessionProfile.labels.keys.associateWith { prefs.getString(it, "").orEmpty() }) }
    var message by remember { mutableStateOf("") }
    Text("Guarda los datos antes de iniciar. Los campos vacíos quedarán como desconocidos.", style = MaterialTheme.typography.bodySmall)
    for ((key,label) in SessionProfile.labels) {
        OutlinedTextField(fields[key].orEmpty(), { if (it.length <= if (key == "notes") 1000 else 200) { fields = fields + (key to it); message = "" } },
            label = { Text(label) }, enabled = enabled, singleLine = key != "notes", modifier = Modifier.fillMaxWidth())
        Spacer(Modifier.height(6.dp))
    }
    TextButton(enabled = enabled, onClick = {
        try {
            SessionProfile(fields).validate()
            val editor = prefs.edit(); fields.forEach { (key,value) -> editor.putString(key,value.trim()) }
            check(editor.commit()) { "No se pudo guardar la ficha" }
            message = "Ficha guardada para las próximas capturas."
        } catch (error: Exception) { message = error.message ?: "Revisa la ficha" }
    }) { Text("Guardar ficha") }
    if (message.isNotEmpty()) Text(message, style = MaterialTheme.typography.bodySmall)
}
