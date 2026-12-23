# 通用国际化与本地化治理器（`i18n-governor`）

[![Version](https://img.shields.io/badge/version-2.1.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Category](https://img.shields.io/badge/Category-localizacion-0EA5E9?style=for-the-badge)](../README.zh.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

通用国际化（`i18n`）与本地化治理器（`v2.1.0`），支持任意 `--source-locale`、基于 `.agent/project-blueprint.json` 的 `custom_brand_terms` 白名单保护，以及 `/locale/` 下的 51 种语言与 BCP-47 目录。

---

## 概述

`i18n-governor` 用于消除硬编码的界面字符串，将分散的翻译目录（`locales/`、`i18n/`、`messages/`）统一整合到 `/locale/` 中（在 monorepo 中按独立工作区隔离），提取经过优化的缺失键差异，拦截直接复制自源语言的未翻译文本，校验动态 `{var}` 占位符，并在任务完成前强制确保所有已配置语言的键达到 100% 对等。

---

## 核心能力

- **主参考语言 + 51 种语言目录：** 由 [`assets/languages-51.json`](assets/languages-51.json) 驱动，并将配置持久化到 `.agent/i18n-config.json`。
- **规范化至 `/locale/`（`--normalize-dirs`）：** 按域将旧版翻译文件夹干净地迁移至 `/locale/`，不混淆 frontend、backend 或 API 作用域。
- **零硬编码源码扫描器（`--scan-hardcoded`）：** 在翻译前扫描 JSX/TSX/Vue/HTML/Python 源文件，标记硬编码的 UI 文本。
- **高 Token 效率的差异提取与修补（`--get-diff`、`--apply-patch`）：** 仅提取缺失的键，并原子性地修补目标 `.json` 词典。
- **100% 对等性与占位符门禁（`--audit`）：** 拦截缺失的键、未本地化的相同回退字符串以及损坏的 `{var}` 插值变量。
- **24 小时自更新检查门禁：** 包含 [`scripts/check_update.py`](scripts/check_update.py)，支持本地缓存与离线回退。

---

## 目录结构

```text
i18n-governor/
├── SKILL.md                      # 规范的技能契约与 5 大治理支柱
├── README.md                     # 英文主文档
├── README.es.md                  # 西班牙语镜像文档
├── scripts/
│   ├── check_update.py           # 24 小时缓存更新检查门禁
│   └── i18n_manager.py           # 确定性 i18n 配置器、扫描器与审计器
├── assets/
│   └── languages-51.json         # 官方 51 种语言 ISO 目录
└── references/
    └── REFERENCE.md              # 技术参考与 monorepo 域隔离规则
```

---

## 用法与 CLI 命令

```bash
# 0. 检查技能更新（阶段 0）
python3 skills/i18n-governor/scripts/check_update.py

# 1. 配置主语言与目标语言
python3 skills/i18n-governor/scripts/i18n_manager.py --configure --primary es --targets "en,pt,fr,de"

# 2. 将旧版 i18n 目录规范化至 /locale/
python3 skills/i18n-governor/scripts/i18n_manager.py --normalize-dirs

# 3. 扫描源代码中的硬编码 UI 字符串
python3 skills/i18n-governor/scripts/i18n_manager.py --scan-hardcoded

# 4. 提取缺失的键并向目标语言应用补丁
python3 skills/i18n-governor/scripts/i18n_manager.py --get-diff --env frontend --target en
python3 skills/i18n-governor/scripts/i18n_manager.py --apply-patch '{"nav.home":"Home"}' --env frontend --target en

# 5. 强制执行 100% 对等性审计门禁
python3 skills/i18n-governor/scripts/i18n_manager.py --audit
```

---

## 安装

```bash
./scripts/install-skill.sh --skill i18n-governor --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← 技能目录](../README.zh.md) · [集群根目录](../../README.zh.md) · [契约（`SKILL.md`）](SKILL.md)
