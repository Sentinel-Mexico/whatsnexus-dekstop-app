# Universal Project Architect & Grill-Me Governor (v2.0.0) — Technical Reference

## 1. Repository Structure Templates by Project Type

When `--scaffold` runs, it combines the **Project Type Template** with the **Device Form-Factor Overlays** and **Detected Governor Adaptations**:

### Example: Selecting `webapp` + Devices `phone,tablet,desktop` + Detected `i18n-governor` & `theme-style-governor`
```text
<project-root>/
├── .agent/
│   ├── project-blueprint.json        # Master architectural & device memory
│   ├── i18n-config.json              # Managed by i18n-governor
│   └── theme-style-config.json       # Managed by theme-style-governor
├── locale/                           # Governed by i18n-governor (51-language catalog)
│   ├── es.json                       # Primary reference language
│   └── en.json                       # Target language(s)
├── styles/ (or themes/)              # Governed by theme-style-governor (7 subfolders)
│   ├── tokens/                       # typography.json, spacing-layout.json, borders-radius.json, motion-elevation.json
│   ├── themes/                       # light.json & dark.json (OS auto-detect by default)
│   ├── base/                         # variables.css, reset.css, typography.css
│   ├── layouts/                      # grid-system.css, app-shell.css, responsive.css + device-phone.css, device-tablet.css, device-desktop.css
│   ├── components/                   # buttons.css, surfaces-cards.css, forms-inputs.css, overlays-modals.css
│   ├── utilities/                    # animations.css, helpers.css
│   ├── adapters/                     # fouc-guard.js, theme-switcher.ts, tailwind.theme.js, desktop-palette.json
│   └── index.css                     # Single @layer entry point
├── src/                              # Application Logic & Media Assets
│   ├── app/
│   ├── modules/
│   ├── components/
│   ├── hooks/
│   ├── services/
│   ├── store/
│   ├── guards/
│   ├── workers/
│   ├── navigation/
│   │   ├── bottom-tabs/              # Injected by 'phone' overlay
│   │   └── rail/                     # Injected by 'tablet' overlay
│   ├── layouts/
│   │   ├── split-view/               # Injected by 'tablet' overlay
│   │   └── multi-pane/               # Injected by 'desktop' overlay
│   ├── gestures/                     # Injected by 'phone' overlay
│   ├── shortcuts/                    # Injected by 'desktop' overlay
│   ├── img/                          # Mandatory media folder
│   ├── video/                        # Mandatory media folder
│   ├── audio/                        # Mandatory media folder
│   └── icons/                        # Mandatory media folder
├── public/
├── tests/
├── docs/
├── GLOSSARY.md                       # Domain vocabulary settled during Grill-Me session
├── README.md                         # Handed off to readme-generator
├── changelog.md                      # Production branch ('main') changelog
└── changelog-dev.md                  # Development branch ('dev') changelog
```

---

## 2. Device Form-Factor Overlays (`--devices`)

| Device ID | Viewport Range | Primary Input | Injected `/src/` Directories | Injected `/<styles\|themes>/layouts/` File |
| :--- | :--- | :--- | :--- | :--- |
| **`phone`** | `320px – 480px` | Coarse Touch (`>= 44px`), Swipe | `src/navigation/bottom-tabs/`, `src/gestures/` | `device-phone.css` (Safe-Area Notch + Bottom Bar) |
| **`tablet`** | `600px – 1024px` | Touch + Stylus/Keyboard | `src/layouts/split-view/`, `src/navigation/rail/` | `device-tablet.css` (Master-Detail Split + Nav Rail) |
| **`desktop`** | `1024px – 4K` | Fine Mouse + Keyboard Shortcuts | `src/shortcuts/`, `src/layouts/multi-pane/` | `device-desktop.css` (Three-pane & Fine Hover) |
| **`tv`** | `1920x1080 / 4K` (at 3m) | D-Pad Remote (`Up/Down/Left/Right/OK/Back`) | `src/tv-leanback/`, `src/navigation/spatial-dpad/` | `device-tv-10ft.css` (5% Overscan + 4px Focus Scale Ring) |
| **`watch`** | `160px – 240px` (Round/Rect) | Touch + Rotary Crown + Voice | `src/watch-glanceable/`, `src/sensors/crown-rotary/` | `device-watch-glanceable.css` (True-Black `#000000` OLED + Circular 14% Safe Inset) |
