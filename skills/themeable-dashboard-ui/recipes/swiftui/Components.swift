// SwiftUI recipes. Needs Theme.swift (python theme.py --formats swiftui-theme) for Palette, Space, Radius and .appTheme().
// Type-checked in CI (Swift 6.3.3, macOS runner), never run on a device: build it in Xcode and test with VoiceOver.
// Choices: system text styles (Dynamic Type), status = glyph + text, minimum target from the token, VoiceOver labels combined sensibly.
import SwiftUI

enum Status {
    case critical, alert, resolved, info
    var glyph: String {
        switch self { case .critical: return "\u{25B2}"; case .alert: return "\u{25CF}"; case .resolved: return "\u{2713}"; case .info: return "\u{2139}" }
    }
}

extension Palette {
    func text(for s: Status) -> Color {
        switch s { case .critical: return criticalText; case .alert: return alertText; case .resolved: return resolvedText; case .info: return infoText }
    }
    func fill(for s: Status) -> Color {
        switch s { case .critical: return criticalFill; case .alert: return alertFill; case .resolved: return resolvedFill; case .info: return infoFill }
    }
}

struct AppButtonStyle: ButtonStyle {
    enum Kind { case standard, primary, critical }
    var kind: Kind = .standard
    @Environment(\.palette) private var p

    func makeBody(configuration: Configuration) -> some View {
        let colors: (bg: Color, fg: Color, border: Color) = {
            switch kind {
            case .standard: return (p.raised, p.text, p.borderControl)
            case .primary: return (p.brandFill, p.onBrand, p.brandFill)
            case .critical: return (p.criticalFill, p.onCritical, p.criticalFill)
            }
        }()
        return configuration.label
            .font(.body.weight(.semibold))
            .padding(.horizontal, Space.space4).padding(.vertical, Space.space2)
            .frame(minWidth: Space.minTarget, minHeight: Space.minTarget)
            .background(colors.bg).foregroundColor(colors.fg)
            .overlay(RoundedRectangle(cornerRadius: Radius.radiusMd).stroke(colors.border, lineWidth: 2))
            .clipShape(RoundedRectangle(cornerRadius: Radius.radiusMd))
            .opacity(configuration.isPressed ? 0.85 : 1)
    }
}

struct StatusChip: View {
    let status: Status
    let label: String
    @Environment(\.palette) private var p
    var body: some View {
        HStack(spacing: Space.space1) {
            Text(status.glyph).accessibilityHidden(true)
            Text(label).font(.subheadline.weight(.semibold))
        }
        .foregroundColor(p.text(for: status))
        .padding(.horizontal, Space.space3)
        .background(p.base)
        .overlay(Capsule().stroke(p.fill(for: status), lineWidth: 2))
        .accessibilityElement(children: .combine)
    }
}

struct KpiCard: View {
    let label: String
    let value: String?          // nil is shown as MISSING, never blank or zero
    var delta: String? = nil
    var asOf: String? = nil
    var source: String? = nil
    @Environment(\.palette) private var p
    var body: some View {
        VStack(alignment: .leading, spacing: Space.space1) {
            Text(label).font(.subheadline).foregroundColor(p.textMuted)
            Text(value ?? "MISSING").font(.largeTitle.weight(.bold)).monospacedDigit()
            if let delta { Text(delta).font(.subheadline) }
            if asOf != nil || source != nil {
                Text([asOf.map { "As of \($0)" }, source.map { "Source: \($0)" }].compactMap { $0 }.joined(separator: " \u{00B7} "))
                    .font(.caption).foregroundColor(p.textMuted)
            }
        }
        .padding(Space.space3)
        .frame(maxWidth: .infinity, alignment: .leading)
        .background(p.raised)
        .overlay(alignment: .leading) { Rectangle().fill(p.brandFill).frame(width: Space.space2) }
        .clipShape(RoundedRectangle(cornerRadius: Radius.radiusMd))
        .accessibilityElement(children: .combine)
    }
}

struct AppField: View {
    let label: String
    var hint: String? = nil
    var error: String? = nil
    var required = false
    @Binding var text: String
    @Environment(\.palette) private var p
    var body: some View {
        VStack(alignment: .leading, spacing: Space.space1) {
            Text(label + (required ? " (required)" : "")).font(.body.weight(.semibold))
            if let hint { Text(hint).font(.subheadline).foregroundColor(p.textMuted) }
            TextField("", text: $text)
                .padding(Space.space3)
                .frame(minHeight: Space.minTarget)
                .overlay(RoundedRectangle(cornerRadius: Radius.radiusMd).stroke(error == nil ? p.borderControl : p.criticalFill, lineWidth: 2))
                .accessibilityLabel(label)
                .accessibilityHint(error ?? hint ?? "")
            if let error { Text("\u{25B2} " + error).font(.subheadline.weight(.semibold)).foregroundColor(p.criticalText) }
        }
    }
}

struct AlertBanner: View {
    let status: Status
    let title: String
    var message: String? = nil
    @Environment(\.palette) private var p
    var body: some View {
        HStack(alignment: .top, spacing: Space.space3) {
            Text(status.glyph).accessibilityHidden(true)
            VStack(alignment: .leading) {
                Text(title).font(.body.weight(.bold))
                if let message { Text(message).foregroundColor(p.text) }
            }
            Spacer(minLength: 0)
        }
        .foregroundColor(p.text(for: status))
        .padding(Space.space3)
        .background(p.raised)
        .overlay(RoundedRectangle(cornerRadius: Radius.radiusMd).stroke(p.fill(for: status), lineWidth: 2))
        .accessibilityElement(children: .combine)
        .accessibilityAddTraits(status == .critical ? [.isStaticText, .updatesFrequently] : .isStaticText)
    }
}

/// Wraps ANY chart (Swift Charts or custom): takeaway sentence, equivalent data table, provenance.
struct ChartFrame<Content: View>: View {
    let title: String
    let takeaway: String
    var headers: [String] = []
    var rows: [[String?]] = []
    var meta: String? = nil
    @ViewBuilder var content: () -> Content
    @Environment(\.palette) private var p
    var body: some View {
        VStack(alignment: .leading, spacing: Space.space2) {
            Text(title).font(.headline)
            Text(takeaway)
            content()
            if !rows.isEmpty {
                DisclosureGroup("Data table") {
                    ForEach(rows.indices, id: \.self) { i in
                        HStack { ForEach(rows[i].indices, id: \.self) { j in Text(rows[i][j] ?? "MISSING").frame(maxWidth: .infinity, alignment: .leading) } }
                            .accessibilityElement(children: .combine)
                    }
                }
            }
            if let meta { Text(meta).font(.caption).foregroundColor(p.textMuted) }
        }
        .padding(Space.space4)
        .background(p.raised)
        .clipShape(RoundedRectangle(cornerRadius: Radius.radiusLg))
    }
}
