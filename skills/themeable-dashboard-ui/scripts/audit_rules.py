"""Rule library for audit.py. One entry per rule: id, impact, title, WCAG reference, file extensions, regex, fix.

Impact: HIGH (blocks people), MEDIUM (hurts people), LOW (risk or polish), NIT (style).
Regexes are heuristics on text, not a browser or device test: false positives and false negatives exist. {T} stands for the inside of a tag
that may contain '=>' (arrow functions) without ending the tag. A rule is pinned by the SHA-256 printed with --rules.
To add a rule, add an entry here and a test in tests/test_theme_audit.py.
"""
T = r"(?:=>|[^>])*"
WEB = (".html", ".htm", ".jsx", ".tsx", ".js", ".mjs", ".ts", ".vue", ".svelte")
STYLE = (".css", ".scss", ".less", ".html", ".htm", ".vue", ".svelte", ".jsx", ".tsx")
ALL_UI = WEB + (".css", ".scss", ".less", ".xml", ".kt", ".swift", ".dart")

RULES = [
    # ---- colour and tokens (all platforms) ----
    dict(id="hard-coded-colour", impact="MEDIUM", wcag="1.4.3", exts=ALL_UI, flags=0,
         re=r"(?<![&\w-])(?<=[:\s,(='\"])#[0-9a-fA-F]{3,8}\b(?!\s*\{)|\brgba?\([^)]*\)|\bhsla?\([^)]*\)|Color\(0x[0-9A-Fa-f]{6,8}\)|\bColor\(red:|UIColor\(red:|Color\.parseColor\(",
         title="Colour literal outside the generated tokens", fix="Use a token (var(--brand-fill), MaterialTheme.colorScheme, Palette) so dark, sunlight and brand changes apply everywhere."),
    # ---- focus, keyboard, semantics (web) ----
    dict(id="outline-removed", impact="HIGH", wcag="2.4.7", exts=STYLE, flags=0, re=r"outline\s*:\s*(none|0)\b",
         title="Focus indicator removed", fix="Keep a visible focus ring (outline: var(--focus-ring-width) solid var(--focus)); style it, do not delete it."),
    dict(id="click-on-non-control", impact="HIGH", wcag="2.1.1 / 4.1.2", exts=WEB, flags=0,
         re=r"<(div|span|li|td|p)\b(?=" + T + r"(\bonClick\b|@click\b|on:click\b|v-on:click\b))(?!" + T + r"\brole\s*=)" + T + ">",
         title="Click handler on a non-interactive element", fix="Use <button> (or <a href>). If you cannot, add role, tabindex=0 and key handlers."),
    dict(id="anchor-without-href", impact="MEDIUM", wcag="2.1.1", exts=WEB, flags=0,
         re=r"<a\b(?!" + T + r"\bhref\b)" + T + r"(onClick|@click|on:click)" + T + ">",
         title="Link used as a button", fix="Use <button> for actions and <a href> for navigation."),
    dict(id="positive-tabindex", impact="MEDIUM", wcag="2.4.3", exts=WEB, flags=0, re=r"tabindex\s*=\s*[\"']?[1-9]",
         title="Positive tabindex breaks natural focus order", fix="Use tabindex=\"0\" or \"-1\" only; fix order in the DOM."),
    dict(id="input-without-name", impact="MEDIUM", wcag="1.3.1 / 4.1.2", exts=WEB, flags=0,
         re=r"<input\b(?!" + T + r"(\bid\s*=|\{id\}|aria-label|aria-labelledby|type\s*=\s*[\"']?(hidden|submit|button)))" + T + ">",
         title="Input with no id, aria-label or aria-labelledby", fix="Associate a visible <label for> (preferred) or add aria-label."),
    dict(id="img-without-alt", impact="HIGH", wcag="1.1.1", exts=WEB, flags=0, re=r"<img\b(?!" + T + r"\balt\s*=)" + T + ">",
         title="Image without alt", fix="Describe informative images; use alt=\"\" for decorative ones."),
    dict(id="svg-without-name", impact="LOW", wcag="1.1.1", exts=WEB, flags=0,
         re=r"<svg\b(?!" + T + r"(aria-label|aria-hidden|aria-labelledby|role\s*=))" + T + ">",
         title="SVG with no accessible name or aria-hidden", fix="Add role=\"img\" with aria-label (charts: a takeaway sentence) or aria-hidden=\"true\" if decorative."),
    dict(id="table-without-header", impact="MEDIUM", wcag="1.3.1", exts=WEB, flags=0, re=r"<table\b(?:(?!</table>|<th\b)[\s\S])*</table>",
         title="Table without header cells", fix="Use <th scope=\"col\"> (and a <caption>)."),
    dict(id="blank-target-no-rel", impact="LOW", wcag="", exts=WEB, flags=0,
         re=r"<a\b(?=" + T + r"target\s*=\s*[\"']_blank[\"'])(?!" + T + r"\brel\s*=)" + T + ">",
         title="target=_blank without rel", fix="Add rel=\"noopener noreferrer\"."),
    dict(id="html-without-lang", impact="HIGH", wcag="3.1.1", exts=(".html", ".htm"), flags=0, re=r"<html\b(?!" + T + r"\blang\s*=)" + T + ">",
         title="<html> without lang", fix="Set lang (and dir=\"rtl\" for right-to-left languages)."),
    dict(id="zoom-blocked", impact="HIGH", wcag="1.4.4", exts=(".html", ".htm"), flags=0, re=r"user-scalable\s*=\s*(no|0)|maximum-scale\s*=\s*1(\.0)?\b",
         title="Pinch-zoom blocked", fix="Remove user-scalable=no and maximum-scale=1."),
    dict(id="autoplay-media", impact="HIGH", wcag="1.4.2", exts=WEB, flags=0, re=r"<(video|audio)\b" + T + r"\bautoplay\b",
         title="Media autoplays", fix="Do not autoplay sound; if it must move, give a pause control."),
    dict(id="infinite-animation", impact="MEDIUM", wcag="2.2.2 / 2.3.3", exts=STYLE, flags=0, re=r"animation[^;{}]*\binfinite\b",
         title="Infinite animation", fix="Limit cycles (e.g. 3), or add a pause control and a reduced-motion fallback."),
    dict(id="transition-all", impact="LOW", wcag="", exts=STYLE, flags=0, re=r"transition\s*:\s*all\b",
         title="transition: all", fix="List the properties you animate; it is cheaper and avoids surprises."),
    dict(id="small-text", impact="LOW", wcag="1.4.4", exts=STYLE, flags=0, re=r"font-size\s*:\s*(\d(?:\.\d+)?|1[01](?:\.\d+)?)px",
         title="Font size under 12 px", fix="Use rem tokens (var(--text-sm)) so system text size is respected."),
    dict(id="tiny-target", impact="MEDIUM", wcag="2.5.8", exts=(".css", ".scss", ".less", ".html", ".vue", ".svelte"), flags=0, custom="tiny_target",
         title="Interactive rule with a width or height under 24 px", fix="Use var(--target-min)."),
    # ---- project-level absence checks ----
    dict(id="reduced-motion-missing", impact="MEDIUM", wcag="2.3.3", exts=STYLE, kind="project_absent", flags=0,
         when=r"\banimation\s*:|\btransition\s*:|@keyframes", unless=r"prefers-reduced-motion",
         title="Animations exist but no prefers-reduced-motion rule", fix="Add @media (prefers-reduced-motion: reduce) that removes movement (the generated tokens.css has one)."),
    dict(id="forced-colors-missing", impact="LOW", wcag="1.4.11", exts=STYLE, kind="project_absent", flags=0,
         when=r"\bborder\b|\bbackground\b", unless=r"forced-colors",
         title="No forced-colors (Windows High Contrast) rule", fix="Add @media (forced-colors: active) and keep borders on controls."),
    dict(id="viewport-missing", impact="MEDIUM", wcag="1.4.10", exts=(".html", ".htm"), kind="file_absent", flags=0,
         when=r"<html\b", unless=r"name\s*=\s*[\"']viewport[\"']", title="HTML page without a viewport meta", fix="Add <meta name=\"viewport\" content=\"width=device-width,initial-scale=1\">."),
    # ---- Android ----
    dict(id="android-imageview-no-description", impact="HIGH", wcag="1.1.1", exts=(".xml",), flags=0, re=r"<ImageView\b(?!" + T + r"contentDescription)" + T + ">",
         title="ImageView without contentDescription", fix="Set android:contentDescription, or importantForAccessibility=\"no\" for decoration."),
    dict(id="android-text-in-dp", impact="HIGH", wcag="1.4.4", exts=(".xml",), flags=0, re=r"android:textSize\s*=\s*\"\d+(\.\d+)?dp\"",
         title="Text size in dp ignores the user's font scale", fix="Use sp."),
    dict(id="android-small-target", impact="MEDIUM", wcag="2.5.8", exts=(".xml",), flags=0, custom="android_target",
         re=r"<(Button|ImageButton|CheckBox|Switch)\b" + T + r"android:layout_height\s*=\s*\"(\d{1,3})dp\"",
         title="Control shorter than the minimum target", fix="Use @dimen/target_min (generated) or wrap_content with minHeight."),
    dict(id="compose-clickable-no-semantics", impact="MEDIUM", wcag="4.1.2", exts=(".kt",), flags=0, re=r"\.clickable\b(?!\([^)]*(onClickLabel|role))",
         title="clickable without onClickLabel or role", fix="Use .clickable(onClickLabel = \"...\", role = Role.Button) or a real Button."),
    dict(id="compose-null-content-description", impact="LOW", wcag="1.1.1", exts=(".kt",), flags=0, re=r"contentDescription\s*=\s*null",
         title="contentDescription = null", fix="Fine for decoration only; describe informative images and icons."),
    # ---- iOS ----
    dict(id="swift-fixed-font", impact="MEDIUM", wcag="1.4.4", exts=(".swift",), flags=0, re=r"\.font\(\s*\.system\(\s*size\s*:",
         title="Fixed font size ignores Dynamic Type", fix="Use text styles (.body, .headline) or @ScaledMetric."),
    dict(id="swift-on-tap-gesture", impact="MEDIUM", wcag="4.1.2", exts=(".swift",), flags=0, re=r"\.onTapGesture\b",
         title="onTapGesture on a view is not a button for VoiceOver", fix="Use Button, or add .accessibilityAddTraits(.isButton) and a label."),
    # ---- Flutter ----
    dict(id="flutter-gesture-detector", impact="MEDIUM", wcag="4.1.2", exts=(".dart",), flags=0, re=r"GestureDetector\s*\(",
         title="GestureDetector has no semantics or focus", fix="Prefer InkWell/IconButton/TextButton, or wrap in Semantics(button: true, label: ...)."),
    dict(id="flutter-image-no-label", impact="LOW", wcag="1.1.1", exts=(".dart",), flags=0, re=r"Image\.(asset|network|file|memory)\((?![^)]*semanticLabel)",
         title="Image without semanticLabel", fix="Add semanticLabel, or excludeFromSemantics: true for decoration."),
    dict(id="flutter-text-scale-locked", impact="HIGH", wcag="1.4.4", exts=(".dart",), flags=0, re=r"textScaleFactor\s*:\s*1(\.0)?\b|TextScaler\.noScaling",
         title="Text scaling disabled", fix="Let the system text size apply; test the largest setting."),
    # ---- React Native ----
    dict(id="rn-touchable-no-a11y", impact="MEDIUM", wcag="4.1.2", exts=(".jsx", ".tsx", ".js"), flags=0,
         re=r"<(TouchableOpacity|TouchableHighlight|Pressable)\b(?!" + T + r"accessibility(Role|Label))" + T + ">",
         title="Touchable without accessibilityRole or accessibilityLabel", fix="Add accessibilityRole=\"button\" and a label."),
    dict(id="rn-image-no-label", impact="LOW", wcag="1.1.1", exts=(".jsx", ".tsx", ".js"), flags=0,
         re=r"<Image\b(?!" + T + r"(accessibilityLabel|\balt=|accessible=\{false\}|accessibilityElementsHidden))" + T + ">",
         title="Image without accessibilityLabel", fix="Label informative images; hide decorative ones."),
    dict(id="rn-font-scaling-off", impact="HIGH", wcag="1.4.4", exts=(".jsx", ".tsx", ".js"), flags=0, re=r"allowFontScaling\s*=\s*\{\s*false\s*\}",
         title="allowFontScaling={false}", fix="Remove it; let system font scale apply."),
]
IMPACT_ORDER = {"HIGH": 0, "MEDIUM": 1, "LOW": 2, "NIT": 3}
