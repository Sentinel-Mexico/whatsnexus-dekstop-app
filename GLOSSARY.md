# Domain Glossary (Ubiquitous Language)

Canonical domain terms for **WhatsNexus Desktop** (`desktop_app`), aligned with the Sentinel México Cluster architecture and `/locale/` dictionaries:

- **Session Partition (`persist:acc_*`)**: Isolated Chromium storage partition assigned to each WhatsApp account, segregating cookies, cache, localStorage, and IndexedDB to guarantee zero data crossover.
- **Tab Hibernation**: Automatic lifecycle mechanism that destroys idle `<webview>` instances after 20 minutes of inactivity to reclaim up to ~450 MB RAM per account while keeping credentials intact.
- **Deny-by-Default Permissions**: Security posture in `src/main-process/main.js` that blocks Microphone, Camera, Geolocation, Screen Sharing, and Notifications unless explicitly granted by the user in `userData/permissions.json`.
- **Privacy Presets**: Notification masking profiles (`Broad`, `Medium`, `Strict`, `Custom`) plus account-specific Do Not Disturb (DND) suppression.
- **Strict Proxy Isolation**: Per-session HTTP/HTTPS/SOCKS5/PAC proxy configuration removing local bypass rules so no direct connections evade the tunnel.
- **WebRTC Shield**: Dual-layer mitigation (`disable_non_proxied_udp` at Chromium session level plus JS stubbing in `src/preload/preload.js`) preventing IP leaks over UDP/STUN/TURN.
- **Modular Theme Palette**: Standalone JSON color scheme in `styles/palettes/*.json` organized across 4 validated tiers (`own`, `custom`, `messaging`, `pop_culture`) with live `:root` injection and a built-in Customization Studio.
- **Conlang CSUR**: Unicode Private Use Area (ConScript Unicode Registry) encoding with bundled fonts (`TengwarTelcontar` and `Klingon-pIqaD`) in `src/assets/fonts/` for constructed-language locales.
- **Freedoom Protocol (`doom-view`)**: Optional offline WebAssembly Easter Egg powered by Chocolate Doom and BSD-licensed Freedoom Phase 1 (`freedoom1.wad`) inside `src/assets/doom/`.
- **Offline Bifurcated Overlay**: Scoped `#network-offline-overlay` handling hot disconnection (passive auto-reconnect) vs. cold launch (active manual rescan) plus the modular `DinoGame` canvas runner (`src/renderer/dino-game.js`).
- **OTA Auto-Updater**: Automated update engine powered by `electron-updater` and `electron-log` targeting GitHub Releases (`Sentinel-Mexico/WhatsNexus-Dekstop`).
- **Splash Loader (7.5s)**: Frameless startup window (`src/windows/splash/splash.html`) displaying WhatsNexus identity, version badge, 6 rotating startup status steps, progress bar, and footer over a strict 7500ms lifecycle.
