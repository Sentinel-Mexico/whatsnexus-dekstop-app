---
name: theme-style-governor
description: Universal visual architecture, design tokens, selectable theme policy (dual-os, dark-only, light-only, multi-theme), 100% responsive shield, and library/aesthetic-agnostic 60fps UX motion & Zero-CLS governor (v2.2.0) for user-selected repositories. Prompts the user for master visual folder ('styles' or 'themes'), theme policy (--theme-policy [dual-os|dark-only|light-only|multi-theme]), and primary reference theme. Enforces 7 modular subfolders, scans code with --scan-hardcoded, --scan-responsive, and --scan-motion, and guarantees WCAG AA contrast without forcing unwanted modes.
license: MIT
compatibility: Universal (Python 3.10+, CSS3/HTML5, React, Next.js, Vue, Svelte, Astro, Tailwind, Electron, Tauri, PyQt6)
metadata:
  author: "Sentinel Mexico"
  version: "2.2.0"
  repository: "https://github.com/Sentinel-Mexico/Cluster-Skills-for-Agents-STLMexico"
  skill-origin: "skills/theme-style-governor"
  category: design-systems-and-visual-governance
allowed-tools: Bash(git:*) Bash(python3:*) Read Write
---

# Universal Theme, Style, 100% Responsive & 60fps Motion Governor (v2.2.0)

Centralize all visual appearance assets into a strict 7-subfolder hierarchy inside **`/styles/`** or **`/themes/`**, govern **`light`** and **`dark`** modes with **Automatic OS/Browser Theme Detection (`system` by default)**, enforce **Zero-Hardcoded Visuals**, guarantee **100% Responsive Compliance (`320px` mobile to `4K` desktop)**, and enforce an **aesthetic-agnostic 60fps UX Motion & Zero-CLS Shield**.

---

## Governing Invariants (Non-Negotiable Rules)
1. **Strict Master Visual Folder (`styles` or `themes` ONLY):** The user selects either `/styles/` or `/themes/` as the single visual vault for the project (or per UI workspace in a monorepo). Inside that folder, all visual assets are organized into 7 subfolders:
   - `tokens/` (`typography.json`, `spacing-layout.json` [with `xs` to `2xl` breakpoints & `44px` touch target], `borders-radius.json`, `motion-elevation.json`)
   - `themes/` (`light.json` and `dark.json` ONLY)
   - `base/` (`variables.css` [auto-compiled], `reset.css`, `typography.css`)
   - `layouts/` (`grid-system.css`, `app-shell.css`, `responsive.css` [100% Responsive Shield])
   - `components/` (`buttons.css`, `surfaces-cards.css`, `forms-inputs.css`, `overlays-modals.css`)
   - `utilities/` (`animations.css`, `helpers.css`)
   - `adapters/` (`fouc-guard.js`, `theme-switcher.ts`, `tailwind.theme.js`, `desktop-palette.json`)
   - `index.css` (Single `@layer` entry point)
2. **Política de Tema Seleccionable (`--theme-policy [dual-os | dark-only | light-only | multi-theme]`):**
   - `dual-os` *(default)*: enables `light.json` + `dark.json` with OS auto-detection (`prefers-color-scheme`) until manual toggle.
   - `dark-only` / `light-only`: audits WCAG AA contrast ($\ge 4.5:1$), zero hardcoding, and `--scan-motion` strictly on the single chosen mode without forcing a second theme.
   - `multi-theme`: allows custom domain themes inside `themes/` alongside `light`/`dark`, validating WCAG contrast on every active theme.
3. **100% Token Parity & WCAG AA Contrast:** `light.json` and `dark.json` must share 100% identical token keys and pass WCAG AA contrast ($\ge 4.5:1$) between `surface.background` / `surface.card` and `ink.primary`.
4. **Zero-Hardcoded Visuals Policy:** Never burn raw hex colors (`#3b82f6`), `rgb()`/`hsl()` literals, inline `style={{...}}` attributes, or stock Tailwind color classes (`bg-indigo-500`) inside UI components.
5. **100% Responsive Shield (Mobile-First `320px` to `4K`):**
   - Every HTML entry document must include `<meta name="viewport" content="width=device-width, initial-scale=1.0" />` without `user-scalable=no`.
   - Zero fixed pixel widths (`width: 600px`); use fluid `width: min(100%, 600px)` or `max-width`.
   - Zero rigid multi-column grids; use `.grid-auto` (`repeat(auto-fit, minmax(min(100%, 18rem), 1fr))`) or mobile-first Tailwind (`grid-cols-1 md:grid-cols-3`).
   - Zero `100vh` (use `100dvh`/`100svh`) and zero `100vw` (use `width: 100%` with `overflow-x: clip`).
   - All `<table>` elements must be wrapped in `.table-responsive` (`overflow-x: auto`).
   - All interactive controls automatically enforce `44x44px` (`2.75rem`) touch targets on coarse pointers (`@media (pointer: coarse)` in `layouts/responsive.css`).
6. **Library- & Aesthetic-Agnostic 60fps Motion & Anti-Glitch Shield (`--scan-motion`):**
   - **Libertad Estética Total:** The user freely selects any UI library (Tailwind, Shadcn/Radix, native CSS, Vue/Svelte, Astro, Electron/Tauri) and visual aesthetic. `theme-style-governor` **never** imposes Material Design or any fixed design language; it governs browser rendering physics at 60fps via customizable tokens in `tokens/motion-elevation.json`.
   - **Compositor GPU Exclusivo:** Prohibits `transition: all` / `transition-all` and prohibits animating layout properties (`width`, `height`, `top`, `left`, `right`, `bottom`, `margin`, `padding`); animate only GPU compositor properties (`transform: translate3d/scale` and `opacity`).
   - **Micro-interacciones Ágiles (`<300ms`):** Keep interactive transitions snappy (`--duration-fast` `150ms` or `--duration-normal` `220ms`), use natural deceleration curves (`--easing-out`, `--easing-standard`), and preserve tactile press feedback (`--scale-press: 0.97`).
   - **Prevención de Glitches, Parpadeos y Pop-In (Zero-CLS):** Use `.motion-enter` (`@starting-style`) for smooth DOM mount/hydration entry, `.skeleton-box` (`contain: layout paint`) for async loading states, explicit `width`/`height` or `aspect-ratio` on every `<img>`, and `@media (prefers-reduced-motion: reduce)`.

---

## Stage 0: Version Freshness Gate (Self-Update Check)
Verify if a newer version of `theme-style-governor` exists in the official Sentinel Mexico cluster (cached for 24 hours):

```bash
python3 skills/theme-style-governor/scripts/check_update.py
```
*(Adjust the script path if installed inside `.agent/skills/` or `.agents/skills/`).*
- If `"update_available": true`, pause and ask the user:
  *"⚠️ Se detectó una nueva versión de la skill `theme-style-governor` (v`<latest>` disponible, instalada v`<current>`). ¿Deseas actualizarla antes de continuar? [S/N]"*

---

## Stage 1: Configuration & Interactive Selection Gate
Run the deterministic audit to check if `.agent/theme-style-config.json` already exists:

```bash
python3 skills/theme-style-governor/scripts/theme_manager.py --audit
```

### If `"status": "configuration_required"` (or when the user asks to configure themes):
Pause and ask the user in a **single interactive batch prompt** to choose between `styles` or `themes`, the active modes (`light` and `dark`), and the primary reference file:

**🎨 Configuración de Arquitectura Visual, Responsiva y Fluidez 60fps (`theme-style-governor` v2.1.0):**
Antes de crear la estructura de estilos, el blindaje 100% responsivo y la detección automática del tema del sistema, confirma estos 3 puntos:

1. **Nombre de la Carpeta Maestra (Solo 2 opciones):**
   - `styles` *(Crea `/styles/` en el proyecto con las 7 subcarpetas adentro)*
   - `themes` *(Crea `/themes/` en el proyecto con las 7 subcarpetas adentro)*
2. **Modos Visuales Soportados (`light` / `dark`):**
   - `both` *(Habilita **`light` y `dark`** con **Detección Automática del Sistema Operativo por defecto**: si el usuario abre la app/web en Windows/macOS con tema Claro, verá `light` automáticamente hasta que lo cambie a `dark`)* ➡️ *Recomendado*
   - `dark` *(Solo modo oscuro fijo)*
   - `light` *(Solo modo claro fijo)*
3. **Tema Principal de Referencia (Ground Truth):**
   ¿Cuál archivo será tu referencia maestra para auditar que no falten tokens en el otro?
   - `dark` (`themes/dark.json`) o `light` (`themes/light.json`)

*Responde en una sola línea (ejemplo: `"Carpeta: styles | Modos: both | Referencia: dark"`).*

Once the user responds, execute `--configure` (with selectable `--theme-policy`):

```bash
python3 skills/theme-style-governor/scripts/theme_manager.py --configure \
  --folder-name <styles|themes> \
  --theme-policy <dual-os|dark-only|light-only|multi-theme> \
  --modes <both|light|dark> \
  --primary <dark|light>
```

---

## Stage 2: OS Auto-Detection Wiring, Stylesheet Normalization & Code Scans
1. **Wire the OS Auto-Detection & Master Stylesheet into the App Root:**
   - Import `/<styles|themes>/index.css` (which automatically loads `base/variables.css` and `layouts/responsive.css`) in the root entry file.
   - Call `initThemeGovernor()` from `/<styles|themes>/adapters/theme-switcher.ts` on app mount (or include `adapters/fouc-guard.js` in `<head>`), and bind any UI theme toggle button to `toggleTheme()`, `setTheme('light' | 'dark')`, or `resetToSystemTheme()`.
2. **Normalize Stray Stylesheets & Run Hardcoded + Responsive Scanners:**
   ```bash
   # 1. Move any stray .css files into /<styles|themes>/components/ or layouts/
   python3 skills/theme-style-governor/scripts/theme_manager.py --normalize-dirs

   # 2. Scan source code for hardcoded hex/rgb colors, inline styles, or raw Tailwind color classes
   python3 skills/theme-style-governor/scripts/theme_manager.py --scan-hardcoded

   # 3. Scan source code for responsive mobile/tablet/desktop traps
   python3 skills/theme-style-governor/scripts/theme_manager.py --scan-responsive

   # 4. Scan source code for 60fps motion glitches, layout animations & CLS pop-in traps
   python3 skills/theme-style-governor/scripts/theme_manager.py --scan-motion
   ```
   Remediate every finding reported by `--scan-hardcoded`, `--scan-responsive`, or `--scan-motion` and recompile via `--compile`.

---

## Stage 3: Guaranteed 100% `light` <-> `dark` Parity & WCAG Contrast Sync
Whenever new semantic color tokens are added to the primary reference theme (`dark.json` or `light.json`), synchronize the mirror theme:

```bash
# 1. Extract missing tokens or contrast failures for the mirror theme
python3 skills/theme-style-governor/scripts/theme_manager.py --get-diff --env <workspace> --target <light|dark>

# 2. Inject the corresponding tokens and auto-recompile variables.css & adapters
python3 skills/theme-style-governor/scripts/theme_manager.py --apply-patch '<JSON_PATCH>' --env <workspace> --target <light|dark>
```

---

## Stage 4: Mandatory 100% Verification Gate (Themes + Zero Hardcoding + 100% Responsive + 60fps Motion)
Conclude the visual governance cycle by running the full deterministic audit (which automatically executes token parity, WCAG contrast, `--scan-hardcoded`, `--scan-responsive`, and `--scan-motion`):

```bash
python3 skills/theme-style-governor/scripts/theme_manager.py --audit
```

The workflow is complete **ONLY** when the output returns `"status": "synced"` with exit code `0`.
