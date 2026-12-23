<p align="center">
  <img src="src/icons/whatsnexus-logo.svg" alt="WhatsNexus 标志" width="96" />
</p>

# WhatsNexus Desktop

![版本](https://img.shields.io/badge/VERSION-v2.5.0-4c9e5f?style=for-the-badge)
![平台](https://img.shields.io/badge/PLATFORMS-WINDOWS%20%7C%20MACOS%20%7C%20LINUX-1e2922?style=for-the-badge)
![运行时](https://img.shields.io/badge/ELECTRON-43.8.3-2d3d33?style=for-the-badge&logo=electron&logoColor=edf4ef)
![许可证](https://img.shields.io/badge/LICENSE-GPL--3.0--OR--LATER-3f8851?style=for-the-badge)

> 🌐 **语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

**WhatsNexus** 是一款开源桌面客户端，用于同时管理多个 WhatsApp Web 账号。基于 Electron 构建，提供严格的会话隔离（`persist:acc_*`）、智能标签页休眠、双场景离线保护、16 套模块化主题以及 55 种语言支持。

## 核心特性

- **多账号并行管理：** 通过紧凑的侧边栏同时运行多个 WhatsApp Web 账号。
- **严格会话隔离与沙盒：** 独立持久化分区（`persist:acc_*`）、`sandbox: true`、`contextIsolation: true` 及默认拒绝（Deny-by-Default）权限策略。
- **智能标签页休眠：** 空闲 20 分钟后自动销毁 `<webview>`，每个标签页最多释放约 450 MB 内存。
- **双场景离线保护：** 支持热断线自动重连与冷启动手动重扫，内置模块化 T-Rex 恐龙小游戏（`src/renderer/dino-game.js`）。
- **7.5 秒品牌启动页：** 无边框启动窗口（`src/windows/splash/splash.html`），包含 6 个动态启动阶段、版本徽章与页脚信息。
- **16 套模块化主题与自定义工作室：** 位于 `styles/palettes/*.json`，并遵循 Sentinel 视觉架构（`styles/`）。
- **55 种语言本地化：** 位于 `locale/` 目录（含 Tengwar 和 Klingon CSUR 构造语言及内置字体）。
- **代理隔离与 WebRTC 防护：** 支持 HTTP/HTTPS/SOCKS5/PAC 代理及双重 WebRTC IP 泄漏防护，集成系统托盘徽章与 GitHub Releases 自动更新。

## 安装与脚本

```bash
git clone https://github.com/Sentinel-Mexico/WhatsNexus-Dekstop.git
cd WhatsNexus-Dekstop
npm install
npm start
```

- `npm start`：启动开发环境
- `npm test`：运行语法、55 种语言键一致性、16 套主题与版本校验
- `npm run optimize:media`：将本地图片转换为 WebP、本地视频转换为 WebM
- `npm run build`：使用 `electron-builder --publish never` 构建安装包

## 文档与许可证

请参阅 [docs/README.md](docs/README.md)、[docs/architecture.md](docs/architecture.md)、[GLOSSARY.md](GLOSSARY.md)、[changelog.md](changelog.md) 与 [changelog-dev.md](changelog-dev.md)。本项目基于 **GNU GPL v3.0 or later** 许可发布（详见 [LICENSE](LICENSE)），由 **Sentinel Studio**（Sentinel México）维护。
