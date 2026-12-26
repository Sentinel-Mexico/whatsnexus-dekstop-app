<p align="center">
  <img src="src/icons/whatsnexus-logo.svg" alt="Логотип WhatsNexus" width="96" />
</p>

# WhatsNexus Desktop

![Версия](https://img.shields.io/badge/VERSION-v3.1.2-4c9e5f?style=for-the-badge)
![Платформы](https://img.shields.io/badge/PLATFORMS-WINDOWS%20%7C%20MACOS%20%7C%20LINUX-1e2922?style=for-the-badge)
![Runtime](https://img.shields.io/badge/TAURI%20v2-RUST-2d3d33?style=for-the-badge&logo=tauri&logoColor=edf4ef)
![Лицензия](https://img.shields.io/badge/LICENSE-GPL--3.0--OR--LATER-3f8851?style=for-the-badge)

> 🌐 **Язык:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

**WhatsNexus** — лёгкий клиент с открытым исходным кодом для одновременной работы с несколькими аккаунтами WhatsApp Web. Построен на **Rust и Tauri v2** (без встроенного Chromium и Node.js): изолированные нативные WebView для каждого аккаунта, ленивый запуск, агрессивная гибернация (`5/10/20/30 мин` + ручная кнопка), 16 тем и 55 языков.

> Предыдущая версия на Electron сохранена в ветке `legacy/electron`.

## Установка и запуск

```bash
git clone https://github.com/Sentinel-Mexico/WhatsNexus-Dekstop.git
cd WhatsNexus-Dekstop
npm install
npm run dev
```

- `npm run dev` / `npm start` — запуск в режиме разработки Tauri v2
- `npm run build:release` — сборка оптимизированного бинарника Rust
- `npm test` — проверка JS/локалей/тем и `cargo test`

## Документация и лицензия

См. [docs/README.md](docs/README.md), [GLOSSARY.md](GLOSSARY.md), [changelog.md](changelog.md) и [changelog-dev.md](changelog-dev.md). Лицензия: **GNU GPL v3.0 or later** ([LICENSE](LICENSE)). Поддерживается **Sentinel Studio** (Sentinel México).
