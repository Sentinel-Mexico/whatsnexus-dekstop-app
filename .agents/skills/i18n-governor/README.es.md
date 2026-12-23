# Gobernador Universal de Internacionalización y Localización (`i18n-governor`)

[![Version](https://img.shields.io/badge/version-2.1.0-blue?style=for-the-badge)](SKILL.md)
[![Standard](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge)](https://agentskills.io)
[![Category](https://img.shields.io/badge/Category-localizacion-0EA5E9?style=for-the-badge)](../README.es.md)
[![License](https://img.shields.io/badge/License-MIT-green?style=for-the-badge)](../../LICENSE)

> 🌐 **Language / Idioma / Langue / Язык / 语言:** [English](README.md) | [Español](README.es.md) | [Français](README.fr.md) | [Русский](README.ru.md) | [中文](README.zh.md)

Gobernador universal de internacionalización (`i18n`) y localización (`v2.1.0`) con `--source-locale` libre, protección de `custom_brand_terms` desde `.agent/project-blueprint.json` y catálogo oficial de 51 idiomas bajo `/locale/`.

---

## Resumen

`i18n-governor` elimina textos quemados en componentes de interfaz, unifica directorios fragmentados (`locales/`, `i18n/`, `messages/`) dentro de `/locale/` (respetando aislamiento por workspace en monorepos), extrae diffs compactos de claves faltantes, prohíbe copiar textos sin traducir del idioma base, valida placeholders dinámicos `{var}` y exige paridad del 100% antes de concluir.

---

## Capacidades Clave

- **Idioma Maestro + Catálogo de 51 Idiomas:** Respaldado por [`assets/languages-51.json`](assets/languages-51.json) y persistido en `.agent/i18n-config.json`.
- **Normalización Estricta en `/locale/` (`--normalize-dirs`):** Migra carpetas heredadas hacia `/locale/` por dominio sin mezclar frontend, backend o api.
- **Escáner Zero-Hardcoding (`--scan-hardcoded`):** Detecta cadenas de texto quemadas en JSX/TSX/Vue/HTML/Python antes de traducir.
- **Diffs y Parches Optimizados (`--get-diff`, `--apply-patch`):** Extrae solo las claves faltantes e inyecta parches atómicos en los `.json` destino.
- **Compuerta de Paridad 100% (`--audit`):** Bloquea claves faltantes, fallbacks idénticos sin traducir y variables `{var}` rotas.
- **Compuerta de Auto-Actualización (24 h):** Incluye [`scripts/check_update.py`](scripts/check_update.py) con caché local y fallback offline.

---

## Estructura de Archivos

```text
i18n-governor/
├── SKILL.md                      # Contrato canónico YAML y los 5 pilares i18n
├── README.md                     # Documentación principal en inglés
├── README.es.md                  # Espejo de documentación en español
├── scripts/
│   ├── check_update.py           # Compuerta de verificación de versión (24 h)
│   └── i18n_manager.py           # Motor determinista de configuración, escaneo y auditoría
├── assets/
│   └── languages-51.json         # Catálogo oficial de 51 idiomas ISO
└── references/
    └── REFERENCE.md              # Referencia técnica y reglas de aislamiento en monorepos
```

---

## Uso y Comandos CLI

```bash
# 0. Verificar actualizaciones de la skill (Etapa 0)
python3 skills/i18n-governor/scripts/check_update.py

# 1. Configurar idioma principal y lista de idiomas destino
python3 skills/i18n-governor/scripts/i18n_manager.py --configure --primary es --targets "en,pt,fr,de"

# 2. Normalizar carpetas i18n heredadas hacia /locale/
python3 skills/i18n-governor/scripts/i18n_manager.py --normalize-dirs

# 3. Escanear código fuente buscando textos quemados
python3 skills/i18n-governor/scripts/i18n_manager.py --scan-hardcoded

# 4. Extraer claves faltantes y aplicar parche a un idioma destino
python3 skills/i18n-governor/scripts/i18n_manager.py --get-diff --env frontend --target en
python3 skills/i18n-governor/scripts/i18n_manager.py --apply-patch '{"nav.home":"Home"}' --env frontend --target en

# 5. Ejecutar auditoría obligatoria de paridad 100%
python3 skills/i18n-governor/scripts/i18n_manager.py --audit
```

---

## Instalación

```bash
./scripts/install-skill.sh --skill i18n-governor --providers universal,antigravity,claude-code --scope project --method symlink --force
```

---

[← Catálogo de Skills](../README.es.md) · [Raíz del Clúster](../../README.es.md) · [Contrato (`SKILL.md`)](SKILL.md)
