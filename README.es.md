<p align="center">
  <img src="src/icons/whatsnexus-logo.svg" alt="Logo de WhatsNexus" width="96" />
</p>

# WhatsNexus Desktop

![Versión](https://img.shields.io/badge/VERSIÓN-v3.1.0-4c9e5f?style=for-the-badge)
![Plataformas](https://img.shields.io/badge/PLATAFORMAS-WINDOWS%20%7C%20MACOS%20%7C%20LINUX-1e2922?style=for-the-badge)
![Runtime](https://img.shields.io/badge/TAURI%20v2-RUST-2d3d33?style=for-the-badge&logo=tauri&logoColor=edf4ef)
![Licencia](https://img.shields.io/badge/LICENCIA-GPL--3.0--OR--LATER-3f8851?style=for-the-badge)

> 🌐 **Idioma:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

**WhatsNexus** es un cliente de escritorio ligero y de código abierto para gestionar múltiples cuentas de WhatsApp Web de forma simultánea. Migrado a **Rust y Tauri v2** (sin Chromium ni Node.js empaquetados), usa WebViews nativos del sistema aislados por cuenta, arranque *lazy*, hibernación agresiva configurable (`5/10/20/30 min` + botón manual **Hibernar**), 16 paletas modulares y 55 idiomas.

> La versión previa en Electron permanece intacta en la rama `legacy/electron`.

## Características Principales

- **Núcleo Rust + Tauri v2 (`src-tauri/`):** Sin sobrecarga de Electron ni Node.js, binario compacto y menor consumo base de RAM.
- **Aislamiento Estricto por Cuenta:** Cada cuenta corre en su propio WebView nativo hijo (`acc_<id>`) con `data_directory` persistente e independiente.
- **Ahorro Agresivo de RAM:**
  - **Arranque Lazy:** Solo la cuenta activa abre su WebView al iniciar; las demás inician hibernadas (`0 MB`).
  - **Hibernación Configurable:** `5 min`, `10 min` (predeterminado), `20 min`, `30 min` o desactivada.
  - **Botón Manual "Hibernar" y Monitor en Vivo:** Destruye el proceso del WebView con `webview.close()` y muestra la RAM total en tiempo real desde la pestaña **Cuentas**.
- **Splash Loader de 7.5s:** Ventana de inicio (`src/windows/splash/splash.html`) con 6 estados rotativos, insignia de versión y pie de página.
- **16 Paletas JSON y Estudio de Personalización:** Ubicadas en `styles/palettes/*.json` sobre la arquitectura modular Sentinel (`styles/`).
- **55 Idiomas (i18n):** En `locale/`, incluyendo Tengwar y Klingon CSUR con fuentes locales.
- **Protección Offline y Freedoom WASM:** Reconexión bifurcada, minijuego T-Rex y Freedoom cargado en `<iframe>` bajo demanda.

## Instalación y Scripts

```bash
git clone https://github.com/Sentinel-Mexico/WhatsNexus-Dekstop.git
cd WhatsNexus-Dekstop
npm install
npm run dev
```

| Script | Descripción |
| :--- | :--- |
| `npm run dev` / `npm start` | Inicia WhatsNexus en modo desarrollo Tauri v2 |
| `npm run build:release` | Prepara el frontend y compila el binario optimizado en Rust |
| `npm run build` | Genera paquetes nativos con `tauri build` |
| `npm test` | Ejecuta validaciones JS/i18n/temas/versión + `cargo test` |
| `npm run optimize:media` | Convierte imágenes locales a WebP y videos a WebM |

## Documentación y Licencia

Consulta [docs/README.md](docs/README.md), [docs/architecture.md](docs/architecture.md), [GLOSSARY.md](GLOSSARY.md), [changelog.md](changelog.md) y [changelog-dev.md](changelog-dev.md). Distribuido bajo **GNU GPL v3.0 o posterior** ([LICENSE](LICENSE)). Mantenido por **Sentinel Studio** (Sentinel México).
