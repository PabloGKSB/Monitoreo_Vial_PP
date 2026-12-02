package com.monitoreovial.anotador.central

import androidx.compose.foundation.layout.*
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Modifier
import androidx.compose.ui.unit.dp
import com.monitoreovial.anotador.ui.VialDisclosure
import kotlinx.coroutines.launch

@Composable fun MapFilterPanel() {
    var value by remember(CentralSession.userId) { mutableStateOf(CentralSession.mapFilters) }
    var area by remember(CentralSession.userId) { mutableStateOf(CentralSession.mapFilters.bbox.split(',').takeIf { it.size == 4 } ?: List(4) { "" }) }
    val scope = rememberCoroutineScope()
    VialDisclosure("Filtrar mapa", "Fecha de carga, capas y marcas") {
        OutlinedTextField(value.since, { value = value.copy(since = it) }, label = { Text("Desde · AAAA-MM-DD") }, singleLine = true, modifier = Modifier.fillMaxWidth())
        OutlinedTextField(value.until, { value = value.copy(until = it) }, label = { Text("Hasta inclusive · AAAA-MM-DD") }, singleLine = true, modifier = Modifier.fillMaxWidth())
        Text("Fechas de carga en la zona horaria del teléfono.", style = MaterialTheme.typography.bodySmall)
        MapChoice("Capa", value.kind, linkedMapOf("" to "Todas", "route" to "Recorridos", "report" to "Marcas manuales", "candidate" to "Candidatos automáticos")) { value = value.copy(kind = it) }
        MapChoice("Tipo de marca manual", value.eventType, linkedMapOf("" to "Todas", "BACHE" to "Bache", "LOMO_DE_TORO" to "Lomo de toro", "CAMINO_MALO" to "Camino malo", "GIRO" to "Giro", "OTRO" to "Otro")) { value = value.copy(eventType = it) }
        VialDisclosure("Área geográfica", "Límites opcionales en grados WGS84") {
            for ((i,label) in listOf("Oeste · longitud", "Sur · latitud", "Este · longitud", "Norte · latitud").withIndex()) {
                OutlinedTextField(area[i], { text -> area = area.mapIndexed { j,old -> if (j == i) text else old } },
                    label = { Text(label) }, singleLine = true, modifier = Modifier.fillMaxWidth())
            }
        }
        Row(horizontalArrangement = Arrangement.spacedBy(8.dp)) {
            Button(enabled = !CentralSession.busy, onClick = { scope.launch {
                CentralSession.operation {
                    val updated = value.copy(bbox = if (area.all { it.isBlank() }) "" else area.joinToString(","))
                    updated.query(); CentralSession.loadMap(updated)
                }
            } }) { Text("Aplicar") }
            TextButton(enabled = !CentralSession.busy, onClick = { scope.launch {
                CentralSession.operation { CentralSession.loadMap(MapFilters()); value = MapFilters(); area = List(4) { "" } }
            } }) { Text("Limpiar") }
        }
        if (CentralSession.mapFilters != MapFilters()) Text("Filtros aplicados al mapa y sus siguientes páginas.", style = MaterialTheme.typography.bodySmall)
        CentralFeedback()
    }
}

@Composable private fun MapChoice(label: String, current: String, values: Map<String,String>, select: (String) -> Unit) {
    var open by remember { mutableStateOf(false) }
    Box {
        TextButton(onClick = { open = true }) { Text("$label: ${values[current]}") }
        DropdownMenu(expanded = open, onDismissRequest = { open = false }) {
            values.forEach { (key,value) -> DropdownMenuItem(text = { Text(value) }, onClick = { select(key); open = false }) }
        }
    }
}
