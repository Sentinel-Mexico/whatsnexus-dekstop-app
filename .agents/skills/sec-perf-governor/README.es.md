# Gobernador de Seguridad y Rendimiento (`sec-perf-governor`)

[![Version](https://img.shields.io/badge/version-1.1.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Category](https://img.shields.io/badge/Category-seguridad-0EA5E9?style=for-the-badge)](../README.es.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

Auditor determinista de seguridad, verificador adversarial de vulnerabilidades y gobernador de rendimiento en tiempo de ejecución (`v1.0.0`) con cobertura aditiva en `.agent/sec-perf-ledger.json` y compuerta humana previa a cualquier parche.

---

## Resumen

`sec-perf-governor` combina caza de vulnerabilidades por cobertura aditiva sobre 10 clases OWASP, CWE, AI/LLM y agotamiento de recursos con falsificación adversarial estricta. Reutiliza firmas SHA-256 (`node_sig`) para archivos sin cambios, suprime falsos positivos ya refutados mediante `rejected_fingerprints`, mantiene pistas sin dato completo en `needs_validation` sin inflar severidad y exige aprobación humana explícita antes de aplicar parches preservando la estética visual y UX.

---

## Capacidades Clave

- **Escaneo Aditivo Delta y Completo (`--scan --mode delta|full`):** Mapea fronteras de confianza (`HTTP_ENDPOINT`, `CLI_OR_ARGV_INPUT`, `WEBHOOK_OR_RPC`, `AI_LLM_BOUNDARY`, `FILE_OR_STORAGE_INGEST`) y analiza archivos modificados más dependientes a 1 salto en `.agent/topology-index.json`.
- **10 Clases de Seguridad y Rendimiento:** Detecta SQLi (`CWE-89`), inyección de comandos/código (`CWE-78/94`), XSS (`CWE-79`), deserialización insegura (`CWE-502`), sinks AI/LLM (`CWE-94`), secretos de alta entropía (`CWE-798`), CORS/TLS permisivos (`CWE-942`), Prototype Pollution (`CWE-1321`), I/O síncrono bloqueante, bucles N+1 (vía AST Python), timers frecuentes, ReDoS (`CWE-1333`) y consultas sin límite.
- **Veredictos Adversariales Tri-Estado (`--record-verdict`):** Distingue `confirmed` (con traza `source -> sink` y severidad), `needs_validation` (con `unresolved_fact` y severidad nula) o `rejected` (archivado por fingerprint).
- **Validador de Ledger y Reporte Neutral (`--validate-ledger`, `--export-report`):** Audita invariantes de `.agent/sec-perf-ledger.json` y exporta `.agent/SEC_PERF_REPORT.md`.
- **Preservación UX y Compuerta Humana:** Prohíbe modificar código durante las etapas de escaneo y protege tokens visuales y animaciones de `artisan-web-design` y `theme-style-governor`.
- **Compuerta de Auto-Actualización (24 h):** Incluye [`scripts/check_update.py`](scripts/check_update.py) con caché local y fallback offline silencioso.

---

## Estructura de Archivos

```text
sec-perf-governor/
├── SKILL.md                      # Contrato canónico YAML y compuerta humana
├── README.md                     # Documentación principal en inglés
├── README.es.md                  # Espejo de documentación en español
├── scripts/
│   ├── check_update.py           # Compuerta de verificación de versión (24 h)
│   └── sec_perf_engine.py        # Escáner aditivo, caza AST/regex y validador de ledger
├── assets/                       # Directorio de caché local y recursos runtime
└── references/
    └── REFERENCE.md              # Taxonomía de 10 clases y reglas de preservación UX
```

---

## Uso y Comandos CLI

```bash
# 0. Verificar actualizaciones de la skill (Etapa 0)
python3 skills/sec-perf-governor/scripts/check_update.py --soft

# 1. Ejecutar escaneo aditivo (modo delta para vibecoding o auditoría full)
python3 skills/sec-perf-governor/scripts/sec_perf_engine.py --root . --scan --mode delta
python3 skills/sec-perf-governor/scripts/sec_perf_engine.py --root . --scan --mode full

# 2. Registrar veredicto adversarial de un candidato detectado
python3 skills/sec-perf-governor/scripts/sec_perf_engine.py --root . \
  --record-verdict SEC-1 --verdict confirmed --severity HIGH --trace "input -> sink"

# 3. Validar integridad del ledger, consultar estado y exportar reporte Markdown
python3 skills/sec-perf-governor/scripts/sec_perf_engine.py --root . --validate-ledger
python3 skills/sec-perf-governor/scripts/sec_perf_engine.py --root . --status
python3 skills/sec-perf-governor/scripts/sec_perf_engine.py --root . --export-report
```

---

## Instalación

```bash
./scripts/install-skill.sh --skill sec-perf-governor --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← Catálogo de Skills](../README.es.md) · [Raíz del Clúster](../../README.es.md) · [Contrato (`SKILL.md`)](SKILL.md)
