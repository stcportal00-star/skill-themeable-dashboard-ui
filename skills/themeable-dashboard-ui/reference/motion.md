# Motion and animation

Evidence tags: A primary page read; B search summary; C secondary; NOT VERIFIED.

## Purpose first
Use motion to explain what changed, confirm an action, or direct attention to something that needs it. Not to decorate. Keep it short, interruptible and consistent. Never block the task on an animation.

## Hard limits (WCAG 2.2, A: https://www.w3.org/TR/WCAG22/)
- 2.3.1 (A): no content flashes more than three times in any one second (or stay below the flash thresholds; the thresholds themselves were not read here).
- 2.2.2 (A): moving, blinking or auto-updating content lasting more than 5 s, shown with other content, needs a pause/stop/hide control. https://www.w3.org/WAI/WCAG22/Understanding/pause-stop-hide.html
- 2.3.3 (AAA, treat as target): motion triggered by interaction can be disabled.

## Reduced motion
- Web: `prefers-reduced-motion: reduce` (can change live) -> swap movement for a cross-fade or static frame, stop auto-play loops. https://web.dev/articles/prefers-reduced-motion (B). The generated `tokens.css` already shortens animations under this query.
- Native: honour the OS "reduce motion" setting on iOS and Android (not verified from primary pages here).
- Offer an in-app "low power / field mode" for weak devices: no blur, no heavy shaders, no 3D terrain.

## Timing
Declared starting tokens in `tokens.css`: `--motion-fast` 120 ms, `--motion-base` 200 ms, `--motion-slow` 320 ms, `--ease-standard` cubic-bezier(0.2, 0, 0, 1). These are starting values to tune by testing, not an official scale: Material's and Apple's exact motion values were not verified from the official pages (third-party code only: C).

## Techniques and support
- View Transitions API: same-document Chrome/Edge 111+, Safari 18+, Firefox 144+; cross-document Chrome/Edge 126+, Safari 18.2+, Firefox not supported (A summary): https://developer.chrome.com/docs/web-platform/view-transitions . Use as progressive enhancement.
- Lottie / vector animation: ship a static fallback for reduced motion; performance on weak devices must be measured (C).
- Data animation (counters, chart draw-in): the exact final value must be in the DOM / accessibility tree from the start; the animation is cosmetic.
- Emergency alerts: pulse only for unacknowledged critical items, 3 cycles then a steady state.
