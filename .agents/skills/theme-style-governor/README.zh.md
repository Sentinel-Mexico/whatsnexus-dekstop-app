# 通用主题、样式与响应式治理器（`theme-style-governor`）

[![Version](https://img.shields.io/badge/version-2.2.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Category](https://img.shields.io/badge/Category-diseno-0EA5E9?style=for-the-badge)](../README.zh.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

通用视觉架构、W3C 设计令牌、可选 `--theme-policy`（`dual-os | dark-only | light-only | multi-theme`）、**100% 响应式防护**以及**不限 UI 库与审美风格的 60fps UX 动效与零 CLS 防护**（`v2.2.0`）。

---

## 概述

`theme-style-governor` 将所有样式集中到用户选定的主目录（`styles` 或 `themes`）中，并划分为 7 个专用子目录（`tokens/`、`themes/`、`base/`、`layouts/`、`components/`、`utilities/`、`adapters/`）以及单一 `@layer` 入口文件 `index.css`。它将主题严格限定为 `light.json` 和 `dark.json`，默认自动跟随访客的操作系统/浏览器偏好（`system`，直到手动切换覆盖），强制禁止硬编码样式并拦截响应式视口与布局陷阱。

---

## 核心能力

- **严格主目录与 7 子目录架构（`--configure`）：** 结合 [`assets/themes-presets.json`](assets/themes-presets.json) 初始化 `/styles/` 或 `/themes/`（仅限 `light` 和 `dark`）。
- **操作系统偏好自动检测（`--compile`）：** 在 `base/variables.css` 中生成 `@media (prefers-color-scheme: dark)` 规则、零闪烁（zero-FOUC）守卫 `adapters/fouc-guard.js` 与响应式切换器 `adapters/theme-switcher.ts`。
- **100% 原生响应式防护（`layouts/responsive.css`）：** 内置 `320px–4K` 移动优先断点、`env(safe-area-inset-*)` 刘海屏安全边距、基于 `@media (pointer: coarse)` 的 `44x44px`（`2.75rem`）触控目标、`.table-responsive` 以及 i18n 文本溢出防护。
- **硬编码、响应式与 60fps 动效扫描器（`--scan-hardcoded`、`--scan-responsive`、`--scan-motion`）：** 拦截原始十六进制/`rgb()` 字面量、内联样式、默认 Tailwind 颜色工具类、缺失视口标签、固定像素宽度（`>320px`）、`100vh`/`100vw` 陷阱、未包裹的 `<table>`、刚性网格、`transition: all`、CPU 布局动画、过慢时长（`>=400ms`）、`linear` 空间缓动以及未预留尺寸的 `<img>` CLS 跳动。
- **不限审美风格的 60fps 防护（`utilities/animations.css`）：** 提供 GPU 图层隔离（`.gpu-layer`）、`@starting-style` 挂载过渡（`.motion-enter`）、按压触觉缩放（`--scale-press`）、`.skeleton-box` 骨架闪烁（`contain: layout paint`）以及 `prefers-reduced-motion` 支持，不绑定任何特定 UI 库或固定设计语言。
- **全量审计闸门（`--audit`）：** 验证 `light` <-> `dark` 令牌 100% 对等、WCAG AA 对比度（`>= 4.5:1`）、零硬编码视觉值、零响应式违规与零 60fps 动效陷阱。
- **24 小时自更新闸门：** 内置 [`scripts/check_update.py`](scripts/check_update.py)，支持本地缓存与离线回退。

---

## 目录结构

```text
theme-style-governor/
├── SKILL.md                      # 规范技能契约与 6 项不变量
├── README.md                     # 英文主文档
├── README.es.md                  # 西班牙语镜像文档
├── README.fr.md                  # 法语镜像文档
├── README.ru.md                  # 俄语镜像文档
├── README.zh.md                  # 简体中文镜像文档
├── scripts/
│   ├── check_update.py           # 24 小时缓存更新检查闸门
│   └── theme_manager.py          # 配置器、编译器、硬编码与响应式审计器
├── assets/
│   └── themes-presets.json       # 官方 light（Alabaster Crisp）与 dark（Carbon Slate）预设
└── references/
    └── REFERENCE.md              # 7 子目录映射、操作系统自动检测与扫描规则手册
```

---

## 使用与 CLI 命令

```bash
# 0. 检查技能更新（阶段 0）
python3 skills/theme-style-governor/scripts/check_update.py

# 1. 查看官方 light 与 dark 预设
python3 skills/theme-style-governor/scripts/theme_manager.py --list-themes

# 2. 配置主目录（'styles' 或 'themes'）、模式与基准主题
python3 skills/theme-style-governor/scripts/theme_manager.py --configure \
  --folder-name styles --modes both --primary dark

# 3. 规范化零散 CSS 文件并扫描硬编码 / 响应式 / 60fps 动效违规
python3 skills/theme-style-governor/scripts/theme_manager.py --normalize-dirs
python3 skills/theme-style-governor/scripts/theme_manager.py --scan-hardcoded
python3 skills/theme-style-governor/scripts/theme_manager.py --scan-responsive
python3 skills/theme-style-governor/scripts/theme_manager.py --scan-motion

# 4. 运行完整验证审计闸门（仅在完全同步时返回 exit 0）
python3 skills/theme-style-governor/scripts/theme_manager.py --audit
```

---

## 安装

```bash
./scripts/install-skill.sh --skill theme-style-governor --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← 技能目录](../README.zh.md) · [集群根目录](../../README.zh.md) · [契约（`SKILL.md`）](SKILL.md)
