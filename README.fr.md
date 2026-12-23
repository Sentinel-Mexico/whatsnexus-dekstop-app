<p align="center">
  <img src="src/icons/whatsnexus-logo.svg" alt="Logo WhatsNexus" width="96" />
</p>

# WhatsNexus Desktop

![Version](https://img.shields.io/badge/VERSION-v3.1.0-4c9e5f?style=for-the-badge)
![Plateformes](https://img.shields.io/badge/PLATEFORMES-WINDOWS%20%7C%20MACOS%20%7C%20LINUX-1e2922?style=for-the-badge)
![Runtime](https://img.shields.io/badge/TAURI%20v2-RUST-2d3d33?style=for-the-badge&logo=tauri&logoColor=edf4ef)
![Licence](https://img.shields.io/badge/LICENCE-GPL--3.0--OR--LATER-3f8851?style=for-the-badge)

> 🌐 **Langue :** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

**WhatsNexus** est un client de bureau léger et open source permettant de gérer plusieurs comptes WhatsApp Web simultanément. Propulsé par **Rust et Tauri v2** (sans Chromium ni Node.js embarqués), il isole chaque compte dans un WebView natif, applique un démarrage paresseux et une hibernation agressive (`5/10/20/30 min` + bouton manuel), avec 16 palettes modulaires et 55 langues.

> La version Electron précédente est conservée sur la branche `legacy/electron`.

## Installation et Scripts

```bash
git clone https://github.com/Sentinel-Mexico/WhatsNexus-Dekstop.git
cd WhatsNexus-Dekstop
npm install
npm run dev
```

- `npm run dev` / `npm start` : lancer WhatsNexus avec Tauri v2
- `npm run build:release` : compiler le binaire Rust optimisé
- `npm test` : exécuter les vérifications JS et `cargo test`

## Documentation & Licence

Consultez [docs/README.md](docs/README.md), [GLOSSARY.md](GLOSSARY.md), [changelog.md](changelog.md) et [changelog-dev.md](changelog-dev.md). Licence **GNU GPL v3.0 or later** ([LICENSE](LICENSE)). Maintenu par **Sentinel Studio** (Sentinel México).
