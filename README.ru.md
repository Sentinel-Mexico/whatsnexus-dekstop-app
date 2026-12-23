<p align="center">
  <img src="src/icons/whatsnexus-logo.svg" alt="Логотип WhatsNexus" width="96" />
</p>

# WhatsNexus Desktop

![Версия](https://img.shields.io/badge/VERSION-v2.5.0-4c9e5f?style=for-the-badge)
![Платформы](https://img.shields.io/badge/PLATFORMS-WINDOWS%20%7C%20MACOS%20%7C%20LINUX-1e2922?style=for-the-badge)
![Runtime](https://img.shields.io/badge/ELECTRON-43.8.3-2d3d33?style=for-the-badge&logo=electron&logoColor=edf4ef)
![Лицензия](https://img.shields.io/badge/LICENSE-GPL--3.0--OR--LATER-3f8851?style=for-the-badge)

> 🌐 **Язык:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

**WhatsNexus** — настольное приложение с открытым исходным кодом для одновременной работы с несколькими аккаунтами WhatsApp Web. Построено на Electron со строгой изоляцией сессий (`persist:acc_*`), гибернацией вкладок, защитой от потери сети, 16 модульными темами и поддержкой 55 языков.

## Основные возможности

- **Несколько аккаунтов одновременно** в компактной вертикальной панели.
- **Строгая изоляция сессий** (`persist:acc_*`), `sandbox: true`, `contextIsolation: true` и политика разрешений Deny-by-Default.
- **Интеллектуальная гибернация** неактивных вкладок через 20 минут (экономия до ~450 МБ ОЗУ на вкладку).
- **Двухсценарный офлайн-экран** и встроенная игра T-Rex (`src/renderer/dino-game.js`).
- **Экран загрузки 7.5 с** (`src/windows/splash/splash.html`) с 6 этапами запуска и нижним колонтитулом.
- **16 модульных JSON-тем** (`styles/palettes/*.json`), студия кастомизации и токены Sentinel (`styles/`).
- **55 языков** в `locale/` (включая Tengwar и Klingon CSUR с локальными шрифтами).
- **Прокси-изоляция и защита WebRTC**, системный трей со счётчиком непрочитанных и OTA-обновления через GitHub Releases.

## Установка и запуск

```bash
git clone https://github.com/Sentinel-Mexico/WhatsNexus-Dekstop.git
cd WhatsNexus-Dekstop
npm install
npm start
```

- `npm start` — запуск приложения в режиме разработки
- `npm test` — проверка синтаксиса, 55 локалей, 16 тем и версий
- `npm run optimize:media` — конвертация локальных изображений в WebP и видео в WebM
- `npm run build` — сборка установщиков через `electron-builder --publish never`

## Документация и лицензия

См. [docs/README.md](docs/README.md), [docs/architecture.md](docs/architecture.md), [GLOSSARY.md](GLOSSARY.md), [changelog.md](changelog.md) и [changelog-dev.md](changelog-dev.md). Лицензия: **GNU GPL v3.0 or later** ([LICENSE](LICENSE)). Поддерживается **Sentinel Studio** (Sentinel México).
