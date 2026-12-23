# 运行时验证治理器（`vibe-verify-governor`）

[![Version](https://img.shields.io/badge/version-1.4.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Category](https://img.shields.io/badge/Category-calidad-0EA5E9?style=for-the-badge)](../README.zh.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

确定性 `shell=False` 运行时验证闸门、反幻觉防火墙、严格 3 阶段 `ub-mode` 闸门（`--ub-gate`：`CRAP < 10`、最小化编辑、断言强度、`--mutate-check`）、多语言 TDD（`--audit-tdd`、面向 Python、TS/JS、Go、Rust 的 `--scaffold-test`）、根目录冒烟构建、灵活的 E2E（Playwright、Cypress、`--e2e-cmd`）以及熔断器（`v1.4.0`）。

---

## 概述

`vibe-verify-governor` 弥合了实现类领域技能（*Domain Skills*）与 `semver-governor` 之间的鸿沟。在接受任何发布或完成声明之前，它会创建非破坏性的 Git 影子快照（`--snapshot`），扫描已编辑文件中的 AI 截断占位符、合并冲突、调试器残留和密钥泄露（`--audit-slop`），评估圈复杂度（$CC \le 10$）、CRAP < 10、嵌套深度、不可达代码与 DRY 克隆（`--audit-clean`），编译修改文件及其 1 跳依赖项（`--verify`），运行带超时保护的测试（`--test-cmd`），并在出现重复死循环时触发 `OPEN` 状态熔断器。

---

## 核心能力

- **飞行前影子快照（`--snapshot`）：** 通过 `git stash create` 在 `.agent/verify-ledger.json` 中记录不可变检查点，而不污染分支历史。
- **Anti-Slop 与安全防火墙（`--audit-slop`）：** 拦截偷懒的 LLM 省略号截断、未实现的智能体桩代码、Git 冲突标记、残留的 `debugger`/`breakpoint()` 调用、损坏的本地导入以及高熵凭据（$H \ge 3.65$）。
- **整洁代码、复杂度与 CRAP < 10 闸门（`--audit-clean`）：** 计算 Python/多语言 McCabe 圈复杂度、结合测试引用计算 CRAP 分数，并检查嵌套深度（`> 4`）、函数长度（`> 65`）、参数个数（`> 6`）、不可达代码及 8 行 DRY 重复克隆。
- **爆炸半径多语言验证（`--verify`）：** 交叉引用 `.agent/topology-index.json` 中的 `in<-` 依赖项，并校验 Python（`ast` + `py_compile`）、JSON（`json.loads`）、POSIX Bash（`bash -n`）、Node JS（`node --check`）、TypeScript（`tsc --noEmit`）和 Rust（`cargo check`）。
- **严格 `ub-mode` 闸门与影子变异测试（`--ub-gate`、`--audit-minimal-edit`、`--audit-assertions`、`--mutate-check`）：** 强制限制最小差异改动率（`<=65%`）、`CRAP < 10`、零 DRY 克隆、非空洞/非同义反复断言，并执行轻量级单算子变异测试且无条件按字节精确还原。
- **闭环 TDD 与测试脚手架生成（`--audit-tdd`、`--scaffold-test`）：** 审计生产模块是否配有成对的单元测试（`test_*.py`、`*.test.ts`），并为公开符号生成确定性的 `unittest`/`vitest` 骨架。
- **根目录冒烟构建与 Playwright E2E（`--smoke-build`、`--scaffold-e2e`、`--e2e`）：** 从 `/` 执行 `npx tsc --noEmit` + `npm run build`（或原生根目录构建），并运行无头 Playwright E2E 测试捕获 `console.error`、`pageerror` 与 HTTP `>= 500`，将失败反馈至 `.agent/verify-ledger.json`。
- **带超时的沙箱测试运行器（`--test-cmd`、`--timeout`）：** 过滤破坏性 shell 命令、剥离敏感环境变量、强制严格超时并将原始日志归档至 `.agent/recovery-vault/`。
- **防死循环熔断器（`--rollback`、`--reset-circuit`）：** 在连续出现 2 次相同错误指纹或连续 3 次失败后自动切换至 `OPEN` 状态，强制回滚快照或进行根因分析。
- **24 小时自更新闸门：** 内置 [`scripts/check_update.py`](scripts/check_update.py)，支持本地缓存与离线回退。

---

## 目录结构

```text
vibe-verify-governor/
├── SKILL.md                      # 规范技能契约与验证协议
├── README.md                     # 英文主文档
├── README.es.md                  # 西班牙语镜像文档
├── README.fr.md                  # 法语镜像文档
├── README.ru.md                  # 俄语镜像文档
├── README.zh.md                  # 简体中文镜像文档
├── scripts/
│   ├── check_update.py           # 24 小时缓存更新检查闸门
│   └── verify_engine.py          # 确定性防火墙、编译器、沙箱与熔断器引擎
├── assets/                       # 本地缓存与运行时资源目录
└── references/
    └── REFERENCE.md              # 形式化契约、熔断器与安全规范
```

---

## 使用与 CLI 命令

```bash
# 0. 检查技能更新（阶段 0）
python3 skills/vibe-verify-governor/scripts/check_update.py --soft

# 1. 在编辑前捕获非破坏性快照
python3 skills/vibe-verify-governor/scripts/verify_engine.py --root . --snapshot "pre-feature-checkpoint"

# 2. 运行静态 anti-slop 防火墙与整洁代码 CRAP < 10 / DRY 复杂度审计
python3 skills/vibe-verify-governor/scripts/verify_engine.py --root . --audit-slop
python3 skills/vibe-verify-governor/scripts/verify_engine.py --root . --audit-clean

# 3. 运行 ub-mode 闸门、影子变异检查、TDD、根目录冒烟构建与验证
python3 skills/vibe-verify-governor/scripts/verify_engine.py --root . --ub-gate
python3 skills/vibe-verify-governor/scripts/verify_engine.py --root . --audit-tdd
python3 skills/vibe-verify-governor/scripts/verify_engine.py --root . --smoke-build
python3 skills/vibe-verify-governor/scripts/verify_engine.py --root . --verify --audit-clean --test-cmd "bash ./scripts/validate-skills.sh"

# 4. 回滚至上一个干净快照，或查看/重置熔断器
python3 skills/vibe-verify-governor/scripts/verify_engine.py --root . --status
python3 skills/vibe-verify-governor/scripts/verify_engine.py --root . --rollback
python3 skills/vibe-verify-governor/scripts/verify_engine.py --root . --reset-circuit --reason "根因已解决"
```

---

## 安装

```bash
./scripts/install-skill.sh --skill vibe-verify-governor --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← 技能目录](../README.zh.md) · [集群根目录](../../README.zh.md) · [契约（`SKILL.md`）](SKILL.md)
