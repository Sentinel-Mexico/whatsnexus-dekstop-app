<p align="center">
  <img src="src/icons/whatsnexus-logo.svg" alt="Logo de WhatsNexus" width="96" />
</p>

# WhatsNexus Desktop

![Versión](https://img.shields.io/badge/VERSIÓN-v2.5.0-4c9e5f?style=for-the-badge)
![Plataformas](https://img.shields.io/badge/PLATAFORMAS-WINDOWS%20%7C%20MACOS%20%7C%20LINUX-1e2922?style=for-the-badge)
![Runtime](https://img.shields.io/badge/ELECTRON-43.8.3-2d3d33?style=for-the-badge&logo=electron&logoColor=edf4ef)
![Licencia](https://img.shields.io/badge/LICENCIA-GPL--3.0--OR--LATER-3f8851?style=for-the-badge)

> 🌐 **Idioma:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

**WhatsNexus** es una aplicación de escritorio de código abierto diseñada para gestionar múltiples cuentas de WhatsApp Web de forma simultánea. Construida sobre Electron con aislamiento estricto de sesiones (`persist:acc_*`), hibernación inteligente de pestañas, protección offline bifurcada, 16 paletas modulares y 55 idiomas globales.

## Descripción General

Quienes administran cuentas personales, laborales y comerciales en WhatsApp suelen recurrir a múltiples perfiles de navegador o perder privacidad y notificaciones. WhatsNexus ejecuta cada cuenta en una partición `<webview>` aislada con permisos de hardware bajo política Deny-by-Default, proxy y escudo WebRTC por sesión, bandeja del sistema con contador dinámico de no leídos y actualizaciones automáticas vía GitHub Releases.

## Características Principales

- **Gestión Multi-Cuenta:** Múltiples sesiones simultáneas de WhatsApp Web en una barra lateral compacta.
- **Aislamiento Estricto y Sandboxing:** Particiones persistentes (`persist:acc_*`) con `sandbox: true`, `contextIsolation: true` y permisos Deny-by-Default.
- **Sesiones Persistentes:** Escanea el código QR una sola vez; las sesiones persisten localmente.
- **Hibernación Inteligente de Pestañas:** Libera hasta ~450 MB de RAM por pestaña inactiva tras 20 minutos.
- **Protección Offline Bifurcada:** Reconexión automática en caliente y reescaneo manual en frío, junto al minijuego T-Rex (`src/renderer/dino-game.js`).
- **Splash Loader de 7.5s:** Ventana de inicio (`src/windows/splash/splash.html`) con 6 estados rotativos, insignia de versión, barra de progreso y pie de página.
- **Motor Modular de Temas y Personalizador:** 16 paletas JSON en 4 categorías (`styles/palettes/*.json`), edición en vivo de tokens `:root` y arquitectura visual Sentinel (`styles/`).
- **Internacionalización Global (i18n):** 55 idiomas bajo demanda en `locale/` (incluyendo Tengwar y Klingon CSUR con fuentes locales).
- **Aislamiento de Proxy y Escudo WebRTC:** Reglas HTTP/HTTPS/SOCKS5/PAC y mitigación de fugas IP por WebRTC.
- **Bandeja del Sistema y Actualizaciones OTA:** Insignias dinámicas de no leídos y `electron-updater`.
- **Distribución Multiplataforma:** `.deb`, `.AppImage`, `.snap`, `.pacman`, `.dmg`, `.exe` (NSIS), `.appx`, `.msix` y receta AUR (`scripts/aur/PKGBUILD.template`).

## Arquitectura y Seguridad

```mermaid
flowchart TD
    Main["Proceso Principal (src/main-process/main.js)"] --> Splash["Splash 7.5s (src/windows/splash/)"]
    Main --> Renderer["Ventana Principal (src/renderer/)"]
    Main --> Preloads["Puentes Preload (src/preload/)"]
    Main --> Locales["55 Idiomas (locale/)"]
    Main --> Styles["Tokens y 16 Paletas (styles/)"]
    Renderer --> W1["Webview Sesión A (persist:acc_1)"]
    Renderer --> W2["Webview Sesión B (persist:acc_2)"]
    Preloads --> W1
    Preloads --> W2
    Renderer --> Doom["Freedoom WASM (src/assets/doom/)"]
```

## Instalación y Uso

```bash
git clone https://github.com/Sentinel-Mexico/WhatsNexus-Dekstop.git
cd WhatsNexus-Dekstop
npm install
npm start
```

| Script | Descripción |
| :--- | :--- |
| `npm start` | Inicia WhatsNexus en modo desarrollo |
| `npm test` | Ejecuta validaciones de sintaxis, 55 idiomas, 16 paletas y versión |
| `npm run optimize:media` | Convierte imágenes locales a WebP y videos locales a WebM |
| `npm run build` | Genera instaladores con `electron-builder --publish never` |
| `npm run download-doom` | Descarga los activos de Freedoom WASM |

## Documentación

- [Índice de Documentación](docs/README.md)
- [Arquitectura](docs/architecture.md)
- [Aislamiento de Sesiones](docs/session-isolation.md)
- [Memoria e Hibernación](docs/memory-and-performance.md)
- [Pruebas y QA](docs/testing.md)
- [Mantenimiento](docs/maintenance.md)
- [Diagnóstico y Reportes](docs/reporting.md)
- [Glosario de Dominio](GLOSSARY.md)
- [Changelog Producción](changelog.md) | [Changelog Desarrollo](changelog-dev.md)

## Contribución y Licencia

El desarrollo activo se realiza en la rama `dev`. Inspirado conceptualmente en [ZapZap](https://github.com/rafatosta/zapzap) de Rafael Tosta, con implementación independiente en Electron. Distribuido bajo **GNU GPL v3.0 o posterior** — consulta [LICENSE](LICENSE). Mantenido por **Sentinel Studio** (Sentinel México).
