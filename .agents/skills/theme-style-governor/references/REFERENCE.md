# Universal Theme, Style, 100% Responsive & 60fps Motion Governor (v2.1.0) — Technical Reference

## 1. Master Folder Options (`styles` vs `themes`) & 7-Subfolder Architecture

The user chooses strictly between **`/styles/`** or **`/themes/`** as the master visual directory:

| Subfolder | Purpose | Key Files |
| :--- | :--- | :--- |
| **`tokens/`** | Atomic design tokens (typography, spacing, `xs`–`2xl` breakpoints, `44px` touch target, radii, motion) | `typography.json`, `spacing-layout.json`, `borders-radius.json`, `motion-elevation.json` |
| **`themes/`** | Strictly `light.json` and `dark.json` semantic color dictionaries | `light.json`, `dark.json` |
| **`base/`** | Compiled CSS Custom Properties (with OS `@media` auto-detection), reset, and fluid typography | `variables.css` *(auto-generated)*, `reset.css`, `typography.css` |
| **`layouts/`** | Fluid grids, app shells, and the **100% Responsive Shield** | `grid-system.css`, `app-shell.css`, `responsive.css` |
| **`components/`** | Modular UI component styles consuming semantic variables | `buttons.css`, `surfaces-cards.css`, `forms-inputs.css`, `overlays-modals.css` |
| **`utilities/`** | Keyframe animations, reduced-motion guards, and helper classes | `animations.css`, `helpers.css` |
| **`adapters/`** | OS theme auto-detector, Zero-FOUC head script, Tailwind bridge (with `xs`–`2xl` screens), and desktop JSON | `fouc-guard.js`, `theme-switcher.ts`, `tailwind.theme.js`, `desktop-palette.json` |

---

## 2. How Automatic OS/Browser Theme Detection Works (`system` Default)

1. **CSS Zero-FOUC Native Media Query (`base/variables.css`):**
   - `:root` loads the `light` baseline tokens with `color-scheme: light dark;`.
   - `@media (prefers-color-scheme: dark)` automatically overrides `:root:not([data-theme="light"])` with `dark` tokens.
   - Opening the app/web on Windows/macOS in **Light Mode** renders **`light`** immediately; opening it in **Dark Mode** renders **`dark`** immediately.
2. **Real-Time OS Listener & Manual Override (`adapters/theme-switcher.ts`):**
   - `initThemeGovernor()` tracks `window.matchMedia('(prefers-color-scheme: dark)')` while in `'system'` mode.
   - Calling `setTheme('light' | 'dark')` or `toggleTheme()` sets `data-theme="light|dark"` and saves `'theme_preference'` in `localStorage`.
   - Calling `resetToSystemTheme()` clears `localStorage` and restores automatic OS tracking.

---

## 3. Deterministic 100% Responsive Scanner Rules (`--scan-responsive`)

| Violation Code | What It Detects | Required Fix |
| :--- | :--- | :--- |
| `missing_viewport_meta` | `<head>` without `<meta name="viewport">` | Add `<meta name="viewport" content="width=device-width, initial-scale=1.0" />` |
| `accessibility_zoom_locked` | `user-scalable=no` or `maximum-scale=1` | Remove zoom locks so mobile users can pinch-to-zoom |
| `fixed_pixel_width_trap` | `width: 600px` or `min-width: 500px` (`> 320px`) | Use `width: min(100%, 600px)` or `max-width: 600px; width: 100%` |
| `rigid_multi_column_grid` | `grid-template-columns: 300px 500px` | Use `.grid-auto` (`repeat(auto-fit, minmax(min(100%, 18rem), 1fr))`) |
| `non_mobile_first_tailwind_grid` | `grid-cols-3` without mobile `grid-cols-1` | Use `grid-cols-1 md:grid-cols-3` |
| `legacy_100vh_mobile_clip` | `height: 100vh` / `min-h-screen` | Use `100dvh` / `100svh` / `.full-viewport-stage` |
| `horizontal_overflow_100vw` | `width: 100vw` / `w-screen` | Use `width: 100%` with `overflow-x: clip` on `html, body` |
| `unwrapped_table_overflow` | `<table>` without scrollable container | Wrap inside `<div class="table-responsive">` |
| `fixed_pixel_heading_fontsize` | `font-size: 32px` (`>= 20px`) | Use fluid `var(--font-size-xl)` / `var(--font-size-hero)` or `clamp()` |

---

## 4. Deterministic 60fps Motion & Anti-Glitch Scanner Rules (`--scan-motion`)

> **UI-Library & Aesthetic-Agnostic:** These rules never dictate colors, shapes, or brand aesthetics (no Material Design lock-in); they strictly enforce 60fps compositor physics and Zero-CLS visual stability.

| Violation Code | What It Detects | Required Fix |
| :--- | :--- | :--- |
| `transition_all_glitch` | `transition: all` or Tailwind `transition-all` | Declare explicit GPU properties: `transition: transform var(--duration-fast) var(--easing-out), opacity var(--duration-fast) var(--easing-out)` |
| `non_compositor_layout_animation` | Transitions animating `width`, `height`, `top`, `left`, `right`, `bottom`, `margin`, or `padding` | Animate GPU compositor properties (`transform: translate3d/scale`, `opacity`) instead of main-thread reflow |
| `sluggish_transition_duration` | Transition durations `>= 400ms` / `>= 0.5s` on interactive UI | Keep micro-interactions snappy (`<300ms`–`350ms`) with `var(--duration-fast)` (`150ms`) or `var(--duration-normal)` (`220ms`) |
| `robotic_linear_spatial_easing` | Spatial `transform` transitions using `linear` easing | Use deceleration curves from `tokens/motion-elevation.json`: `var(--easing-out)` or `var(--easing-standard)` |
| `unreserved_image_cls_pop_in` | `<img>` tags lacking explicit `width`+`height` or `aspect-ratio` (`aspect-*`) | Reserve slot geometry via `width` + `height` attributes or CSS `aspect-ratio` to eliminate CLS layout jumps |

---

## 5. Aesthetic-Agnostic 60fps Shield Classes (`utilities/animations.css`)

| Selector / Rule | Purpose | Token Customization Hook |
| :--- | :--- | :--- |
| `.gpu-layer`, `.motion-enter`, `.btn`, `.surface-card`, `.surface-elevated`, `dialog.modal-surface` | Compositor layer promotion (`translateZ(0)`, `backface-visibility: hidden`) eliminating repaint flicker | Works with any UI library |
| `.motion-enter` + `@starting-style` | Smooth opacity + micro-translation mount entry preventing DOM hydration pop-in | `--duration-normal`, `--duration-smooth`, `--easing-out` |
| `.btn:active`, `.press-scale:active`, `[role="button"]:active` | Instant tactile press response | `--scale-press` (`0.97`), `--duration-instant` (`75ms`) |
| `.skeleton-box` + `@keyframes sentinel-shimmer` | Zero-CLS async placeholder container (`contain: layout paint`) | `--surface-card`, `--radius-md`, `--border-subtle`, `--easing-in-out` |
| `@media (prefers-reduced-motion: reduce)` | Mandatory accessibility kill-switch for animations, transitions, and shimmer | Automatic |
