# Gobernador de Economía de Tokens (`token-economy-governor`)

[![Version](https://img.shields.io/badge/version-1.4.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Category](https://img.shields.io/badge/Category-gobernanza-0EA5E9?style=for-the-badge)](../README.es.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

Gobernador bidireccional de presupuesto de tokens (`v1.4.0`) con indexación topológica incremental, CodeLedger AST persistente con slicing quirúrgico (`--codeledger-sync`, `--inspect-ledger`, `--read-symbol`), delegación en cuarentena SHA-256 (`--register-script` / `--delegate-script`), bóveda de logs, cierres *unslop* y handoff/resume criptográfico (`--handoff` / `--resume`).

---

## Resumen

`token-economy-governor` evita escaneos ciegos, relecturas innecesarias, pérdida de contexto por agotamiento de cuota y prosa redundante. Mediante `economy_engine.py`, actualiza en $O(\Delta)$ los mapas `.agent/TOPOLOGY_MATRIX.md`, rastrea archivos en `.agent/session-codeledger.json` (`--record-touch` / `--session-ledger`), delega refactors a `.agent/auto-scripts/` (`--delegate-script`), compila `.agent/HANDOFF.md` sanitizando secretos y validando `tree_sig` (`--handoff` / `--resume`), resguarda logs (`--exec-digest` / `--restore`) y genera cierres basados en diffs (`--turn-summary`).

---

## Capacidades Clave

- **Mapa Topológico Incremental (`--ensure`, `--sync`):** Detecta archivos agregados o modificados por firma de árbol y actualiza dependencias entre símbolos en $O(\Delta)$.
- **Consultas de Subgrafos (`--query`):** Extrae solo dependencias directas e inversas a profundidad `--depth` alrededor del archivo a editar.
- **CodeLedger AST Persistente y Slicing Quirúrgico (`--codeledger-sync`, `--inspect-ledger`, `--read-symbol`):** Persiste `node_sig` SHA-256, rangos activos de `git diff` y mapas de líneas por símbolo (`L_start-L_end`) en `.agent/codeledger.json` para leer funciones/clases aisladas sin reabrir archivos completos.
- **Handoff y Reanudación Criptográfica (`--handoff`, `--resume`):** Compila estado L1/L2/L3 (`<300` tokens) en `.agent/HANDOFF.md` + `.agent/handoff-state.json` redactando credenciales/tokens ABCT y validando `tree_sig` al reanudar.
- **Delegación en Cuarentena Firmada (`--list-scripts`, `--register-script`, `--delegate-script`):** Audita reglas AST/léxicas (bloqueando red, self-poisoning, `shell=True`, `eval` y plano de control), firma scripts SHA-256 en `.agent/auto-scripts-registry.json`, limpia secretos del entorno y retorna salidas limpias (`<120` tokens).
- **Cierre *Unslop* y Perfiles (`--turn-summary`, `--profile`):** Emite resúmenes compactos de `git diff --stat` respetando bloques SQL completos (`db-migration-governor`) y tablas de aprobación (`sec-perf-governor`).
- **Bóveda de Comandos (`--exec-digest`, `--restore`) y Compactación (`--shrink-doc`):** Guarda logs completos en disco mientras compacta archivos guía.
- **Compuerta de Auto-Actualización (24 h):** Incluye [`scripts/check_update.py`](scripts/check_update.py) con caché local y fallback offline silencioso.

---

## Estructura de Archivos

```text
token-economy-governor/
├── SKILL.md                      # Contrato canónico YAML y reglas bidireccionales unslop
├── README.md                     # Documentación principal en inglés
├── README.es.md                  # Espejo de documentación en español
├── scripts/
│   ├── check_update.py           # Compuerta de verificación de versión (24 h)
│   └── economy_engine.py         # Motor de topología DSM, CodeLedger, delegación y bóveda
├── assets/                       # Directorio de caché local y recursos runtime
└── references/
    └── REFERENCE.md              # Esquema topológico, protocolo de bóveda y perfiles
```

---

## Uso y Comandos CLI

```bash
# 0. Verificar actualizaciones de la skill
python3 skills/token-economy-governor/scripts/check_update.py --soft

# 1. Inicializar o sincronizar incrementalmente el mapa topológico
python3 skills/token-economy-governor/scripts/economy_engine.py --root . --ensure
python3 skills/token-economy-governor/scripts/economy_engine.py --root . --sync

# 2. Sincronizar CodeLedger, inspeccionar entrada y extraer un símbolo aislado
python3 skills/token-economy-governor/scripts/economy_engine.py --root . --codeledger-sync
python3 skills/token-economy-governor/scripts/economy_engine.py --root . --inspect-ledger src/app.py
python3 skills/token-economy-governor/scripts/economy_engine.py --root . --read-symbol src/app.py:verify_token

# 3. Consultar, registrar en cuarentena, delegar macro y obtener resumen unslop
python3 skills/token-economy-governor/scripts/economy_engine.py --root . --list-scripts
python3 skills/token-economy-governor/scripts/economy_engine.py --root . --register-script .agent/auto-scripts/batch_rename.py --desc "Renombrado en lote"
python3 skills/token-economy-governor/scripts/economy_engine.py --root . --delegate-script batch_rename.py --script-args "--dry-run"
python3 skills/token-economy-governor/scripts/economy_engine.py --root . --turn-summary

# 4. Compilar relevo por cuota/contexto y reanudar sesión verificando tree_sig
python3 skills/token-economy-governor/scripts/economy_engine.py --root . \
  --handoff --goal "Migrar middleware auth" --completed "Paso 1" --in-progress "Paso 2" --next "Verificar"
python3 skills/token-economy-governor/scripts/economy_engine.py --root . --resume
```

---

## Instalación

```bash
./scripts/install-skill.sh --skill token-economy-governor --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← Catálogo de Skills](../README.es.md) · [Raíz del Clúster](../../README.es.md) · [Contrato (`SKILL.md`)](SKILL.md)
