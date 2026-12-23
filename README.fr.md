<p align="center">
  <img src="src/icons/whatsnexus-logo.svg" alt="Logo WhatsNexus" width="96" />
</p>

# WhatsNexus Desktop

![Version](https://img.shields.io/badge/VERSION-v2.5.0-4c9e5f?style=for-the-badge)
![Plateformes](https://img.shields.io/badge/PLATEFORMES-WINDOWS%20%7C%20MACOS%20%7C%20LINUX-1e2922?style=for-the-badge)
![Runtime](https://img.shields.io/badge/ELECTRON-43.8.3-2d3d33?style=for-the-badge&logo=electron&logoColor=edf4ef)
![Licence](https://img.shields.io/badge/LICENCE-GPL--3.0--OR--LATER-3f8851?style=for-the-badge)

> 🌐 **Langue :** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

**WhatsNexus** est une application de bureau open source permettant de gérer plusieurs comptes WhatsApp Web simultanément. Basée sur Electron avec isolation stricte des sessions (`persist:acc_*`), mise en veille intelligente des onglets, protection hors ligne, 16 palettes modulaires et 55 langues.

## Fonctionnalités Clés

- **Multi-comptes simultanés** avec barre latérale verticale compacte.
- **Isolation stricte** via partitions persistantes (`persist:acc_*`), `sandbox: true`, `contextIsolation: true` et permissions Deny-by-Default.
- **Hibernation intelligente** après 20 minutes d'inactivité (jusqu'à ~450 Mo de RAM libérés par onglet).
- **Protection hors ligne bifurquée** et mini-jeu T-Rex modulaire (`src/renderer/dino-game.js`).
- **Écran de démarrage 7,5 s** (`src/windows/splash/splash.html`) avec 6 étapes dynamiques et pied de page.
- **16 thèmes JSON modulaires** (`styles/palettes/*.json`), studio de personnalisation et tokens Sentinel (`styles/`).
- **55 langues** dans `locale/` (dont Tengwar et Klingon CSUR avec polices intégrées).
- **Proxy isolé & bouclier WebRTC**, icône système avec badge non lu et mises à jour OTA via GitHub Releases.

## Installation et Scripts

```bash
git clone https://github.com/Sentinel-Mexico/WhatsNexus-Dekstop.git
cd WhatsNexus-Dekstop
npm install
npm start
```

- `npm start` : lancer l'application en développement
- `npm test` : vérifier la syntaxe, les 55 langues, les 16 palettes et la version
- `npm run optimize:media` : optimiser les images locales en WebP et vidéos en WebM
- `npm run build` : générer les installateurs avec `electron-builder --publish never`

## Documentation & Licence

Consultez [docs/README.md](docs/README.md), [docs/architecture.md](docs/architecture.md), [GLOSSARY.md](GLOSSARY.md), [changelog.md](changelog.md) et [changelog-dev.md](changelog-dev.md). Distribué sous licence **GNU GPL v3.0 or later** ([LICENSE](LICENSE)). Maintenu par **Sentinel Studio** (Sentinel México).
