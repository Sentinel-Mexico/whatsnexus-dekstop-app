<p align="center">
  <img src="src/icons/whatsnexus-logo.svg" alt="WhatsNexus 标志" width="96" />
</p>

# WhatsNexus Desktop

![版本](https://img.shields.io/badge/VERSION-v2.5.0-4c9e5f?style=for-the-badge)
![平台](https://img.shields.io/badge/PLATFORMS-WINDOWS%20%7C%20MACOS%20%7C%20LINUX-1e2922?style=for-the-badge)
![运行时](https://img.shields.io/badge/TAURI%20v2-RUST-2d3d33?style=for-the-badge&logo=tauri&logoColor=edf4ef)
![许可证](https://img.shields.io/badge/LICENSE-GPL--3.0--OR--LATER-3f8851?style=for-the-badge)

> 🌐 **语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

**WhatsNexus** 是一款轻量级开源桌面客户端，用于同时管理多个 WhatsApp Web 账号。基于 **Rust 与 Tauri v2** 构建（无需打包 Chromium 与 Node.js），为每个账号提供独立原生 WebView、懒加载启动、激进内存休眠（`5/10/20/30 分钟` + 手动休眠按钮）、16 套模块化主题和 55 种语言。

> 原 Electron 版本已完整保留在 `legacy/electron` 分支中。

## 安装与脚本

```bash
git clone https://github.com/Sentinel-Mexico/WhatsNexus-Dekstop.git
cd WhatsNexus-Dekstop
npm install
npm run dev
```

- `npm run dev` / `npm start`：启动 Tauri v2 开发模式
- `npm run build:release`：构建优化后的 Rust 发布二进制文件
- `npm test`：运行 JS/语言/主题/版本校验与 `cargo test`

## 文档与许可证

请参阅 [docs/README.md](docs/README.md)、[GLOSSARY.md](GLOSSARY.md)、[changelog.md](changelog.md) 与 [changelog-dev.md](changelog-dev.md)。基于 **GNU GPL v3.0 or later** 许可发布（详见 [LICENSE](LICENSE)），由 **Sentinel Studio**（Sentinel México）维护。
