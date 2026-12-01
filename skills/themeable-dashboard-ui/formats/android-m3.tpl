---
id: android-m3
label: Android Material 3 theme (themes.xml, view-based apps)
stack: android
file: themes.xml
verified: compiled
note: Maps tokens to Material 3 colour attributes. Save the first block as res/values/themes.xml and the second as res/values-night/themes.xml. Attribute names follow Material Components for Android as known to the author; NOT VERIFIED against the version you use. Needs colors.xml. Compiled in GitHub Actions on hosted runners (never run on a device).
---
<!-- res/values/themes.xml -->
<resources xmlns:tools="http://schemas.android.com/tools">
  <style name="Theme.App" parent="Theme.Material3.DayNight.NoActionBar">
    <item name="colorPrimary">@color/brand_fill_light</item>
    <item name="colorOnPrimary">@color/on_brand_light</item>
    <item name="colorSurface">@color/base_light</item>
    <item name="colorOnSurface">@color/text_light</item>
    <item name="colorSurfaceVariant">@color/raised_light</item>
    <item name="colorOnSurfaceVariant">@color/text_muted_light</item>
    <item name="colorOutline">@color/border_control_light</item>
    <item name="colorOutlineVariant">@color/line_light</item>
    <item name="colorError">@color/critical_fill_light</item>
    <item name="colorOnError">@color/on_critical_light</item>
    <item name="android:colorBackground">@color/base_light</item>
  </style>
</resources>

<!-- res/values-night/themes.xml -->
<resources xmlns:tools="http://schemas.android.com/tools">
  <style name="Theme.App" parent="Theme.Material3.DayNight.NoActionBar">
    <item name="colorPrimary">@color/brand_fill_dark</item>
    <item name="colorOnPrimary">@color/on_brand_dark</item>
    <item name="colorSurface">@color/base_dark</item>
    <item name="colorOnSurface">@color/text_dark</item>
    <item name="colorSurfaceVariant">@color/raised_dark</item>
    <item name="colorOnSurfaceVariant">@color/text_muted_dark</item>
    <item name="colorOutline">@color/border_control_dark</item>
    <item name="colorOutlineVariant">@color/line_dark</item>
    <item name="colorError">@color/critical_fill_dark</item>
    <item name="colorOnError">@color/on_critical_dark</item>
    <item name="android:colorBackground">@color/base_dark</item>
  </style>
</resources>
