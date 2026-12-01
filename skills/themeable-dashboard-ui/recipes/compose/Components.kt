// Jetpack Compose recipes. Needs AppTheme.kt (theme.py --formats compose-m3) and ThemeColors.kt (compose-colors).
// Not compiled by the author: build once in Android Studio and fix names/imports if your project differs.
// Choices: Material 3 components, status = glyph + text, minimum target from the token, TalkBack semantics, live regions for alerts.
import androidx.compose.foundation.BorderStroke
import androidx.compose.foundation.border
import androidx.compose.foundation.isSystemInDarkTheme
import androidx.compose.foundation.layout.*
import androidx.compose.foundation.shape.CircleShape
import androidx.compose.foundation.shape.RoundedCornerShape
import androidx.compose.material3.*
import androidx.compose.runtime.*
import androidx.compose.ui.Alignment
import androidx.compose.ui.Modifier
import androidx.compose.ui.graphics.Color
import androidx.compose.ui.semantics.*
import androidx.compose.ui.text.font.FontWeight
import androidx.compose.ui.unit.dp

enum class Status { Critical, Alert, Resolved, Info }
private fun Status.glyph() = when (this) { Status.Critical -> "▲"; Status.Alert -> "●"; Status.Resolved -> "✓"; Status.Info -> "ℹ" }

@Composable
private fun Status.text(): Color {
    val d = isSystemInDarkTheme()
    return when (this) {
        Status.Critical -> if (d) ThemeColors.CriticalTextDark else ThemeColors.CriticalTextLight
        Status.Alert -> if (d) ThemeColors.AlertTextDark else ThemeColors.AlertTextLight
        Status.Resolved -> if (d) ThemeColors.ResolvedTextDark else ThemeColors.ResolvedTextLight
        Status.Info -> if (d) ThemeColors.InfoTextDark else ThemeColors.InfoTextLight
    }
}

@Composable
private fun Status.fill(): Color {
    val d = isSystemInDarkTheme()
    return when (this) {
        Status.Critical -> if (d) ThemeColors.CriticalFillDark else ThemeColors.CriticalFillLight
        Status.Alert -> if (d) ThemeColors.AlertFillDark else ThemeColors.AlertFillLight
        Status.Resolved -> if (d) ThemeColors.ResolvedFillDark else ThemeColors.ResolvedFillLight
        Status.Info -> if (d) ThemeColors.InfoFillDark else ThemeColors.InfoFillLight
    }
}

enum class ButtonKind { Standard, Primary, Critical }

@Composable
fun AppButton(text: String, onClick: () -> Unit, modifier: Modifier = Modifier, kind: ButtonKind = ButtonKind.Standard, enabled: Boolean = true) {
    val scheme = MaterialTheme.colorScheme
    val (bg, fg) = when (kind) {
        ButtonKind.Standard -> scheme.surfaceVariant to scheme.onSurface
        ButtonKind.Primary -> scheme.primary to scheme.onPrimary
        ButtonKind.Critical -> scheme.error to scheme.onError
    }
    Button(
        onClick = onClick, enabled = enabled,
        modifier = modifier.defaultMinSize(minWidth = AppSpacing.minTarget, minHeight = AppSpacing.minTarget),
        colors = ButtonDefaults.buttonColors(containerColor = bg, contentColor = fg),
        border = BorderStroke(2.dp, if (kind == ButtonKind.Standard) scheme.outline else bg),
        shape = MaterialTheme.shapes.medium,
    ) { Text(text, fontWeight = FontWeight.SemiBold) }
}

@Composable
fun StatusChip(status: Status, label: String, modifier: Modifier = Modifier) {
    Row(
        modifier.border(2.dp, status.fill(), CircleShape).padding(horizontal = AppSpacing.space3).semantics(mergeDescendants = true) {},
        verticalAlignment = Alignment.CenterVertically, horizontalArrangement = Arrangement.spacedBy(AppSpacing.space1),
    ) {
        Text(status.glyph(), color = status.text(), modifier = Modifier.clearAndSetSemantics {})
        Text(label, color = status.text(), fontWeight = FontWeight.SemiBold, style = MaterialTheme.typography.labelLarge)
    }
}

@Composable
fun KpiCard(label: String, value: String?, modifier: Modifier = Modifier, delta: String? = null, asOf: String? = null, source: String? = null) {
    Surface(modifier.semantics(mergeDescendants = true) {}, color = MaterialTheme.colorScheme.surfaceVariant, shape = MaterialTheme.shapes.medium) {
        Column(Modifier.padding(AppSpacing.space3), verticalArrangement = Arrangement.spacedBy(AppSpacing.space1)) {
            Text(label, color = MaterialTheme.colorScheme.onSurfaceVariant, style = MaterialTheme.typography.labelLarge)
            Text(value ?: "MISSING", style = MaterialTheme.typography.headlineLarge, fontWeight = FontWeight.Bold)  // null is MISSING, never blank or zero
            delta?.let { Text(it, style = MaterialTheme.typography.bodyMedium) }
            val meta = listOfNotNull(asOf?.let { "As of $it" }, source?.let { "Source: $it" }).joinToString(" · ")
            if (meta.isNotEmpty()) Text(meta, color = MaterialTheme.colorScheme.onSurfaceVariant, style = MaterialTheme.typography.bodySmall)
        }
    }
}

@Composable
fun AppField(label: String, value: String, onValueChange: (String) -> Unit, modifier: Modifier = Modifier, hint: String? = null, error: String? = null, required: Boolean = false) {
    OutlinedTextField(
        value = value, onValueChange = onValueChange, isError = error != null, singleLine = true,
        label = { Text(label + if (required) " (required)" else "") },
        supportingText = { (error?.let { "▲ $it" } ?: hint)?.let { Text(it) } },
        modifier = modifier.defaultMinSize(minHeight = AppSpacing.minTarget).semantics { error?.let { error(it) } },
    )
}

@Composable
fun AlertBanner(status: Status, title: String, modifier: Modifier = Modifier, message: String? = null) {
    Row(
        modifier.border(2.dp, status.fill(), MaterialTheme.shapes.medium).padding(AppSpacing.space3)
            .semantics(mergeDescendants = true) { liveRegion = if (status == Status.Critical) LiveRegionMode.Assertive else LiveRegionMode.Polite },
        horizontalArrangement = Arrangement.spacedBy(AppSpacing.space3),
    ) {
        Text(status.glyph(), color = status.text(), modifier = Modifier.clearAndSetSemantics {})
        Column { Text(title, fontWeight = FontWeight.Bold, color = status.text()); message?.let { Text(it) } }
    }
}

/** Wraps ANY chart: takeaway sentence, equivalent data table, provenance. */
@Composable
fun ChartFrame(title: String, takeaway: String, modifier: Modifier = Modifier, headers: List<String> = emptyList(), rows: List<List<String?>> = emptyList(), meta: String? = null, content: @Composable () -> Unit) {
    var showTable by remember { mutableStateOf(false) }
    Surface(modifier, color = MaterialTheme.colorScheme.surfaceVariant, shape = MaterialTheme.shapes.large) {
        Column(Modifier.padding(AppSpacing.space4), verticalArrangement = Arrangement.spacedBy(AppSpacing.space2)) {
            Text(title, style = MaterialTheme.typography.titleMedium, fontWeight = FontWeight.Bold)
            Text(takeaway)
            content()
            if (rows.isNotEmpty()) {
                TextButton(onClick = { showTable = !showTable }, modifier = Modifier.defaultMinSize(minHeight = AppSpacing.minTarget)) {
                    Text(if (showTable) "Hide data table" else "Show data table")
                }
                if (showTable) {
                    Row { headers.forEach { Text(it, Modifier.weight(1f), fontWeight = FontWeight.Bold) } }
                    rows.forEach { r -> Row(Modifier.semantics(mergeDescendants = true) {}) { r.forEach { c -> Text(c ?: "MISSING", Modifier.weight(1f)) } } }
                }
            }
            meta?.let { Text(it, color = MaterialTheme.colorScheme.onSurfaceVariant, style = MaterialTheme.typography.bodySmall) }
        }
    }
}
