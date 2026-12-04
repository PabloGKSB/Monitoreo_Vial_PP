package com.monitoreovial.anotador.ui

import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.background
import androidx.compose.foundation.clickable
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material.icons.Icons
import androidx.compose.material.icons.filled.KeyboardArrowDown
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.runtime.saveable.rememberSaveable
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.draw.rotate
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.graphics.SolidColor
import androidx.compose.ui.graphics.StrokeCap
import androidx.compose.ui.graphics.StrokeJoin
import androidx.compose.ui.graphics.vector.ImageVector
import androidx.compose.ui.graphics.vector.path
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp
import androidx.compose.ui.unit.sp

val VialTeal = Color(0xFF168773)
val VialAmber = Color(0xFFC28732)
val VialRed = Color(0xFFCE5260)

val MapSymbol = ImageVector.Builder("VialMap", 24.dp, 24.dp, 24f, 24f).apply {
    path(fill = null, stroke = SolidColor(Color.Black), strokeLineWidth = 1.7f,
        strokeLineCap = StrokeCap.Round, strokeLineJoin = StrokeJoin.Round) {
        moveTo(3f, 5f); lineTo(9f, 3f); lineTo(15f, 5f); lineTo(21f, 3f)
        lineTo(21f, 19f); lineTo(15f, 21f); lineTo(9f, 19f); lineTo(3f, 21f); close()
        moveTo(9f, 3f); lineTo(9f, 19f); moveTo(15f, 5f); lineTo(15f, 21f)
    }
}.build()

val RouteSymbol = ImageVector.Builder("VialRoute", 24.dp, 24.dp, 24f, 24f).apply {
    path(fill = null, stroke = SolidColor(Color.Black), strokeLineWidth = 1.8f,
        strokeLineCap = StrokeCap.Round, strokeLineJoin = StrokeJoin.Round) {
        moveTo(7f, 3f); lineTo(3f, 21f); moveTo(17f, 3f); lineTo(21f, 21f)
        moveTo(12f, 4f); lineTo(12f, 7f); moveTo(12f, 11f); lineTo(12f, 14f)
        moveTo(12f, 18f); lineTo(12f, 21f)
    }
}.build()

val UploadSymbol = ImageVector.Builder("VialUpload", 24.dp, 24.dp, 24f, 24f).apply {
    path(fill = null, stroke = SolidColor(Color.Black), strokeLineWidth = 1.8f,
        strokeLineCap = StrokeCap.Round, strokeLineJoin = StrokeJoin.Round) {
        moveTo(12f, 16f); lineTo(12f, 3f); moveTo(7f, 8f); lineTo(12f, 3f); lineTo(17f, 8f)
        moveTo(4f, 15f); lineTo(4f, 21f); lineTo(20f, 21f); lineTo(20f, 15f)
    }
}.build()

@Composable fun VialTheme(dark: Boolean, content: @Composable () -> Unit) {
    val colors = if (dark) darkColorScheme(
        primary = Color(0xFF77DAC3), onPrimary = Color(0xFF003B31),
        primaryContainer = Color(0xFF1B4B43), onPrimaryContainer = Color(0xFFB5F1E1),
        secondary = Color(0xFFB2C5D5), onSecondary = Color(0xFF1C3444),
        secondaryContainer = Color(0xFF283B49), onSecondaryContainer = Color(0xFFD6E6EF),
        tertiary = Color(0xFFE8BA79), background = Color(0xFF0D161E),
        surface = Color(0xFF15232D), surfaceVariant = Color(0xFF1D2D38),
        surfaceContainer = Color(0xFF172630), surfaceContainerHigh = Color(0xFF20323E),
        onBackground = Color(0xFFE4EDF2), onSurface = Color(0xFFE4EDF2),
        onSurfaceVariant = Color(0xFFA3B5C1), outline = Color(0xFF617683),
        outlineVariant = Color(0xFF2B3E4A), error = Color(0xFFFFA6AD)
    ) else lightColorScheme(
        primary = Color(0xFF086C5C), onPrimary = Color.White,
        primaryContainer = Color(0xFFDDF3EB), onPrimaryContainer = Color(0xFF064D40),
        secondary = Color(0xFF536C7D), onSecondary = Color.White,
        secondaryContainer = Color(0xFFE5EDF3), onSecondaryContainer = Color(0xFF263F51),
        tertiary = Color(0xFF95611D), background = Color(0xFFF3F6F8),
        surface = Color.White, surfaceVariant = Color(0xFFEBF0F3),
        surfaceContainer = Color(0xFFF6F8FA), surfaceContainerHigh = Color(0xFFEDF2F5),
        onBackground = Color(0xFF192F3C), onSurface = Color(0xFF192F3C),
        onSurfaceVariant = Color(0xFF647986), outline = Color(0xFF8497A2),
        outlineVariant = Color(0xFFDCE5EB), error = Color(0xFFAD3443)
    )
    val type = Typography(
        headlineLarge = androidx.compose.ui.text.TextStyle(fontSize = 32.sp, lineHeight = 38.sp, fontWeight = FontWeight.SemiBold),
        headlineMedium = androidx.compose.ui.text.TextStyle(fontSize = 28.sp, lineHeight = 34.sp, fontWeight = FontWeight.SemiBold),
        headlineSmall = androidx.compose.ui.text.TextStyle(fontSize = 24.sp, lineHeight = 30.sp, fontWeight = FontWeight.SemiBold),
        titleLarge = androidx.compose.ui.text.TextStyle(fontSize = 21.sp, lineHeight = 27.sp, fontWeight = FontWeight.SemiBold),
        titleMedium = androidx.compose.ui.text.TextStyle(fontSize = 16.sp, lineHeight = 22.sp, fontWeight = FontWeight.SemiBold),
        titleSmall = androidx.compose.ui.text.TextStyle(fontSize = 14.sp, lineHeight = 20.sp, fontWeight = FontWeight.Medium),
        bodyLarge = androidx.compose.ui.text.TextStyle(fontSize = 16.sp, lineHeight = 23.sp),
        bodyMedium = androidx.compose.ui.text.TextStyle(fontSize = 14.sp, lineHeight = 21.sp),
        bodySmall = androidx.compose.ui.text.TextStyle(fontSize = 12.sp, lineHeight = 18.sp),
        labelLarge = androidx.compose.ui.text.TextStyle(fontSize = 14.sp, lineHeight = 20.sp, fontWeight = FontWeight.SemiBold),
        labelMedium = androidx.compose.ui.text.TextStyle(fontSize = 12.sp, lineHeight = 16.sp, fontWeight = FontWeight.Medium),
        labelSmall = androidx.compose.ui.text.TextStyle(fontSize = 11.sp, lineHeight = 15.sp, fontWeight = FontWeight.Medium)
    )
    MaterialTheme(colorScheme = colors, typography = type, shapes = Shapes(
        extraSmall = RoundedCornerShape(8.dp), small = RoundedCornerShape(12.dp),
        medium = RoundedCornerShape(16.dp), large = RoundedCornerShape(22.dp),
        extraLarge = RoundedCornerShape(28.dp)), content = content)
}

@Composable fun VialCard(modifier: Modifier = Modifier, tint: Boolean = false,
                        content: @Composable ColumnScope.() -> Unit) {
    Surface(modifier.fillMaxWidth(), shape = RoundedCornerShape(20.dp),
        color = if (tint) MaterialTheme.colorScheme.primaryContainer else MaterialTheme.colorScheme.surface,
        border = BorderStroke(1.dp, MaterialTheme.colorScheme.outlineVariant.copy(alpha = .65f))) {
        Column(Modifier.padding(18.dp), verticalArrangement = Arrangement.spacedBy(14.dp), content = content)
    }
}

@Composable fun VialIconTile(icon: ImageVector, modifier: Modifier = Modifier,
                            color: Color = MaterialTheme.colorScheme.primary) {
    Box(modifier.size(42.dp).background(color.copy(alpha = .12f), RoundedCornerShape(13.dp)),
        contentAlignment = Alignment.Center) { Icon(icon, null, Modifier.size(22.dp), tint = color) }
}

@Composable fun VialPill(text: String, modifier: Modifier = Modifier,
                        color: Color = MaterialTheme.colorScheme.primary) {
    Row(modifier.background(color.copy(alpha = .12f), RoundedCornerShape(50.dp))
        .padding(horizontal = 9.dp, vertical = 5.dp), verticalAlignment = Alignment.CenterVertically,
        horizontalArrangement = Arrangement.spacedBy(5.dp)) {
        Box(Modifier.size(5.dp).background(color, RoundedCornerShape(50.dp)))
        Text(text, style = MaterialTheme.typography.labelSmall, color = color, maxLines = 1)
    }
}

@Composable fun VialSection(title: String, action: String? = null, onAction: () -> Unit = {}) {
    Row(Modifier.fillMaxWidth(), verticalAlignment = Alignment.CenterVertically) {
        Text(title, Modifier.weight(1f), style = MaterialTheme.typography.titleMedium)
        if (action != null) TextButton(onClick = onAction, contentPadding = PaddingValues(horizontal = 4.dp)) {
            Text(action, style = MaterialTheme.typography.labelMedium)
        }
    }
}

@Composable fun VialMetric(value: String, label: String, modifier: Modifier = Modifier) {
    Column(modifier, verticalArrangement = Arrangement.spacedBy(3.dp)) {
        Text(value, style = MaterialTheme.typography.headlineSmall)
        Text(label, style = MaterialTheme.typography.labelSmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
    }
}

@Composable fun VialDisclosure(title: String, subtitle: String? = null, modifier: Modifier = Modifier,
                              content: @Composable ColumnScope.() -> Unit) {
    var expanded by rememberSaveable { mutableStateOf(false) }
    Surface(modifier.fillMaxWidth(), color = MaterialTheme.colorScheme.surface,
        shape = RoundedCornerShape(16.dp), border = BorderStroke(1.dp, MaterialTheme.colorScheme.outlineVariant.copy(alpha = .65f))) {
        Column {
            Row(Modifier.fillMaxWidth().clickable { expanded = !expanded }.padding(16.dp),
                verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(10.dp)) {
                Column(Modifier.weight(1f)) {
                    Text(title, style = MaterialTheme.typography.titleSmall)
                    if (subtitle != null) Text(subtitle, style = MaterialTheme.typography.bodySmall,
                        color = MaterialTheme.colorScheme.onSurfaceVariant)
                }
                Icon(Icons.Default.KeyboardArrowDown, if (expanded) "Ocultar $title" else "Mostrar $title",
                    Modifier.size(20.dp).rotate(if (expanded) 180f else 0f), tint = MaterialTheme.colorScheme.onSurfaceVariant)
            }
            if (expanded) Column(Modifier.padding(start = 16.dp, end = 16.dp, bottom = 16.dp),
                verticalArrangement = Arrangement.spacedBy(10.dp), content = content)
        }
    }
}

fun friendlyTripName(value: String): String = value.removeSuffix(".zip")
    .replace(Regex("_\\d{8}_\\d{6}_\\d{3}$"), "").replace('_', ' ').trim().ifBlank { "Recorrido" }

@Composable fun VialEmpty(title: String, detail: String, icon: ImageVector) {
    Column(Modifier.fillMaxWidth().padding(vertical = 24.dp), horizontalAlignment = Alignment.CenterHorizontally,
        verticalArrangement = Arrangement.spacedBy(10.dp)) {
        VialIconTile(icon)
        Text(title, style = MaterialTheme.typography.titleMedium)
        Text(detail, style = MaterialTheme.typography.bodySmall, color = MaterialTheme.colorScheme.onSurfaceVariant)
    }
}
