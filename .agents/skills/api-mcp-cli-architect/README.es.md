# Arquitecto de API, MCP y CLI (`api-mcp-cli-architect`)

[![Version](https://img.shields.io/badge/version-1.2.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Category](https://img.shields.io/badge/Category-arquitectura-0EA5E9?style=for-the-badge)](../README.es.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

Arquitecto hexagonal determinista y políglota (`--lang python|ts|js|go|rust`), generador seguro (`--scaffold-suite` / `--scaffold`), auditor de 21 reglas, enrutador de documentación `/llms.txt`/`.md` (`--reach-doc`) y descubridor de clientes MCP faltantes (`--check-mcp-reach`) (`v1.2.0`).

---

## Resumen

`api-mcp-cli-architect` evita endpoints inconsistentes, envenenamiento MCP, wrappers CLI inseguros y vectores de *Indirect Prompt Injection* al consultar documentación externa. Consume `.agent/backend-ledger.json`, centraliza guardias en `contracts.py` / `contracts.ts`, calcula el *Risk Score* (`0–100`) en `.agent/interface-ledger.json`, archiva documentación sanitizada en `.agent/recovery-vault/` y emite plantillas `.mcp.json` seguras ante capacidades faltantes.

---

## Capacidades Clave

- **Suite Hexagonal Unificada (`--scaffold-suite`):** Genera módulos coherentes (`contracts`, `api_router`, `mcp_server`, `cli_main`) en Python o TypeScript conectados a `.agent/backend-ledger.json`.
- **Escudo Simétrico API, MCP y CLI de 21 Reglas (`--audit`):** Valida auth, anti-SSRF, RFC 9457, pureza `stdio`, anti-AutoMalTool/RTL, `AML.T0086`, `CVE-2025-6514`, prohibición de `shell=True`, `build_sanitized_env()`, `--dry-run`, `--timeout` y `--json`.
- **Alcance Seguro de Docs Externos (`--reach-doc`):** Prioriza espejos `.md` y `/llms.txt` (con filtro SSRF y soporte `SENTINEL_ABCT_TOKEN` para `docs.bysentinel.dev`), neutraliza scripts/Unicode/prompt-injections y guarda el digest limpio en `.agent/recovery-vault/`.
- **Descubrimiento de Clientes MCP Faltantes (`--check-mcp-reach --intent`):** Inspecciona `.mcp.json` para capacidades (`browser-automation`, `live-docs`, `web-research`, `database`, `repository`, `observability`) y sugiere configuraciones seguras con versión fija.
- **Compuerta de Auto-Actualización (24 h):** Incluye [`scripts/check_update.py`](scripts/check_update.py) con caché local y fallback offline silencioso.

---

## Estructura de Archivos

```text
api-mcp-cli-architect/
├── SKILL.md                      # Contrato canónico YAML e invariantes de transporte
├── README.md                     # Documentación principal en inglés
├── README.es.md                  # Espejo de documentación en español
├── scripts/
│   ├── check_update.py           # Compuerta de verificación de versión (24 h)
│   └── interface_engine.py       # Generador hexagonal y auditor de seguridad (21 reglas)
├── assets/                       # Directorio de caché local y recursos runtime
└── references/
    └── REFERENCE.md              # Diagrama hexagonal y matriz de 21 reglas de seguridad
```

---

## Uso y Comandos CLI

```bash
# 0. Verificar actualizaciones de la skill (Etapa 0)
python3 skills/api-mcp-cli-architect/scripts/check_update.py --soft

# 1. Auditoría completa o delta de 21 reglas sobre API, MCP (.mcp.json + servidores) y CLI
python3 skills/api-mcp-cli-architect/scripts/interface_engine.py --root . --audit
python3 skills/api-mcp-cli-architect/scripts/interface_engine.py --root . --audit --mode delta
python3 skills/api-mcp-cli-architect/scripts/interface_engine.py --root . --status

# 2. Generar suite hexagonal unificada de 4 archivos (Python o TypeScript)
python3 skills/api-mcp-cli-architect/scripts/interface_engine.py --root . \
  --scaffold-suite python --name "core-gateway" --output-dir src/interfaces

# 3. Generar un adaptador individual endurecido
python3 skills/api-mcp-cli-architect/scripts/interface_engine.py --root . \
  --scaffold mcp-ts --name "billing-mcp" --output src/interfaces/mcp_server.ts

# 4. Consulta segura de docs externos y descubrimiento de clientes MCP faltantes
python3 skills/api-mcp-cli-architect/scripts/interface_engine.py --root . \
  --reach-doc "https://docs.bysentinel.dev"
python3 skills/api-mcp-cli-architect/scripts/interface_engine.py --root . \
  --check-mcp-reach --intent "browser-automation"
```

---

## Instalación

```bash
./scripts/install-skill.sh --skill api-mcp-cli-architect --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← Catálogo de Skills](../README.es.md) · [Raíz del Clúster](../../README.es.md) · [Contrato (`SKILL.md`)](SKILL.md)
