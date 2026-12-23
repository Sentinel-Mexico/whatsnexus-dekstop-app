<p align="center">
  <img src="src/icons/whatsnexus-logo.svg" alt="WhatsNexus Logo" width="96" />
</p>

# WhatsNexus Desktop

![Version](https://img.shields.io/badge/VERSION-v2.5.0-4c9e5f?style=for-the-badge)
![Platform](https://img.shields.io/badge/PLATFORM-WINDOWS%20%7C%20MACOS%20%7C%20LINUX-1e2922?style=for-the-badge)
![Runtime](https://img.shields.io/badge/ELECTRON-43.8.3-2d3d33?style=for-the-badge&logo=electron&logoColor=edf4ef)
![License](https://img.shields.io/badge/LICENSE-GPL--3.0--OR--LATER-3f8851?style=for-the-badge)

> 🌐 **Language:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

**WhatsNexus** is an open-source, production-ready desktop client for managing multiple WhatsApp Web accounts concurrently. Built on Electron with strict Chromium session isolation (`persist:acc_*`), intelligent tab hibernation, bifurcated offline protection, 16 modular theme palettes, and 55 global languages, WhatsNexus keeps personal, freelance, and business communications completely segregated without data crossover.

## Overview

Desktop users who juggle multiple WhatsApp accounts are typically forced to maintain separate browser profiles or sacrifice notifications and privacy. WhatsNexus wraps each account inside a sandboxed Electron `<webview>` partition with Deny-by-Default hardware permissions, per-session proxy and WebRTC leak shielding, native system tray integration with unread badges, and automated GitHub Releases updates.

## Key Features

- **Multi-Account Management:** Run multiple WhatsApp Web accounts simultaneously in a compact vertical sidebar.
- **Strict Session Isolation & Sandboxing:** Every account runs in an isolated persistent partition (`persist:acc_*`) under `sandbox: true`, `contextIsolation: true`, and Deny-by-Default permissions.
- **Persistent Login Sessions:** Scan each QR code once; credentials persist locally across restarts.
- **Intelligent Tab Hibernation:** Inactive accounts hibernate after 20 minutes of idle time, reclaiming up to ~450 MB RAM per tab.
- **Bifurcated Offline Protection:** Passive hot reconnection vs. active cold rescan plus an integrated modular T-Rex runner (`src/renderer/dino-game.js`).
- **7.5s Branded Splash Loader:** Frameless startup window (`src/windows/splash/splash.html`) with 6 rotating startup status phases, live version badge, progress bar, and footer.
- **Modular Theme Engine & Customization Studio:** 16 JSON palettes across 4 tiers (`styles/palettes/*.json`) plus live `:root` customization and Sentinel-governed design tokens (`styles/`).
- **Global Internationalization (i18n):** 55 on-demand locales in `locale/` (including Tengwar and Klingon CSUR with bundled fonts) and in-memory caching.
- **Proxy Isolation & WebRTC Shield:** HTTP/HTTPS/SOCKS5/PAC proxy rules plus dual-layer WebRTC IP leak protection.
- **Native System Tray & Automated OTA Updates:** Dynamic unread count tray badges and `electron-updater` integration with GitHub Releases.
- **Multi-OS CI/CD Distribution:** `.deb`, `.AppImage`, `.snap`, `.pacman`, `.dmg`, `.exe` (NSIS), `.appx`, and `.msix`, plus Arch Linux AUR recipe (`scripts/aur/PKGBUILD.template`).

## Architecture & Security

```mermaid
flowchart TD
    Main["Main Process (src/main-process/main.js)"] --> Splash["Splash Window 7.5s (src/windows/splash/)"]
    Main --> Renderer["Main Window (src/renderer/)"]
    Main --> Preloads["Preload Bridges (src/preload/)"]
    Main --> Locales["55 Locales (locale/)"]
    Main --> Styles["Tokens & 16 Palettes (styles/)"]
    Renderer --> W1["Webview Session A (persist:acc_1)"]
    Renderer --> W2["Webview Session B (persist:acc_2)"]
    Preloads --> W1
    Preloads --> W2
    Renderer --> Doom["Freedoom WASM (src/assets/doom/)"]
```

- **Process Sandboxing:** `nodeIntegration: false`, `contextIsolation: true`, and `sandbox: true` on main, splash, and guest windows.
- **Safe External Dispatch:** Blocks non-HTTP(S) schemes, loopback/private targets, and credentialed URLs before calling `shell.openExternal`.
- **Sentinel Governance:** Equipped with `.agents/rules.md`, `.agents/sentinel-standard.md`, the 17 official Cluster skills under `.agents/skills/`, and project blueprints under `.agent/`.

## Repository Structure

```text
whatsnexus-dekstop-app/
├── .agent/                 # Project blueprint, i18n & theme governor configs
├── .agents/                # Sentinel rules, standards, subordinate rules & 17 skills
├── .github/workflows/      # Multi-OS build & unified release workflow
├── build/                  # Packaging icons (icon.png)
├── docs/                   # Living technical documentation
├── locale/                 # 55 canonical i18n dictionaries (en.json ground truth)
├── public/                 # Static version mirror (version.txt)
├── scripts/                # Media optimizers (WebP/WebM), Doom setup, MSIX & AUR
├── src/
│   ├── main-process/       # Electron main process (main.js)
│   ├── preload/            # contextBridge preloads (main, guest, splash)
│   ├── renderer/           # Primary UI & DinoGame offline runner
│   ├── windows/splash/     # 7.5s branded splash window
│   ├── assets/             # Freedoom WASM, Tengwar/Klingon fonts, editable logo
│   ├── img/                # App icon, tray PNGs, WebP logos
│   ├── icons/              # Scalable SVG brand marks
│   └── {video,audio,ipc,native-menus,services,storage}/
├── styles/                 # 7-subfolder theme-style-governor + palettes/ (16 JSON)
├── tests/                  # Automated integrity & parity verification suite
├── GLOSSARY.md             # Canonical domain glossary
├── LICENSE                 # GNU GPL v3 License
├── package.json            # Root-deployable Electron manifest
└── version.txt             # Active SemVer string (2.5.0)
```

## Comparison

| Feature | WhatsApp Web | WhatsApp Desktop | ZapZap | WhatsNexus |
| :--- | :---: | :---: | :---: | :---: |
| Standalone desktop app | No | Yes | Yes | Yes |
| Simultaneous multi-account tabs | No | No | Yes | Yes |
| Isolated session partitions | No | No | Yes | Yes |
| Unread badge on tray icon | No | Limited | No | Yes |
| Notification privacy presets | No | Basic | No | Broad / Medium / Strict / Custom |
| Automatic tab hibernation | No | No | No | Yes (20m idle) |
| Modular theme palettes | Light/Dark | Light/Dark | Limited | 16 Palettes + Customizer |
| Linux / Windows / macOS | Browser | Win & macOS | Linux focused | Yes (all 3) |
| 55 languages + Conlangs | Official | Official | Partial | Yes |
| License | Proprietary | Proprietary | GPL-3.0 | GPL-3.0-or-later |

## Installation & Getting Started

### Prerequisites
- **Node.js** 18+ (LTS recommended)
- **npm** 9+
- **Git**

### Setup & Scripts

```bash
git clone https://github.com/Sentinel-Mexico/WhatsNexus-Dekstop.git
cd WhatsNexus-Dekstop
npm install
npm start
```

| Script | Description |
| :--- | :--- |
| `npm start` | Launch WhatsNexus in Electron development mode |
| `npm test` | Run integrity, syntax, 55-locale parity, 16-theme, and version checks |
| `npm run optimize:media` | Convert local raster images to WebP and local videos to WebM |
| `npm run build` | Build installers via `electron-builder --publish never` |
| `npm run download-doom` | Download Freedoom WASM engine and IWAD assets |

## Tech Stack

| Layer | Technology |
| :--- | :--- |
| Desktop Runtime | Electron 43.8.3 (Chromium + Node.js) |
| UI & Styling | HTML5, Modular CSS3 (`styles/`), Vanilla ES6+ JavaScript |
| Typography | Poppins, Tengwar Telcontar, Klingon pIqaD |
| Media & Optimization | `sharp` (WebP), optional `ffmpeg` (WebM) |
| Updates & Logging | `electron-updater`, `electron-log` |
| Build & Release | `electron-builder`, GitHub Actions multi-OS matrix |

## Documentation

- [Documentation Index](docs/README.md)
- [Architecture Overview](docs/architecture.md)
- [Session Isolation & Multi-Account](docs/session-isolation.md)
- [Memory Management & Tab Hibernation](docs/memory-and-performance.md)
- [Testing & QA Guide](docs/testing.md)
- [Development & Maintenance Guide](docs/maintenance.md)
- [Diagnostics & Bug Reporting](docs/reporting.md)
- [Commit Conventions](docs/commit-convention.md)
- [Domain Glossary](GLOSSARY.md)
- [Production Changelog](changelog.md) | [Development Changelog](changelog-dev.md)

## Inspiration & Contributing

WhatsNexus draws UI/UX inspiration from [ZapZap](https://github.com/rafatosta/zapzap) by Rafael Tosta, implemented independently from scratch on Electron. Contributions and bug reports are welcome on the `dev` branch via pull requests and [GitHub Issues](https://github.com/Sentinel-Mexico/WhatsNexus-Dekstop/issues).

## License

Licensed under the **GNU General Public License v3.0 or later** — see [LICENSE](LICENSE). Maintained by **Sentinel Studio** (Sentinel México).
