// React Native / Expo recipes. Needs theme.ts (python theme.py --formats react-native).
// Type-checked in CI (TypeScript, react-native types), never run on a device: test with VoiceOver and TalkBack. Choices: Pressable with a role and a minimum target, status = glyph + text,
// text uses the system font scale (allowFontScaling is left on), live regions for alerts.
import React, { useState } from 'react';
import { Pressable, Text, TextInput, View, AccessibilityInfo } from 'react-native';
import { useTheme } from './theme';

export type Status = 'critical' | 'alert' | 'resolved' | 'info';
const GLYPH: Record<Status, string> = { critical: '▲', alert: '●', resolved: '✓', info: 'ℹ' };

function useStatus(s: Status) {
  const { colors } = useTheme();
  return { text: colors[`${s}Text` as const], fill: colors[`${s}Fill` as const] };
}

export function Button({ label, onPress, kind = 'standard', disabled = false }: { label: string; onPress: () => void; kind?: 'standard' | 'primary' | 'critical'; disabled?: boolean }) {
  const { colors, minTarget, radius, space } = useTheme();
  const [bg, fg, border] = kind === 'primary' ? [colors.brandFill, colors.onBrand, colors.brandFill]
    : kind === 'critical' ? [colors.criticalFill, colors.onCritical, colors.criticalFill] : [colors.raised, colors.text, colors.borderControl];
  return (
    <Pressable
      accessibilityRole="button" accessibilityLabel={label} accessibilityState={{ disabled }} disabled={disabled} onPress={onPress}
      hitSlop={8}
      style={({ pressed }) => ({ minHeight: minTarget, minWidth: minTarget, paddingHorizontal: space.space4, justifyContent: 'center', alignItems: 'center',
        backgroundColor: bg, borderColor: border, borderWidth: 2, borderRadius: radius.radiusMd, opacity: disabled ? 0.6 : pressed ? 0.85 : 1 })}
    >
      <Text style={{ color: fg, fontWeight: '600' }}>{label}</Text>
    </Pressable>
  );
}

export function StatusChip({ status, label }: { status: Status; label: string }) {
  const { fill, text } = useStatus(status);
  const { space } = useTheme();
  return (
    <View accessible accessibilityLabel={label} style={{ flexDirection: 'row', alignItems: 'center', alignSelf: 'flex-start', paddingHorizontal: space.space3, borderWidth: 2, borderColor: fill, borderRadius: 999 }}>
      <Text accessibilityElementsHidden importantForAccessibility="no" style={{ color: text }}>{GLYPH[status]} </Text>
      <Text style={{ color: text, fontWeight: '600' }}>{label}</Text>
    </View>
  );
}

export function KpiCard({ label, value, delta, asOf, source }: { label: string; value: string | number | null; delta?: string; asOf?: string; source?: string }) {
  const { colors, space, radius, fontSize } = useTheme();
  const meta = [asOf ? `As of ${asOf}` : null, source ? `Source: ${source}` : null].filter(Boolean).join(' · ');
  return (
    <View accessible accessibilityLabel={`${label}: ${value === null ? 'MISSING' : value}${delta ? ', ' + delta : ''}`}
      style={{ backgroundColor: colors.raised, padding: space.space3, borderRadius: radius.radiusMd, borderLeftWidth: space.space2, borderLeftColor: colors.brandFill }}>
      <Text style={{ color: colors.textMuted, fontSize: fontSize.textSm }}>{label}</Text>
      <Text style={{ color: colors.text, fontSize: fontSize.text3xl, fontWeight: '700', fontVariant: ['tabular-nums'] }}>{value === null ? 'MISSING' : String(value)}</Text>
      {delta ? <Text style={{ color: colors.text }}>{delta}</Text> : null}
      {meta ? <Text style={{ color: colors.textMuted, fontSize: fontSize.textXs }}>{meta}</Text> : null}
    </View>
  );
}

export function Field({ label, hint, error, required = false, value, onChangeText }: { label: string; hint?: string; error?: string; required?: boolean; value: string; onChangeText: (t: string) => void }) {
  const { colors, space, radius, minTarget } = useTheme();
  return (
    <View style={{ gap: space.space1 }}>
      <Text style={{ color: colors.text, fontWeight: '600' }}>{label}{required ? ' (required)' : ''}</Text>
      {hint ? <Text style={{ color: colors.textMuted }}>{hint}</Text> : null}
      <TextInput
        value={value} onChangeText={onChangeText} accessibilityLabel={label} accessibilityHint={error ?? hint}
        style={{ minHeight: minTarget, paddingHorizontal: space.space3, color: colors.text, backgroundColor: colors.base, borderWidth: 2, borderRadius: radius.radiusMd, borderColor: error ? colors.criticalFill : colors.borderControl }}
      />
      {error ? <Text style={{ color: colors.criticalText, fontWeight: '600' }}>{'▲ '}{error}</Text> : null}
    </View>
  );
}

export function AlertBanner({ status, title, message }: { status: Status; title: string; message?: string }) {
  const { fill, text } = useStatus(status);
  const { colors, space, radius } = useTheme();
  return (
    <View accessible accessibilityRole="alert" accessibilityLiveRegion={status === 'critical' ? 'assertive' : 'polite'}
      style={{ flexDirection: 'row', gap: space.space3, padding: space.space3, borderWidth: 2, borderColor: fill, borderRadius: radius.radiusMd, backgroundColor: colors.raised }}>
      <Text accessibilityElementsHidden importantForAccessibility="no" style={{ color: text }}>{GLYPH[status]}</Text>
      <View style={{ flex: 1 }}>
        <Text style={{ color: text, fontWeight: '700' }}>{title}</Text>
        {message ? <Text style={{ color: colors.text }}>{message}</Text> : null}
      </View>
    </View>
  );
}

/** Wraps ANY chart: takeaway sentence, equivalent data table, provenance. */
export function ChartFrame({ title, takeaway, headers = [], rows = [], meta, children }: { title: string; takeaway: string; headers?: string[]; rows?: (string | number | null)[][]; meta?: string; children: React.ReactNode }) {
  const { colors, space, radius } = useTheme();
  const [open, setOpen] = useState(false);
  return (
    <View style={{ backgroundColor: colors.raised, padding: space.space4, borderRadius: radius.radiusLg, gap: space.space2 }}>
      <Text accessibilityRole="header" style={{ color: colors.text, fontWeight: '700' }}>{title}</Text>
      <Text style={{ color: colors.text }}>{takeaway}</Text>
      {children}
      {rows.length > 0 ? (
        <>
          <Button label={open ? 'Hide data table' : 'Show data table'} onPress={() => setOpen((o) => !o)} />
          {open ? (
            <View>
              <View style={{ flexDirection: 'row' }}>{headers.map((h) => <Text key={h} style={{ flex: 1, color: colors.text, fontWeight: '700' }}>{h}</Text>)}</View>
              {rows.map((r, i) => <View key={i} accessible style={{ flexDirection: 'row' }}>{r.map((c, j) => <Text key={j} style={{ flex: 1, color: colors.text }}>{c === null ? 'MISSING' : String(c)}</Text>)}</View>)}
            </View>
          ) : null}
        </>
      ) : null}
      {meta ? <Text style={{ color: colors.textMuted }}>{meta}</Text> : null}
    </View>
  );
}
