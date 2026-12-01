import 'package:flutter/material.dart';
import 'package:flutter_test/flutter_test.dart';
import 'package:ui_check/app_theme.dart';
import 'package:ui_check/components.dart';

Widget gallery(ThemeData theme, {double textScale = 1.0}) {
  return MaterialApp(
    theme: theme,
    builder: (context, child) => MediaQuery(data: MediaQuery.of(context).copyWith(textScaler: TextScaler.linear(textScale)), child: child!),
    home: Scaffold(
      body: SingleChildScrollView(
        child: Column(children: [
          AppButton(label: 'Save', onPressed: () {}),
          const StatusChip(status: Status.critical, label: 'Overdue'),
          const KpiCard(label: 'Open cases', value: null, source: 'field report'),
          AppField(label: 'Age', controller: TextEditingController(), required: true, error: 'Enter a number'),
          const AlertBanner(status: Status.critical, title: 'Sync failed', message: 'Saved on this device'),
          const ChartFrame(title: 'Open cases by area', takeaway: 'Area A has the most.',
              headers: ['Area', 'Open'], rows: [['A', null]], meta: 'As of now', child: SizedBox(height: 10)),
        ]),
      ),
    ),
  );
}

void main() {
  for (final entry in {'light': AppTheme.light(), 'dark': AppTheme.dark()}.entries) {
    testWidgets('components render in ${entry.key} with a MISSING value and accessible names', (tester) async {
      final handle = tester.ensureSemantics();
      await tester.pumpWidget(gallery(entry.value));
      await tester.pumpAndSettle();
      expect(find.text('MISSING'), findsWidgets);
      expect(find.bySemanticsLabel('Overdue'), findsOneWidget);
      expect(tester.getSize(find.widgetWithText(FilledButton, 'Save')).height >= AppSpace.minTarget, isTrue);
      expect(tester.takeException(), isNull);
      handle.dispose();
    });
    testWidgets('no overflow at 200% text size in ${entry.key}', (tester) async {
      tester.view.physicalSize = const Size(400, 900);
      tester.view.devicePixelRatio = 1.0;
      addTearDown(tester.view.reset);
      await tester.pumpWidget(gallery(entry.value, textScale: 2.0));
      await tester.pumpAndSettle();
      expect(tester.takeException(), isNull);
    });
  }
}
