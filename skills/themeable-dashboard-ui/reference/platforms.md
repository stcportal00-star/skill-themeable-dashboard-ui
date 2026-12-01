# Platforms (read when the brief names more than one platform or a native app)

Evidence tags: A primary page read; B search summary; C secondary or from memory; NOT VERIFIED.

## Share vs adapt (author's synthesis, not a quoted source)
- Share: semantic colour roles, type scale intent, spacing, radius, motion durations, content, information architecture, accessibility rules, wording.
- Adapt per platform: navigation pattern (tabs, drawer, split view), native controls, system font and text styles, density, gestures, back behaviour, window-size classes.
- Rule: theme the platform's own components. Do not reskin Android into iOS or the reverse.

## Guidelines to open for the real details
- Apple Human Interface Guidelines: https://developer.apple.com/design/human-interface-guidelines/ (pages not read here: C). Touch target 44x44 pt on iOS is widely cited: NOT VERIFIED from the page.
- Material 3 (Android, adaptive layout, window size classes): https://m3.material.io/foundations/designing/structure (B). 48 dp touch target is widely cited: B.
- Microsoft Fluent (Windows desktop): NOT RESEARCHED; open the official Fluent site before designing for Windows.
- Web: WCAG 2.2 SC 2.5.8 minimum target 24x24 CSS px or sufficient spacing (A): https://www.w3.org/WAI/WCAG22/Understanding/target-size-minimum.html . Treat larger sizes for touch (~44-48) as platform practice.

## Design tokens across platforms
- DTCG Format Module 2025.10 (first stable, 2025-10-28) is a Community Group Report, not a W3C Standard (B): https://www.designtokens.org/tr/2025.10/
- Style Dictionary v4 has first-class DTCG support; its docs say the 2025.10 format is not yet fully supported in v5 (A): https://styledictionary.com/info/dtcg/ . Pin versions and test round-trips. Built-in Android, Compose, Swift and CSS formats exist (B/C); exact v5 groups NOT VERIFIED.
- This skill's `theme.py` emits colours only (CSS, Android XML, Compose, SwiftUI) so a small project can start without tooling. It does not emit typography, spacing or iOS asset catalogs with high-contrast variants (a custom format would be needed: NOT VERIFIED that it ships built in). Generated files are not compiled here.

## Print / PDF / kiosk
- Print: use the light theme, text carries state (not colour), include date and source; test greyscale.
- Kiosk: large targets, timeouts with warning, no hover dependency, reset between users, no personal data left on screen.
