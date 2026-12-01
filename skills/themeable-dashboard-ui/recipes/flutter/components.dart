// Flutter recipes (Material 3). Needs app_theme.dart (theme.py --formats flutter).
// Analyzed and widget-tested in CI (Flutter stable 3.50.1: labels, minimum size, no overflow at 200% text), never run on a device.
// Choices: Semantics on custom widgets, status = glyph + text, minimum target from the token, text scales with the system.
import 'package:flutter/material.dart';
import 'app_theme.dart';

enum Status { critical, alert, resolved, info }

String _glyph(Status s) => switch (s) { Status.critical => '▲', Status.alert => '●', Status.resolved => '✓', Status.info => 'ℹ' };

bool _dark(BuildContext c) => Theme.of(c).brightness == Brightness.dark;

Color _text(BuildContext c, Status s) {
  final d = _dark(c);
  return switch (s) {
    Status.critical => d ? AppColors.criticalTextDark : AppColors.criticalTextLight,
    Status.alert => d ? AppColors.alertTextDark : AppColors.alertTextLight,
    Status.resolved => d ? AppColors.resolvedTextDark : AppColors.resolvedTextLight,
    Status.info => d ? AppColors.infoTextDark : AppColors.infoTextLight,
  };
}

Color _fill(BuildContext c, Status s) {
  final d = _dark(c);
  return switch (s) {
    Status.critical => d ? AppColors.criticalFillDark : AppColors.criticalFillLight,
    Status.alert => d ? AppColors.alertFillDark : AppColors.alertFillLight,
    Status.resolved => d ? AppColors.resolvedFillDark : AppColors.resolvedFillLight,
    Status.info => d ? AppColors.infoFillDark : AppColors.infoFillLight,
  };
}

enum ButtonKind { standard, primary, critical }

class AppButton extends StatelessWidget {
  const AppButton({super.key, required this.label, required this.onPressed, this.kind = ButtonKind.standard});
  final String label;
  final VoidCallback? onPressed;
  final ButtonKind kind;

  @override
  Widget build(BuildContext context) {
    final s = Theme.of(context).colorScheme;
    final (bg, fg) = switch (kind) {
      ButtonKind.standard => (s.surfaceContainerHighest, s.onSurface),
      ButtonKind.primary => (s.primary, s.onPrimary),
      ButtonKind.critical => (s.error, s.onError),
    };
    return FilledButton(
      onPressed: onPressed,
      style: FilledButton.styleFrom(
        backgroundColor: bg, foregroundColor: fg,
        minimumSize: const Size(AppSpace.minTarget, AppSpace.minTarget),
        side: BorderSide(color: kind == ButtonKind.standard ? s.outline : bg, width: 2),
      ),
      child: Text(label, style: const TextStyle(fontWeight: FontWeight.w600)),
    );
  }
}

class StatusChip extends StatelessWidget {
  const StatusChip({super.key, required this.status, required this.label});
  final Status status;
  final String label;

  @override
  Widget build(BuildContext context) {
    final c = _text(context, status);
    return Semantics(
      container: true, label: label,
      child: ExcludeSemantics(
        child: Container(
          padding: const EdgeInsets.symmetric(horizontal: AppSpace.space3),
          decoration: BoxDecoration(border: Border.all(color: _fill(context, status), width: 2), borderRadius: BorderRadius.circular(999)),
          child: Row(mainAxisSize: MainAxisSize.min, children: [
            Text(_glyph(status), style: TextStyle(color: c)),
            const SizedBox(width: AppSpace.space1),
            Text(label, style: TextStyle(color: c, fontWeight: FontWeight.w600)),
          ]),
        ),
      ),
    );
  }
}

class KpiCard extends StatelessWidget {
  const KpiCard({super.key, required this.label, required this.value, this.delta, this.asOf, this.source});
  final String label;
  final String? value; // null is shown as MISSING, never blank or zero
  final String? delta, asOf, source;

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context);
    final meta = [if (asOf != null) 'As of $asOf', if (source != null) 'Source: $source'].join(' · ');
    return Semantics(
      container: true,
      child: Container(
        padding: const EdgeInsets.all(AppSpace.space3),
        decoration: BoxDecoration(color: t.colorScheme.surfaceContainerHighest, borderRadius: BorderRadius.circular(AppSpace.space2)),
        child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
          Text(label, style: t.textTheme.labelLarge?.copyWith(color: t.colorScheme.onSurfaceVariant)),
          Text(value ?? 'MISSING', style: t.textTheme.headlineMedium?.copyWith(fontWeight: FontWeight.bold, fontFeatures: const [FontFeature.tabularFigures()])),
          if (delta != null) Text(delta!),
          if (meta.isNotEmpty) Text(meta, style: t.textTheme.bodySmall?.copyWith(color: t.colorScheme.onSurfaceVariant)),
        ]),
      ),
    );
  }
}

class AppField extends StatelessWidget {
  const AppField({super.key, required this.label, required this.controller, this.hint, this.error, this.required = false});
  final String label;
  final TextEditingController controller;
  final String? hint, error;
  final bool required;

  @override
  Widget build(BuildContext context) {
    return ConstrainedBox(
      constraints: const BoxConstraints(minHeight: AppSpace.minTarget),
      child: TextField(
        controller: controller,
        decoration: InputDecoration(
          labelText: label + (required ? ' (required)' : ''),
          helperText: hint,
          errorText: error == null ? null : '▲ $error',
          border: const OutlineInputBorder(),
        ),
      ),
    );
  }
}

class AlertBanner extends StatelessWidget {
  const AlertBanner({super.key, required this.status, required this.title, this.message});
  final Status status;
  final String title;
  final String? message;

  @override
  Widget build(BuildContext context) {
    final c = _text(context, status);
    return Semantics(
      liveRegion: true, container: true,
      child: Container(
        padding: const EdgeInsets.all(AppSpace.space3),
        decoration: BoxDecoration(border: Border.all(color: _fill(context, status), width: 2), borderRadius: BorderRadius.circular(AppSpace.space2)),
        child: Row(crossAxisAlignment: CrossAxisAlignment.start, children: [
          ExcludeSemantics(child: Text(_glyph(status), style: TextStyle(color: c))),
          const SizedBox(width: AppSpace.space3),
          Expanded(child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
            Text(title, style: TextStyle(color: c, fontWeight: FontWeight.bold)),
            if (message != null) Text(message!),
          ])),
        ]),
      ),
    );
  }
}

/// Wraps ANY chart: takeaway sentence, equivalent data table, provenance.
class ChartFrame extends StatelessWidget {
  const ChartFrame({super.key, required this.title, required this.takeaway, required this.child, this.headers = const [], this.rows = const [], this.meta});
  final String title, takeaway;
  final Widget child;
  final List<String> headers;
  final List<List<String?>> rows;
  final String? meta;

  @override
  Widget build(BuildContext context) {
    final t = Theme.of(context);
    return Card(
      child: Padding(
        padding: const EdgeInsets.all(AppSpace.space4),
        child: Column(crossAxisAlignment: CrossAxisAlignment.start, children: [
          Text(title, style: t.textTheme.titleMedium?.copyWith(fontWeight: FontWeight.bold)),
          Text(takeaway),
          child,
          if (rows.isNotEmpty)
            ExpansionTile(
              title: const Text('Data table'),
              children: [
                Row(children: [for (final h in headers) Expanded(child: Text(h, style: const TextStyle(fontWeight: FontWeight.bold)))]),
                for (final r in rows) Row(children: [for (final c in r) Expanded(child: Text(c ?? 'MISSING'))]),
              ],
            ),
          if (meta != null) Text(meta!, style: t.textTheme.bodySmall),
        ]),
      ),
    );
  }
}
