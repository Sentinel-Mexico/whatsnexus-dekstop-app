# Domain Glossary (Ubiquitous Language)

Canonical domain terms for **WhatsNexus Desktop** (`desktop_app`, Rust + Tauri v2), aligned with the Sentinel México Cluster architecture and `/locale/` dictionaries:

- **Native Child WebView (`acc_<id>`)**: Isolated OS WebView instance (WebKitGTK on Linux, WebView2 on Windows, WKWebView on macOS) mounted inside the main Tauri window via `Window::add_child`, each with its own persistent `data_directory`.
- **Lazy Startup**: Only the single active account opens a native WebView at launch; all other enabled accounts start hibernated (`0 MB` guest RAM).
- **Aggressive Tab Hibernation**: Calls `webview.close()` in Rust to destroy the OS WebView process completely after a configurable idle timeout (`5`, `10` default, `20`, `30` min, or disabled) or manually via the **Hibernar** button.
- **Tauri Frontend Bridge (`src/preload/tauri-bridge.js`)**: Lightweight JS shim exposing `window.whatsnexusAPI`, `window.electronAPI` (compatibility), and `window.splashAPI` over `window.__TAURI__.core.invoke`.
- **Guest Init Script (`src-tauri/src/guest_script.rs`)**: JavaScript injected into every WhatsApp Web WebView to intercept notifications, enforce DND/privacy presets, shield WebRTC APIs, sync Dark/Light themes, filter Meta AI from avatar extraction, and route external links safely.
- **Strict External URL Guard (`src-tauri/src/security.rs`)**: Allows only public `http:`/`https:` URLs, blocking credentials, `localhost`, loopback, link-local, and RFC1918 private networks.
- **Modular Theme Palette**: Standalone JSON color scheme in `styles/palettes/*.json` across 4 validated tiers (`own`, `custom`, `messaging`, `pop_culture`) with live `:root` injection and a built-in Customization Studio.
- **Conlang CSUR**: Unicode Private Use Area encoding with bundled fonts (`TengwarTelcontar` and `Klingon-pIqaD`) in `src/assets/fonts/`.
- **Freedoom Protocol (`doom-view`)**: Optional offline WebAssembly Easter Egg powered by Freedoom Phase 1 (`freedoom1.wad`) inside a lazy `<iframe>` destroyed immediately on close.
- **Splash Loader (7.5s)**: Frameless startup window (`src/windows/splash/splash.html`) displaying WhatsNexus identity, live version badge, 6 rotating startup status steps, progress bar, and footer over a strict 7500ms lifecycle.
