<p align="center">
  <img src="src/icons/whatsnexus-logo.svg" alt="WhatsNexus Logo" width="96" />
</p>

# WhatsNexus Desktop

![Version](https://img.shields.io/badge/VERSION-v3.0.2-4c9e5f?style=for-the-badge)
![Platform](https://img.shields.io/badge/PLATFORM-WINDOWS%20%7C%20MACOS%20%7C%20LINUX-1e2922?style=for-the-badge)
![Runtime](https://img.shields.io/badge/TAURI%20v2-RUST-2d3d33?style=for-the-badge&logo=tauri&logoColor=edf4ef)
![License](https://img.shields.io/badge/LICENSE-GPL--3.0--OR--LATER-3f8851?style=for-the-badge)

> 🌐 **Language:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

**WhatsNexus** is a lightweight, open-source desktop client for managing multiple WhatsApp Web accounts concurrently. Built with **Rust and Tauri v2** (no bundled Chromium or Node.js runtime), it features isolated native OS WebViews per account, aggressive tab hibernation (`5/10/20/30 min` + manual Hibernate), lazy startup, bifurcated offline protection, 16 modular theme palettes, and 55 global languages.

## Overview

Replacing Electron with Rust + Tauri v2 removes ~330 MB of runtime dependencies and drops the app host binary to a few megabytes while preserving 100% of WhatsNexus's visual identity and multi-account privacy features. Each WhatsApp account runs inside its own native WebView (`WebKitGTK` on Linux, `WebView2` on Windows, `WKWebView` on macOS) with an isolated persistent `data_directory`.

> Legacy Electron codebase is preserved on the `legacy/electron` branch for reference.

## Key Features

- **Rust + Tauri v2 Core (`src-tauri/`):** Minimal native host process, zero Node.js/Electron overhead, fast startup, tiny release binary.
- **Strict Session Isolation:** Each account runs in its own native child WebView (`acc_<id>`) with an isolated persistent `data_directory`.
- **Aggressive RAM Optimization:**
  - **Lazy Startup:** Only the single active account opens a native WebView on launch; others remain hibernated at `0 MB`.
  - **Configurable Auto-Hibernation:** `5 min`, `10 min` (default), `20 min`, `30 min`, or disabled.
  - **Manual Hibernate Control:** One-click **Hibernar** button per account card calling `webview.close()` in Rust to reclaim RAM immediately.
  - **Live RAM Metrics:** Real-time host + WebView RSS readout inside **Accounts** settings.
- **7.5s Branded Splash Loader:** Frameless startup window (`src/windows/splash/splash.html`) with 6 rotating startup status phases, live version badge, progress bar, and footer.
- **Modular Theme Engine & Customization Studio:** 16 JSON palettes across 4 tiers (`styles/palettes/*.json`) plus live `:root` customization and Sentinel-governed design tokens (`styles/`).
- **Global Internationalization (i18n):** 55 on-demand locales in `locale/` (including Tengwar and Klingon CSUR with bundled fonts).
- **Bifurcated Offline Protection & Freedoom WASM:** Passive hot reconnection vs. active cold rescan, modular T-Rex runner (`src/renderer/dino-game.js`), and lazy Freedoom `<iframe>` destroyed immediately on close.
- **Native System Tray & Update Checker:** Dynamic unread count tray badges and GitHub Releases API update check via `reqwest`.

## Architecture & Security

```mermaid
flowchart TD
    Rust["Rust Core (src-tauri/src/lib.rs)"] --> Splash["Splash Window 7.5s (src/windows/splash/)"]
    Rust --> UI["Primary UI WebView (src/renderer/)"]
    Rust --> Tray["Native System Tray (src-tauri/src/tray.rs)"]
    Rust --> W1["Guest WebView acc_1 (isolated data_directory)"]
    Rust --> W2["Guest WebView acc_2 (isolated data_directory)"]
    Rust --> Security["URL / Proxy Guard (src-tauri/src/security.rs)"]
    UI --> Bridge["Tauri Bridge (src/preload/tauri-bridge.js)"]
    Bridge --> Rust
    UI --> Locales["55 Locales (locale/)"]
    UI --> Styles["Tokens & 16 Palettes (styles/)"]
```

- **URL & Proxy Hardening:** Strictly allows only public `http:`/`https:` external URLs; blocks credentials, `localhost`, loopback, link-local, and RFC1918 private ranges.
- **Guest Init Script:** Replicates DND, privacy presets, selective notification audio mute, WebRTC API shield, Meta AI avatar filtering, and theme sync inside every guest WebView.
- **Sentinel Governance:** Governed by `.agents/rules.md`, `.agents/sentinel-standard.md`, the 17 Cluster skills under `.agents/skills/`, and `.agent/project-blueprint.json`.

## Repository Structure

```text
whatsnexus-dekstop-app/
├── .agent/                 # Project blueprint, i18n & theme governor configs
├── .agents/                # Sentinel rules, standards, subordinate rules & 17 skills
├── .github/workflows/      # Multi-OS Tauri v2 build & release workflow
├── build/                  # Packaging icons (icon.png)
├── docs/                   # Living technical documentation
├── locale/                 # 55 canonical i18n dictionaries (en.json ground truth)
├── public/                 # Static version mirror (version.txt)
├── scripts/                # Frontend stager, WebP/WebM optimizers, Doom & AUR scripts
├── src/
│   ├── preload/            # tauri-bridge.js (Tauri invoke/listen shim)
│   ├── renderer/           # Primary UI & DinoGame offline runner
│   ├── windows/splash/     # 7.5s branded splash window
│   ├── assets/             # Freedoom WASM, Tengwar/Klingon fonts, editable logo
│   ├── img/                # App icon, tray PNGs, WebP logos
│   ├── icons/              # Scalable SVG brand marks
│   └── {main-process,video,audio,ipc,native-menus,services,storage}/
├── src-tauri/              # Rust backend (Cargo.toml, tauri.conf.json, src/*.rs)
├── styles/                 # 7-subfolder theme-style-governor + palettes/ (16 JSON)
├── tests/                  # Automated JS integrity & parity verification suite
├── GLOSSARY.md             # Canonical domain glossary
├── LICENSE                 # GNU GPL v3 License
├── package.json            # Frontend staging & Tauri CLI scripts
└── version.txt             # Active SemVer string (2.5.0)
```

## Installation & Getting Started

### Prerequisites
- **Rust** (stable via `rustup`) & `cargo`
- **Node.js** 18+ & **npm** 9+
- **Linux system libs:** `libwebkit2gtk-4.1-dev`, `libgtk-3-dev`, `libappindicator3-dev`, `librsvg2-dev`

### Setup & Scripts

```bash
git clone https://github.com/Sentinel-Mexico/WhatsNexus-Dekstop.git
cd WhatsNexus-Dekstop
npm install
npm run dev
```

| Script | Description |
| :--- | :--- |
| `npm run dev` / `npm start` | Launch WhatsNexus in Tauri v2 dev mode |
| `npm run build:release` | Stage frontend and build optimized Rust release binary |
| `npm run build` | Package platform installers via `tauri build` |
| `npm test` | Run JS/locale/theme/version checks + `cargo test` |
| `npm run optimize:media` | Convert local raster images to WebP and local videos to WebM |
| `npm run download-doom` | Download Freedoom WASM engine and IWAD assets |

## Tech Stack

| Layer | Technology |
| :--- | :--- |
| Desktop Core | Rust + Tauri v2 (native WebKitGTK / WebView2 / WKWebView) |
| Networking & IPC | `reqwest` (rustls), `serde`, Tauri Commands & Events |
| UI & Styling | HTML5, Modular CSS3 (`styles/`), Vanilla ES6+ JavaScript |
| Typography | Poppins, Tengwar Telcontar, Klingon pIqaD |
| Media & Optimization | `sharp` (WebP), optional `ffmpeg` (WebM) |
| Build & Release | `tauri build`, GitHub Actions multi-OS matrix |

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

## License

Licensed under the **GNU General Public License v3.0 or later** — see [LICENSE](LICENSE). Maintained by **Sentinel Studio** (Sentinel México).
