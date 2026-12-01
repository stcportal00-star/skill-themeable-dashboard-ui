# Accessibility, cognition and language

Evidence tags: A primary page read; B search summary; C secondary; NOT VERIFIED.

## Baseline
- WCAG 2.2 AA is the working floor (A: https://www.w3.org/TR/WCAG22/). WCAG 3.0 is a Working Draft; do not rely on it. Contrast is gated on WCAG 2.2 ratios; APCA is advisory only.
- Legal baseline: EN 301 549 v4.1.1 was reported final on 2026-09-02, moving the web baseline to WCAG 2.2 and mapping to the European Accessibility Act (C: vendor blog). Whether it is cited in the EU Official Journal (presumption of conformity) is NOT VERIFIED; v3.2.1 may still be the legal baseline. Check the Official Journal and the market's own law before claiming compliance.
- Automated tools find only part of the problems. Always add a keyboard-only pass and a screen-reader pass.

## Mobile and native
- Use system text styles so system text scaling works (iOS Dynamic Type, Android font scale); test at the largest setting. Not verified from primary pages here (NOT VERIFIED): follow the platform docs.
- Label every control for VoiceOver / TalkBack; group related content; announce state changes; test with the real screen reader.
- Touch targets: see `platforms.md`.

## Cognitive and stress (WCAG 2.2 additions, B/C)
- 3.3.7 Redundant Entry (A): do not make people re-enter what they already gave.
- 3.3.8 Accessible Authentication, Minimum (AA): no cognitive-function test to sign in; allow password paste and password managers; offer SSO or magic links. https://www.cmu.edu/computing/dao/news/2023/nov/wcag-2.2.html
- Low literacy: users read word by word and miss page elements (NN/g 2005, C); use plain language, a single main column, short sentences, icons with words. Target reading grade is disputed (grade 6-8 in secondary sources, C): test with the actual group.
- Crisis and low-stress design: NOT RESEARCHED online; the profile in SKILL.md is practice, validate it by testing with users in that setting.

## Language and scripts
- Right-to-left: set `dir="rtl"` on `<html>`; do not set base direction with CSS; use `dir` on inner elements only when needed. https://www.w3.org/International/questions/qa-html-dir (B). Use CSS logical properties (inline-start/end) so layouts mirror.
- Numbers, dates, plurals: use the platform's locale APIs (`Intl` on the web, system formatters on iOS/Android); dates unambiguous (e.g. 04 Mar 2026). Text expansion room for translated strings: no source found (NOT VERIFIED); test with long and pseudo-localised strings.
- Never hard-code language in images; use the operation's own gazetteer for place names.
