#!/usr/bin/env python3
"""
Sentinel Mexico · Artisan Web Design Engine (Deterministic CLI · v1.2.0)
Unifies optional Art Direction (--deal, --archetype custom, --brand-override), Contracts (--init-contracts),
Unified Sloplint + 19-Signals + Modern Web Scanner (--lint),
Modern Web Platform Guides (--guide), and hardened Zero-Dependency Native
16:9 (1920x1080) HTML Slide Decks + PPTX Converter (--scaffold-slides, --convert-pptx, --lint-slides).
Zero external dependencies (Python 3.10+ standard library only).
"""

from __future__ import annotations

import argparse
import datetime as dt
import html as html_lib
import json
import os
import re
import sys
import xml.etree.ElementTree as ET
import zipfile
from pathlib import Path
from typing import Any, Dict, List, Optional, Tuple

SCRIPT_DIR = Path(__file__).resolve().parent
SKILL_DIR = SCRIPT_DIR.parent
ASSETS_DIR = SKILL_DIR / "assets"
REFS_DIR = SKILL_DIR / "references"

ARCHETYPES_PATH = ASSETS_DIR / "archetypes.json"
MODERN_GUIDE_PATH = REFS_DIR / "modern-web-platform.md"

VALID_KINDS = ("software", "gaming", "tech", "product", "service", "place")
RESTRICTED_LIGHT_KINDS = {"place", "service", "product"}
RICH_EFFECT_KINDS = {"software", "gaming", "tech"}

SCAN_EXTENSIONS = {
    ".html", ".htm", ".css", ".js", ".ts", ".jsx", ".tsx", ".vue", ".svelte", ".astro"
}
IGNORE_DIRS = {
    ".git", "node_modules", "dist", "build", ".next", ".nuxt",
    ".svelte-kit", ".astro", "__pycache__", ".venv", "venv", ".artisan-design"
}

EFFECTS_POLICY: dict[str, dict[str, Any]] = {
    "software": {
        "webgl_allowed": True,
        "max_shaders": 1,
        "max_webgl_contexts": 4,
        "dark_mode_default_allowed": True,
        "requires_live_product_ui_in_html": True,
        "rule": "Permite hasta 1 escena/shader WebGL (máx. 4 contextos) y exige UI real del producto en HTML.",
    },
    "gaming": {
        "webgl_allowed": True,
        "max_shaders": 1,
        "max_webgl_contexts": 4,
        "dark_mode_default_allowed": True,
        "requires_live_product_ui_in_html": True,
        "rule": "Permite hasta 1 shader/escena interactiva (máx. 4 contextos) y exige frame/HUD interactivo real.",
    },
    "tech": {
        "webgl_allowed": True,
        "max_shaders": 1,
        "max_webgl_contexts": 4,
        "dark_mode_default_allowed": True,
        "requires_live_product_ui_in_html": True,
        "rule": "Permite hasta 1 escena/shader justificado (máx. 4 contextos) anclado a especificaciones reales.",
    },
    "product": {
        "webgl_allowed": False,
        "max_shaders": 0,
        "max_webgl_contexts": 0,
        "dark_mode_default_allowed": False,
        "requires_live_product_ui_in_html": False,
        "rule": "HOUSE-8: WebGL, shaders y dark-mode por defecto PROHIBIDOS. Priorizar fotografía y materialidad.",
    },
    "service": {
        "webgl_allowed": False,
        "max_shaders": 0,
        "max_webgl_contexts": 0,
        "dark_mode_default_allowed": False,
        "requires_live_product_ui_in_html": False,
        "rule": "HOUSE-8: WebGL, shaders y dark-mode por defecto PROHIBIDOS. Enfoque editorial y prueba real.",
    },
    "place": {
        "webgl_allowed": False,
        "max_shaders": 0,
        "max_webgl_contexts": 0,
        "dark_mode_default_allowed": False,
        "requires_live_product_ui_in_html": False,
        "rule": "HOUSE-8: WebGL, shaders y dark-mode por defecto PROHIBIDOS. Fotografía documental y datos reales.",
    },
}


def emit_json(payload: dict[str, Any], pretty: bool = False, exit_code: int = 0) -> None:
    """Imprime JSON compacto (o formateado con --pretty) y finaliza."""
    if pretty:
        print(json.dumps(payload, ensure_ascii=False, indent=2))
    else:
        print(json.dumps(payload, ensure_ascii=False, separators=(",", ":")))
    sys.exit(exit_code)


def load_archetypes() -> dict[str, Any]:
    with open(ARCHETYPES_PATH, "r", encoding="utf-8") as fh:
        return json.load(fh)


def load_build_log(project_dir: Path) -> list[dict[str, Any]]:
    log_path = project_dir / ".artisan-design" / "build-log.json"
    if not log_path.is_file():
        return []
    try:
        with open(log_path, "r", encoding="utf-8") as fh:
            data = json.load(fh)
        return data if isinstance(data, list) else data.get("history", [])
    except (OSError, json.JSONDecodeError):
        return []


def primary_font_name(font_stack: str) -> str:
    return font_stack.split(",")[0].strip().strip("'\"").lower()


def format_proposal(arch: dict[str, Any], kind: str) -> dict[str, Any]:
    return {
        "archetype_id": arch["archetype_id"],
        "name": arch["name"],
        "inspiration": arch["inspiration"],
        "palette_oklch": arch["palette_oklch"],
        "typography": arch["typography"],
        "hero_posture": arch["hero_posture"],
        "default_theme": "light" if kind in RESTRICTED_LIGHT_KINDS else arch["default_theme"],
        "surface_finish": arch["surface_finish"],
        "signature_detail": arch["signature_detail"],
        "allowed_effects": EFFECTS_POLICY[kind],
    }


def cmd_deal(args: argparse.Namespace) -> None:
    kind = args.kind
    mode = args.mode
    project_dir = Path(args.project_dir).resolve()

    catalog = load_archetypes()
    all_archetypes = catalog.get("archetypes", [])
    history = load_build_log(project_dir)[-3:]

    used_ids = {h.get("archetype_id", "") for h in history}
    used_postures = {h.get("hero_posture", "") for h in history}
    used_fonts = {primary_font_name(h.get("font_display", "")) for h in history if h.get("font_display")}

    compatible = [a for a in all_archetypes if kind in a.get("kinds", [])]
    if kind in RESTRICTED_LIGHT_KINDS:
        light_first = [a for a in compatible if a.get("default_theme") == "light"]
        if len(light_first) >= 3:
            compatible = light_first

    def score_candidate(item: dict[str, Any], chosen: list[dict[str, Any]]) -> tuple[int, int, int, int]:
        aid = item["archetype_id"]
        posture = item["hero_posture"]
        dfont = primary_font_name(item["typography"]["--font-display"])
        chosen_postures = {c["hero_posture"] for c in chosen}
        chosen_fonts = {primary_font_name(c["typography"]["--font-display"]) for c in chosen}

        p_not_recent_id = 1 if aid not in used_ids else 0
        p_not_recent_posture = 1 if posture not in used_postures else 0
        p_not_recent_font = 1 if dfont not in used_fonts else 0
        p_unique_in_set = (1 if posture not in chosen_postures else 0) + (1 if dfont not in chosen_fonts else 0)
        return (p_not_recent_id, p_unique_in_set, p_not_recent_posture, p_not_recent_font)

    pool = list(compatible)
    selected: list[dict[str, Any]] = []
    target_count = 1 if mode == "auto" else min(3, len(pool))

    while len(selected) < target_count and pool:
        pool.sort(key=lambda item: score_candidate(item, selected), reverse=True)
        selected.append(pool.pop(0))

    # Fallback si hubiese menos de 3 en el giro
    if len(selected) < target_count:
        rest = [a for a in all_archetypes if a["archetype_id"] not in {s["archetype_id"] for s in selected}]
        selected.extend(rest[: target_count - len(selected)])

    emit_json(
        {
            "status": "OK",
            "kind": kind,
            "mode": mode,
            "excluded_recent_archetypes": sorted(x for x in used_ids if x),
            "proposals": [format_proposal(a, kind) for a in selected],
        },
        pretty=args.pretty,
    )


def load_brand_override_context(start_dir: Path) -> Dict[str, Any]:
    """
    Checks .agent/project-blueprint.json and DESIGN.md upwards from `start_dir`
    to determine whether the user declared custom typography, palette, UI library,
    or `brand_override: true` (`--archetype custom`).
    """
    cur = start_dir if start_dir.is_dir() else start_dir.parent
    ctx: Dict[str, Any] = {"brand_override": False, "custom_fonts": [], "custom_palette": {}, "ui_library": ""}
    for _ in range(6):
        bp_path = cur / ".agent" / "project-blueprint.json"
        if bp_path.is_file():
            try:
                bp = json.loads(bp_path.read_text(encoding="utf-8", errors="ignore"))
                dpref = bp.get("design_preferences", {})
                if isinstance(dpref, dict):
                    if dpref.get("brand_override") or dpref.get("custom_fonts") or dpref.get("custom_palette"):
                        ctx["brand_override"] = True
                    ctx["custom_fonts"] = dpref.get("custom_fonts") or ctx["custom_fonts"]
                    ctx["custom_palette"] = dpref.get("custom_palette") or ctx["custom_palette"]
                tstack = bp.get("tech_stack", {})
                if isinstance(tstack, dict) and tstack.get("framework"):
                    ctx["ui_library"] = str(tstack.get("framework"))
            except Exception:
                pass
        design_md = cur / "DESIGN.md"
        if design_md.is_file():
            txt = design_md.read_text(encoding="utf-8", errors="ignore")
            if re.search(r"brand_override\s*:\s*true", txt, re.IGNORECASE) or re.search(r"Arquetipo[^:\n]*:\s*`?custom`?", txt, re.IGNORECASE):
                ctx["brand_override"] = True
        if cur.parent == cur:
            break
        cur = cur.parent
    return ctx


def cmd_init_contracts(args: argparse.Namespace) -> None:
    kind = args.kind
    archetype_id = args.archetype
    primary_action = args.primary_action.strip()
    project_dir = Path(args.project_dir).resolve()
    project_name = args.project_name.strip() if args.project_name else project_dir.name

    bp_ctx = load_brand_override_context(project_dir)
    is_custom = (archetype_id == "custom") or bool(getattr(args, "brand_override", False)) or bool(bp_ctx.get("brand_override"))

    if archetype_id == "custom":
        arch = {
            "archetype_id": "custom",
            "name": "Custom Brand & User Aesthetic",
            "inspiration": f"User-defined aesthetic ({getattr(args, 'ui_library', '') or bp_ctx.get('ui_library') or 'Custom UI'})",
            "default_theme": "light" if kind in RESTRICTED_LIGHT_KINDS else "dark",
            "hero_posture": "user-defined",
            "surface_finish": "user-defined",
            "signature_detail": "brand-identity",
            "palette_oklch": {
                "--surface-paper": "var(--surface-paper, oklch(0.985 0.006 250))",
                "--surface-elevated": "var(--surface-elevated, oklch(0.96 0.008 250))",
                "--ink-primary": "var(--ink-primary, oklch(0.18 0.02 250))",
                "--ink-muted": "var(--ink-muted, oklch(0.45 0.015 250))",
                "--accent-primary": "var(--accent-primary, oklch(0.55 0.18 250))",
                "--border-hairline": "var(--border-hairline, oklch(0.86 0.01 250))",
            },
            "typography": {
                "--font-display": getattr(args, "custom_fonts", "") or "Inter, system-ui, sans-serif",
                "--font-body": getattr(args, "custom_fonts", "") or "Inter, system-ui, sans-serif",
                "--font-mono": "JetBrains Mono, ui-monospace, monospace",
            },
        }
    else:
        catalog = load_archetypes()
        arch = next((a for a in catalog.get("archetypes", []) if a["archetype_id"] == archetype_id), None)
        if not arch:
            emit_json(
                {
                    "status": "ERROR",
                    "error": f"Arquetipo '{archetype_id}' no encontrado en assets/archetypes.json (usa 'custom' para identidad propia).",
                },
                pretty=args.pretty,
                exit_code=1,
            )
            return

    if getattr(args, "custom_palette", None):
        try:
            cp = json.loads(args.custom_palette)
            if isinstance(cp, dict):
                arch = dict(arch)
                arch["palette_oklch"] = {**arch["palette_oklch"], **cp}
        except Exception:
            pass

    policy = EFFECTS_POLICY[kind]
    theme_mode = "light" if kind in RESTRICTED_LIGHT_KINDS else arch["default_theme"]
    pal = arch["palette_oklch"]
    typo = arch["typography"]
    now_iso = dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d")
    ui_lib_note = getattr(args, "ui_library", None) or bp_ctx.get("ui_library") or "Flexible (CSS / Tailwind / MUI / Chakra / DaisyUI / Bootstrap)"
    override_flag = "true" if is_custom else "false"

    design_md = f"""# DESIGN.md — {project_name}

> Contrato visual generado por `artisan-web-design` ({now_iso}).

## 1. Identidad, Arquetipo y Postura de Hero
- **Giro (`--kind`)**: `{kind}`
- **Arquetipo**: `{arch["archetype_id"]}` ({arch["name"]})
- **brand_override**: `{override_flag}`
- **Librería UI / Stack elegido**: `{ui_lib_note}`
- **Inspiración material**: {arch["inspiration"]}
- **Tema por defecto**: `{theme_mode}`
- **Postura de Hero**: `{arch["hero_posture"]}`
- **Presupuesto de efectos (`HOUSE-8`)**: {policy["rule"]}

## 2. Sistema de Color (`OKLCH` + `light-dark()`)
- `color-scheme`: `light dark` (prohibido `#000` / `#fff` crudos; `chroma >= 0.005`).
- `--surface-paper`: `{pal["--surface-paper"]}`
- `--surface-elevated`: `{pal["--surface-elevated"]}`
- `--ink-primary`: `{pal["--ink-primary"]}`
- `--ink-muted`: `{pal["--ink-muted"]}`
- `--accent-primary`: `{pal["--accent-primary"]}`
- `--border-hairline`: `{pal["--border-hairline"]}`

## 3. Sistema Tipográfico
- `--font-display`: `{typo["--font-display"]}`
- `--font-body`: `{typo["--font-body"]}`
- `--font-mono`: `{typo["--font-mono"]}`
- Reglas: `text-wrap: balance` en `h1/h2/h3`; `text-wrap: pretty` en párrafos; prohibido enfatizar una sola palabra en cursiva/color dentro del titular (`GATE-38I`).

## 4. Geometría, Retícula y Ritmo Espacial
- 1 sección por pantalla (`1440x900`), Hero con `min-block-size: 100dvh` (`GATE-6A/34`).
- `html, body {{ overflow-x: clip; }}` y bordes izquierdo/derecho simétricos.
- Máximo `60–80` palabras de prosa corrida por ventana (`GATE-58`).

## 5. Superficies, Profundidad y Bordes
- Acabado material: {arch["surface_finish"]}
- Detalle distintivo: {arch["signature_detail"]}
- Prohibido anidar tarjetas (`.card` dentro de `.card`) o filas simétricas de 3 tarjetas con icono superior.

## 6. Componentes y APIs Nativas de Plataforma Web
- Modales/Drawers: `<dialog>` + Invoker Commands (`commandfor`/`command`).
- Popovers y Tooltips: `popover` / `popover="hint"` + CSS Anchor Positioning (`anchor-name`, `position-anchor`, `position-area`).
- Acordeones: `<details name="...">` + `::details-content` + `interpolate-size: allow-keywords`.
- Layouts modulares: `@container` + `subgrid`.
- Formularios: `field-sizing: content` y `:user-invalid`.

## 7. Movimiento, Transiciones y Presupuesto de Efectos
- Entradas y salidas discretas con `@starting-style` y `transition-behavior: allow-discrete`.
- Micro-interacciones: elevación de botón máx. `-2px`; escala de imagen máx. `1.02`.
- Respetar obligatoriamente `@media (prefers-reduced-motion: reduce)`.
- Prohibido `fade-in + translateY` repetido al hacer scroll en todas las secciones (`GATE-SCROLL-FADE`).

## 8. Rendimiento, LCP/INP y Accesibilidad
- Visual principal del Hero con `fetchpriority="high"`, `width` y `height` explícitos (sin `loading="lazy"`).
- Secciones bajo el pliegue con `content-visibility: auto`.
- Tareas largas con `scheduler.yield()`; foco con `:focus-visible` e `inert` en capas ocultas.

## 9. Cortafuegos Anti-Slop, 19 Señales y Sello Pre-Emisión
- Primer comentario obligatorio en CSS:
  `/* Artisan · pre-emit critique: P# H# E# S# R# V# · weakest: <letra>, <ajuste> */`
- Cero flechas en botones, cero puntitos (`·`), cero iconos `✨`, cero píldoras sobre el H1, cero puntos parpadeantes y cero léxico IA (`"silencioso"`, `"real/reales"`, `"sin esfuerzo"`).
"""

    product_md = f"""# PRODUCT.md — {project_name}

> Verdad verificada del producto y límites de copywriting ({now_iso}).

## 1. Identidad y Giro
- **Producto / Proyecto**: {project_name}
- **Giro (`--kind`)**: `{kind}`
- **Acción primaria (CTA)**: `{primary_action}`

## 2. Audiencia y Propuesta Real
- **Audiencia objetivo**: _[Completar con el perfil exacto del usuario o cliente]_
- **Problema concreto que resuelve**: _[Describir sin adjetivos vacíos ni clichés de IA]_

## 3. Hechos y Métricas Verificadas (Fuente Única de Verdad)
> Cualquier cifra publicada en la interfaz (`%`, conteos, latencias, precios, direcciones) debe estar documentada aquí. Si no aparece en esta tabla, está prohibido inventarla (`GATE-FAKE-STATS`).

| Dato / Métrica | Valor exacto | Fuente / Evidencia |
| :--- | :--- | :--- |
| _Ejemplo: Versión actual_ | _v1.0.0_ | _Repositorio oficial_ |

## 4. Reglas de Voz y Copywriting Anti-IA
- Prohibido usar: `"silencioso"`, `"silenciosamente"`, `"quietly"`, `"resultados reales"`, `"impacto real"`, `"para equipos reales"`, `"sin esfuerzo"`, `"effortless"`, `"seamlessly"`, `"revoluciona"`.
- Prohibido usar frases telegráficas de dos palabras separadas por punto (`"Piensa rápido. Construye mejor."`).
- Prohibido usar puntitos medios (`Rápido · Seguro · Escalable`) o flechas repetidas en botones.
"""

    project_dir.mkdir(parents=True, exist_ok=True)
    design_path = project_dir / "DESIGN.md"
    product_path = project_dir / "PRODUCT.md"
    design_path.write_text(design_md, encoding="utf-8")
    product_path.write_text(product_md, encoding="utf-8")

    state_dir = project_dir / ".artisan-design"
    state_dir.mkdir(parents=True, exist_ok=True)
    log_path = state_dir / "build-log.json"
    history = load_build_log(project_dir)
    history.append(
        {
            "timestamp": dt.datetime.now(dt.timezone.utc).isoformat(),
            "project": project_name,
            "kind": kind,
            "archetype_id": arch["archetype_id"],
            "hero_posture": arch["hero_posture"],
            "font_display": typo["--font-display"],
            "primary_action": primary_action,
        }
    )
    log_path.write_text(json.dumps(history[-20:], ensure_ascii=False, indent=2), encoding="utf-8")

    emit_json(
        {
            "status": "OK",
            "archetype_id": arch["archetype_id"],
            "kind": kind,
            "files_written": [str(design_path), str(product_path), str(log_path)],
        },
        pretty=args.pretty,
    )


def collect_target_files(target: Path) -> list[Path]:
    if target.is_file():
        return [target] if target.suffix.lower() in SCAN_EXTENSIONS else []
    files: list[Path] = []
    for root, dirs, filenames in os.walk(target):
        dirs[:] = [d for d in dirs if d not in IGNORE_DIRS and not d.startswith(".git")]
        for fn in sorted(filenames):
            p = Path(root) / fn
            if p.suffix.lower() in SCAN_EXTENSIONS:
                files.append(p)
    return files


def find_root_context(target: Path) -> tuple[str | None, str]:
    base = target.parent if target.is_file() else target
    inferred_kind: str | None = None
    product_text = ""

    for candidate in (base / "PRODUCT.md", base.parent / "PRODUCT.md"):
        if candidate.is_file():
            product_text = candidate.read_text(encoding="utf-8", errors="ignore")
            m = re.search(r"--kind[^`]*`([a-z]+)`", product_text)
            if m and m.group(1) in VALID_KINDS:
                inferred_kind = m.group(1)
            break

    if not inferred_kind:
        for candidate in (base / "DESIGN.md", base.parent / "DESIGN.md"):
            if candidate.is_file():
                txt = candidate.read_text(encoding="utf-8", errors="ignore")
                m = re.search(r"--kind[^`]*`([a-z]+)`", txt)
                if m and m.group(1) in VALID_KINDS:
                    inferred_kind = m.group(1)
                break

    return inferred_kind, product_text


def line_at(text: str, pos: int) -> int:
    return text.count("\n", 0, pos) + 1


def strip_css_blocks_for_root(css_text: str) -> str:
    return re.sub(r":root\s*\{[^}]*\}", "", css_text, flags=re.DOTALL)


def extract_waivers(all_texts: list[tuple[str, str]]) -> dict[str, list[dict[str, str]]]:
    waivers: dict[str, list[dict[str, str]]] = {}
    pattern = re.compile(
        r"/\*\s*Artisan\s*[·•]\s*waive\s+([A-Z0-9/_-]+)\s*[·•]\s*([^·*]+?)\s*[·•]\s*([^*]+?)\s*\*/",
        re.IGNORECASE,
    )
    for rel, content in all_texts:
        for m in pattern.finditer(content):
            gate_id = m.group(1).strip().upper()
            waivers.setdefault(gate_id, []).append(
                {
                    "file": rel,
                    "line": str(line_at(content, m.start())),
                    "evidence": m.group(2).strip(),
                    "reason": m.group(3).strip(),
                }
            )
    return waivers


def add_finding(
    bucket: list[dict[str, Any]],
    gate: str,
    signal: str,
    rel_file: str,
    line: int,
    detail: str,
) -> None:
    bucket.append(
        {
            "gate": gate,
            "signal": signal,
            "file": rel_file,
            "line": line,
            "detail": detail,
        }
    )


def cmd_lint(args: argparse.Namespace) -> None:
    target = Path(args.target).resolve()
    if not target.exists():
        emit_json({"status": "ERROR", "error": f"Ruta no encontrada: {target}"}, pretty=args.pretty, exit_code=1)
        return

    files = collect_target_files(target)
    if not files:
        emit_json(
            {
                "status": "ERROR",
                "error": "No se encontraron archivos web (.html, .css, .js, .ts, .jsx, .tsx, .vue, .svelte, .astro).",
            },
            pretty=args.pretty,
            exit_code=1,
        )
        return

    inferred_kind, product_text = find_root_context(target)
    kind = args.kind or inferred_kind
    base_dir = target.parent if target.is_file() else target
    override_ctx = load_brand_override_context(base_dir)
    brand_override = bool(getattr(args, "brand_override", False)) or bool(override_ctx.get("brand_override"))

    loaded: list[tuple[Path, str, str]] = []
    for fpath in files:
        try:
            rel = str(fpath.relative_to(base_dir))
        except ValueError:
            rel = fpath.name
        content = fpath.read_text(encoding="utf-8", errors="ignore")
        loaded.append((fpath, rel, content))

    waivers = extract_waivers([(rel, txt) for _, rel, txt in loaded])

    floor_fails: list[dict[str, Any]] = []
    reflex_raw: list[dict[str, Any]] = []
    modern_issues: list[dict[str, Any]] = []

    has_css_or_style = False
    has_valid_stamp = False

    # Contadores agregados entre archivos
    btn_arrow_hits: list[tuple[str, int, str]] = []
    eyebrow_hits: list[tuple[str, int, str]] = []

    for fpath, rel, content in loaded:
        ext = fpath.suffix.lower()
        is_css = ext == ".css"
        is_markup = ext in {".html", ".htm", ".jsx", ".tsx", ".vue", ".svelte", ".astro"}
        is_js = ext in {".js", ".ts", ".jsx", ".tsx"}

        if is_css or "<style" in content:
            has_css_or_style = True

        # --- Sello Pre-Emisión P-H-E-S-R-V ---
        stamp_m = re.search(
            r"/\*\s*Artisan\s*[·•]\s*pre-emit critique:\s*P([1-5])\s+H([1-5])\s+E([1-5])\s+S([1-5])\s+R([1-5])\s+V([1-5])\s*[·•]\s*weakest:\s*([^*]+?)\s*\*/",
            content,
            re.IGNORECASE,
        )
        if stamp_m:
            scores = [int(stamp_m.group(i)) for i in range(1, 7)]
            if all(s >= 3 for s in scores):
                has_valid_stamp = True
            else:
                add_finding(
                    floor_fails,
                    "STAMP-MISSING",
                    "Pre-Emit Critique",
                    rel,
                    line_at(content, stamp_m.start()),
                    f"Sello P-H-E-S-R-V tiene puntuación < 3: {scores}.",
                )

        # --- Señal 1: Flechas en múltiples botones ---
        for m in re.finditer(
            r"<(?:button|a)\b[^>]*(?:class=[\"'][^\"']*(?:btn|cta|button)[^\"']*[\"'][^>]*|)>.*?</(?:button|a)>",
            content,
            re.IGNORECASE | re.DOTALL,
        ):
            block = m.group(0)
            if "<button" not in block.lower() and not re.search(r"class=[\"'][^\"']*(?:btn|cta|button)", block, re.IGNORECASE):
                continue
            if re.search(r"(?:→|->|&rarr;|&#8594;|arrow-right)", block, re.IGNORECASE):
                btn_arrow_hits.append((rel, line_at(content, m.start()), block[:80].replace("\n", " ")))

        for m in re.finditer(r"::after\s*\{[^}]*content:\s*[\"'][^\"']*(?:\\2192|→|->)[^\"']*[\"']", content, re.IGNORECASE):
            btn_arrow_hits.append((rel, line_at(content, m.start()), "CSS ::after arrow"))

        # --- Señal 2: Puntitos medios entre palabras ---
        for m in re.finditer(
            r"\b[A-Za-zÁÉÍÓÚÜÑáéíóúüñ0-9]{2,}\s*[·•]\s*[A-Za-zÁÉÍÓÚÜÑáéíóúüñ0-9]{2,}\s*[·•]\s*[A-Za-zÁÉÍÓÚÜÑáéíóúüñ0-9]{2,}",
            content,
        ):
            snippet = m.group(0)
            if "Artisan" in snippet:
                continue
            add_finding(floor_fails, "GATE-COPY-MIDDOTS", "Señal 2", rel, line_at(content, m.start()), f"Lista con puntitos medios: '{snippet}'.")

        # --- Señal 3: Abuso de eyebrows / antetítulos ---
        for m in re.finditer(r"class=[\"'][^\"']*eyebrow[^\"']*[\"']", content, re.IGNORECASE):
            eyebrow_hits.append((rel, line_at(content, m.start()), "class eyebrow"))
        for m in re.finditer(r"\.(?:eyebrow|kicker|overline|section-tag)\s*\{[^}]*text-transform:\s*uppercase", content, re.IGNORECASE | re.DOTALL):
            eyebrow_hits.append((rel, line_at(content, m.start()), "CSS uppercase eyebrow"))
        for m in re.finditer(r"<(?:span|p|div)[^>]*>\s*[^<]{2,40}\s*</(?:span|p|div)>\s*<h[23]\b", content, re.IGNORECASE):
            if re.search(r"uppercase|tracking-", m.group(0), re.IGNORECASE):
                eyebrow_hits.append((rel, line_at(content, m.start()), "etiqueta uppercase sobre h2/h3"))

        # --- Señal 5: Una palabra en cursiva/color dentro de h1/h2 ---
        for m in re.finditer(r"<h[12]\b[^>]*>(.*?)</h[12]>", content, re.IGNORECASE | re.DOTALL):
            inner = m.group(1)
            for tag_m in re.finditer(r"<(em|i|span)\b([^>]*)>([^<]+)</\1>", inner, re.IGNORECASE):
                word_txt = tag_m.group(3).strip()
                attrs = tag_m.group(2)
                if len(word_txt.split()) <= 2 and (
                    tag_m.group(1).lower() in {"em", "i"} or re.search(r"color|gradient|accent|italic", attrs, re.IGNORECASE)
                ):
                    add_finding(
                        floor_fails,
                        "GATE-38I",
                        "Señal 5",
                        rel,
                        line_at(content, m.start()),
                        f"Énfasis aislado en titular (<{tag_m.group(1)}>{word_txt}</{tag_m.group(1)}>).",
                    )

        # --- Señal 6: Iconos de destellos / sparkles ---
        for m in re.finditer(r"(✨|\bsparkle(?:s)?\b|\bmagic-wand\b|\bai-stars\b)", content, re.IGNORECASE):
            add_finding(floor_fails, "GATE-ICON-SPARKLE", "Señal 6", rel, line_at(content, m.start()), f"Icono/emoji destello prohibido: '{m.group(1)}'.")

        # --- Señal 7: Tarjeta dentro de tarjeta ---
        if is_markup:
            for m in re.finditer(r"<([a-zA-Z0-9-]+)\b[^>]*class=[\"'][^\"']*\bcard\b[^\"']*[\"'][^>]*>", content, re.IGNORECASE):
                tail = content[m.end() : m.end() + 1200]
                close_tag = f"</{m.group(1)}>"
                end_idx = tail.lower().find(close_tag.lower())
                scope = tail[:end_idx] if end_idx != -1 else tail[:600]
                if re.search(r"class=[\"'][^\"']*\bcard\b", scope, re.IGNORECASE):
                    add_finding(floor_fails, "GATE-4", "Señal 7", rel, line_at(content, m.start()), "Contenedor .card anidado dentro de otro .card.")

        # --- Señal 8 y 16: Léxico de IA silencioso/real ---
        cliche_rx = re.compile(
            r"\b(silencioso|silenciosamente|quietly|resultados reales|impacto real|para equipos reales|real results|real impact|sin esfuerzo|effortless|seamlessly|revoluciona)\b",
            re.IGNORECASE,
        )
        for m in cliche_rx.finditer(content):
            add_finding(floor_fails, "GATE-COPY-CLICHE", "Señal 8/16", rel, line_at(content, m.start()), f"Cliché léxico de IA detectado: '{m.group(1)}'.")

        # --- Señal 10: Puntos verdes parpadeando ---
        for m in re.finditer(
            r"(?:animate-ping|animate-pulse|status-dot)[^<\n]{0,180}(?:Disponible ahora|Available now|Sistemas operativos|All systems operational)"
            r"|(?:Disponible ahora|Available now|Sistemas operativos)[^<\n]{0,180}(?:animate-ping|animate-pulse|status-dot)",
            content,
            re.IGNORECASE,
        ):
            add_finding(floor_fails, "GATE-BLINK-DOT", "Señal 10", rel, line_at(content, m.start()), "Badge con punto parpadeante y texto de estado cliché.")

        # --- Señal 11: Resplandores borrosos tras Hero y gradientes púrpura-azul ---
        for m in re.finditer(r"filter:\s*blur\(\s*(\d+)px\s*\)", content, re.IGNORECASE):
            if int(m.group(1)) >= 40:
                add_finding(floor_fails, "GATE-29/2A", "Señal 11", rel, line_at(content, m.start()), f"Resplandor borroso excesivo: filter: blur({m.group(1)}px).")
        for m in re.finditer(r"(?:radial|linear)-gradient\([^)]*(?:#8b5cf6|#a855f7|#6366f1|purple|violet)[^)]*(?:#3b82f6|#06b6d4|blue|pink)", content, re.IGNORECASE):
            add_finding(floor_fails, "GATE-29/2A", "Señal 11", rel, line_at(content, m.start()), "Gradiente púrpura-azul/rosa típico de IA detectado.")

        # --- Señal 13: Bordes izquierdos gruesos de color ---
        for m in re.finditer(r"(?:border-left|border-inline-start)\s*:\s*(\d+)px\s+solid", content, re.IGNORECASE):
            if int(m.group(1)) >= 3:
                add_finding(floor_fails, "GATE-3B", "Señal 13", rel, line_at(content, m.start()), f"Borde izquierdo grueso ({m.group(1)}px solid) en tarjeta/callout.")
        for m in re.finditer(r"\bborder-l-(?:4|8)\b", content):
            add_finding(floor_fails, "GATE-3B", "Señal 13", rel, line_at(content, m.start()), f"Clase utilitaria de borde izquierdo grueso '{m.group(0)}'.")

        # --- Señal 14: Fila simétrica de 3 tarjetas con icono arriba ---
        if is_markup:
            for m in re.finditer(r"<(?:section|div)\b[^>]*class=[\"'][^\"']*(?:grid|features|cards)[^\"']*[\"'][^>]*>(.*?)</(?:section|div)>", content, re.IGNORECASE | re.DOTALL):
                inner = m.group(1)
                card_count = len(re.findall(r"class=[\"'][^\"']*\bcard\b", inner, re.IGNORECASE))
                icon_count = len(re.findall(r"(?:<svg\b|class=[\"'][^\"']*\bicon)", inner, re.IGNORECASE))
                if card_count == 3 and icon_count >= 3:
                    add_finding(floor_fails, "GATE-3A", "Señal 14", rel, line_at(content, m.start()), "Fila simétrica de 3 tarjetas con icono superior.")

        # --- Señal 15: Píldoras encima del H1 ---
        if is_markup:
            for m in re.finditer(r"<(?:span|div|a|p)\b[^>]*>[^<]{0,60}\b(?:Nuevo|v\d+\.\d+|Ya disponible|Beta|New)\b[^<]{0,60}</(?:span|div|a|p)>\s*<h1\b", content, re.IGNORECASE | re.DOTALL):
                add_finding(floor_fails, "GATE-HERO-PILL", "Señal 15", rel, line_at(content, m.start()), "Píldora/badge promocional encima del <h1>.")

        # --- Señal 17: Estadísticas inventadas sin fuente en PRODUCT.md ---
        for m in re.finditer(r"(\+\d{2,4}%|\b\d+k\+|\b99\.9%\s*uptime|\b10x\b)", content, re.IGNORECASE):
            token = m.group(1)
            if not product_text or token not in product_text:
                add_finding(floor_fails, "GATE-FAKE-STATS", "Señal 17", rel, line_at(content, m.start()), f"Métrica genérica '{token}' no declarada en PRODUCT.md.")

        # --- Señal 18: Frases telegráficas de dos palabras ---
        for m in re.finditer(r"<(?:h[123]|p)\b[^>]*>\s*([A-ZÁÉÍÓÚÜÑ][a-záéíóúüñ]{2,}\s+[a-záéíóúüñ]{2,}\.\s+[A-ZÁÉÍÓÚÜÑ][a-záéíóúüñ]{2,}\s+[a-záéíóúüñ]{2,}\.?)\s*</(?:h[123]|p)>", content):
            add_finding(floor_fails, "GATE-TWO-WORD-SLOGAN", "Señal 18", rel, line_at(content, m.start()), f"Eslogan telegráfico de dos palabras: '{m.group(1)}'.")

        # --- Señal 19: Fundidos genéricos al hacer scroll ---
        for m in re.finditer(r"(?:data-aos=|aos\.init|\bfade-in-section\b|\breveal-on-scroll\b)", content, re.IGNORECASE):
            add_finding(floor_fails, "GATE-SCROLL-FADE", "Señal 19", rel, line_at(content, m.start()), f"Patrón genérico de fundido al scroll: '{m.group(0)}'.")

        # --- GATE-7A: Colores absolutos crudos fuera de :root ---
        if not brand_override:
            cleaned_root = strip_css_blocks_for_root(content) if is_css else content
            for m in re.finditer(r"(?:color|background(?:-color)?|border(?:-color)?|fill|stroke)\s*:\s*(#000(?:000)?\b|#fff(?:fff)?\b|\bblack\b|\bwhite\b)", cleaned_root, re.IGNORECASE):
                add_finding(floor_fails, "GATE-7A", "Raw Absolutes", rel, line_at(cleaned_root, m.start()), f"Color absoluto crudo '{m.group(1)}' fuera de :root.")

        # --- GATE-6A/34: 100vh / 100vw sin overflow-x: clip ---
        for m in re.finditer(r"\b100vh\b", content, re.IGNORECASE):
            add_finding(floor_fails, "GATE-6A/34", "Viewport Trap", rel, line_at(content, m.start()), "Uso de 100vh; usar 100dvh o 100svh.")
        if re.search(r"\b100vw\b", content, re.IGNORECASE) and "overflow-x: clip" not in content:
            m = re.search(r"\b100vw\b", content, re.IGNORECASE)
            add_finding(floor_fails, "GATE-6A/34", "Overflow Trap", rel, line_at(content, m.start()), "Uso de 100vw sin overflow-x: clip en html, body.")

        # --- GATE-58: Presupuesto de palabras por sección/Hero ---
        if is_markup and not brand_override:
            for m in re.finditer(r"<section\b[^>]*>(.*?)</section>", content, re.IGNORECASE | re.DOTALL):
                text_only = re.sub(r"<[^>]+>", " ", m.group(1))
                words = [w for w in text_only.split() if len(w) > 1]
                if len(words) > 95:
                    add_finding(floor_fails, "GATE-58", "Word Budget", rel, line_at(content, m.start()), f"Sección con {len(words)} palabras (máximo recomendado ~80).")

        # --- HOUSE-1: Sin <figcaption> ---
        for m in re.finditer(r"<figcaption\b", content, re.IGNORECASE):
            add_finding(floor_fails, "HOUSE-1", "House Rule 1", rel, line_at(content, m.start()), "Uso prohibido de <figcaption>; mover créditos al footer.")

        # --- HOUSE-8: Shaders/WebGL/Dark mode en place/service/product ---
        if kind in RESTRICTED_LIGHT_KINDS and not brand_override:
            for m in re.finditer(r"(getContext\(['\"]webgl|THREE\.WebGLRenderer|<canvas\b[^>]*shader|glsl|color-scheme:\s*dark\b)", content, re.IGNORECASE):
                add_finding(floor_fails, "HOUSE-8", "House Rule 8", rel, line_at(content, m.start()), f"Efecto/tema restringido en giro '{kind}': '{m.group(1)}'.")

        # === B. COMPUERTAS REFLEX (Omitidas en modo brand_override para libertad tipográfica/paleta; si no, aceptan Waiver) ===
        if not brand_override:
            # GATE-1/1B (Señal 12): Fuentes quemadas
            for m in re.finditer(
                r"(?:--font-display|h1[^}]*font-family|h2[^}]*font-family)[^;:\n]*:\s*[^;\n]*\b(Instrument Serif|Inter|Roboto|Open Sans|Poppins|Lato|Playfair Display|system-ui)\b",
                content,
                re.IGNORECASE,
            ):
                add_finding(reflex_raw, "GATE-1/1B", "Señal 12", rel, line_at(content, m.start()), f"Fuente Display quemada por IA: '{m.group(1)}'.")

            # GATE-65 (Señal 4): Fondo crema por defecto
            for m in re.finditer(r"(?:#f5f0e[0-9a-f]|#faf6ee|#fdfbf7|#f7f3e9|oklch\(\s*0\.9[0-9]\s+0\.0[1-5]\s+(?:5[5-9]|[6-9]\d|10[0-5])\s*\))", content, re.IGNORECASE):
                add_finding(reflex_raw, "GATE-65", "Señal 4", rel, line_at(content, m.start()), f"Fondo crema/beige por defecto sospechoso: '{m.group(0)}'.")

            # GATE-NUMBERED-STEPS (Señal 9): 01, 02, 03 con verbos genéricos
            if re.search(r"\b01\b", content) and re.search(r"\b02\b", content) and re.search(r"\b03\b", content):
                if re.search(r"\b(Conecta|Automatiza|Escala|Connect|Automate|Scale)\b", content, re.IGNORECASE):
                    m = re.search(r"\b01\b", content)
                    add_finding(reflex_raw, "GATE-NUMBERED-STEPS", "Señal 9", rel, line_at(content, m.start()), "Secuencia cliché 01/02/03 con verbos genéricos.")

            # GATE-64: Mono as Costume
            for m in re.finditer(r"(?:nav|header|button|\.nav|\.menu|\.badge)[^}]*font-family:\s*[^;]*(?:--font-mono|monospace)", content, re.IGNORECASE | re.DOTALL):
                add_finding(reflex_raw, "GATE-64", "Mono as Costume", rel, line_at(content, m.start()), "Fuente monospace usada en navegación o botones no técnicos.")

            # GATE-74: Stock Framework Swatch
            for m in re.finditer(r"\b(?:bg|text|border)-(?:indigo|violet|purple|slate|amber)-(?:50|100|500|600|700|800|900)\b", content):
                add_finding(reflex_raw, "GATE-74", "Stock Swatch", rel, line_at(content, m.start()), f"Color stock de framework '{m.group(0)}' sin variable semántica OKLCH.")

        # === C. COMPUERTAS MODERN-WEB (legacy-scan) ===
        for m in re.finditer(r"class=[\"'][^\"']*\b(?:modal-backdrop|modal-overlay|custom-modal|drawer-overlay)\b", content, re.IGNORECASE):
            add_finding(modern_issues, "MWG-MODAL-LEGACY", "Modern Web", rel, line_at(content, m.start()), "Modal/drawer con <div> manual en lugar de <dialog> nativo o popover.")

        for m in re.finditer(r"class=[\"'][^\"']*\b(?:accordion-item|accordion-header|accordion-panel)\b", content, re.IGNORECASE):
            if "<details" not in content:
                add_finding(modern_issues, "MWG-ACCORDION-LEGACY", "Modern Web", rel, line_at(content, m.start()), "Acordeón manual en lugar de <details name='...'> + ::details-content.")

        if is_js and re.search(r"getBoundingClientRect\s*\(", content) and re.search(r"tooltip|popover|dropdown", content, re.IGNORECASE):
            m = re.search(r"getBoundingClientRect\s*\(", content)
            add_finding(modern_issues, "MWG-TOOLTIP-ANCHOR", "Modern Web", rel, line_at(content, m.start()), "Posicionamiento JS de tooltip/popover; usar CSS Anchor Positioning + popover='hint'.")

        if is_js and re.search(r"setTimeout\s*\([^)]*(?:display|opacity|close|hide)", content, re.IGNORECASE):
            m = re.search(r"setTimeout\s*\(", content)
            add_finding(modern_issues, "MWG-DISCRETE-ANIM", "Modern Web", rel, line_at(content, m.start()), "Timeout JS para animar entrada/salida; usar @starting-style + transition-behavior: allow-discrete.")

        if is_js and re.search(r"addEventListener\(\s*['\"]scroll['\"]", content):
            m = re.search(r"addEventListener\(\s*['\"]scroll['\"]", content)
            add_finding(modern_issues, "MWG-SCROLL-JS", "Modern Web", rel, line_at(content, m.start()), "Listener JS de scroll; usar animation-timeline: scroll()/view().")

        if is_js and re.search(r"scrollHeight", content) and "<textarea" in content:
            m = re.search(r"scrollHeight", content)
            add_finding(modern_issues, "MWG-FORM-UX", "Modern Web", rel, line_at(content, m.start()), "Auto-resize JS en textarea; usar CSS field-sizing: content.")
        for m in re.finditer(r":invalid\b(?!-)", content):
            if ":user-invalid" not in content:
                add_finding(modern_issues, "MWG-FORM-UX", "Modern Web", rel, line_at(content, m.start()), "Uso de :invalid en lugar de :user-invalid.")

        if is_js and re.search(r"\bResizeObserver\b", content):
            m = re.search(r"\bResizeObserver\b", content)
            add_finding(modern_issues, "MWG-LAYOUT-QUERY", "Modern Web", rel, line_at(content, m.start()), "Uso de ResizeObserver para layout; preferir @container y subgrid.")

        if is_markup and re.search(r"<(?:section|div)[^>]*class=[\"'][^\"']*hero[^\"']*[\"'][^>]*>.*?<img\b[^>]*>", content, re.IGNORECASE | re.DOTALL):
            hm = re.search(r"<(?:section|div)[^>]*class=[\"'][^\"']*hero[^\"']*[\"'][^>]*>.*?(<img\b[^>]*>)", content, re.IGNORECASE | re.DOTALL)
            img_tag = hm.group(1)
            if "fetchpriority" not in img_tag.lower() or "loading=\"lazy\"" in img_tag.lower() or "loading='lazy'" in img_tag.lower():
                add_finding(modern_issues, "MWG-LCP-PERF", "Modern Web", rel, line_at(content, hm.start(1)), "Imagen Hero sin fetchpriority='high' o marcada con loading='lazy'.")

        if is_css:
            if ":focus" in content and ":focus-visible" not in content:
                m = re.search(r":focus\b", content)
                add_finding(modern_issues, "MWG-A11Y-FOCUS", "Modern Web", rel, line_at(content, m.start()), "Falta :focus-visible.")
            if ("transition" in content or "animation" in content) and "prefers-reduced-motion" not in content:
                add_finding(modern_issues, "MWG-A11Y-FOCUS", "Modern Web", rel, 1, "Falta @media (prefers-reduced-motion: reduce).")

    # Evaluación agregada de señales múltiples
    if len(btn_arrow_hits) >= 2:
        for rel, ln, sn in btn_arrow_hits:
            add_finding(floor_fails, "GATE-BTN-ARROWS", "Señal 1", rel, ln, f"Flecha en botón: {sn}")

    if len(eyebrow_hits) >= 2:
        for rel, ln, sn in eyebrow_hits:
            add_finding(floor_fails, "GATE-54/67", "Señal 3", rel, ln, f"Abuso de antetítulos/eyebrows: {sn}")

    if has_css_or_style and not has_valid_stamp and not brand_override:
        add_finding(floor_fails, "STAMP-MISSING", "Pre-Emit Critique", loaded[0][1], 1, "Falta sello /* Artisan · pre-emit critique: P# H# E# S# R# V# · weakest: ... */ con notas >= 3.")

    # Separar REFLEX contestados con Waiver vs no contestados
    reflex_unanswered: list[dict[str, Any]] = []
    reflex_waived: list[dict[str, Any]] = []
    for item in reflex_raw:
        gid = item["gate"]
        if gid in waivers:
            item_copy = dict(item)
            item_copy["waiver"] = waivers[gid][0]
            reflex_waived.append(item_copy)
        else:
            reflex_unanswered.append(item)

    status = "FAIL" if (floor_fails or reflex_unanswered or modern_issues) else "PASS"
    exit_code = 0 if status == "PASS" else 1

    emit_json(
        {
            "status": status,
            "kind": kind or "unspecified",
            "brand_override_active": brand_override,
            "files_scanned": len(loaded),
            "summary": {
                "floor_fails": len(floor_fails),
                "reflex_unanswered": len(reflex_unanswered),
                "reflex_waived": len(reflex_waived),
                "modern_web_issues": len(modern_issues),
            },
            "floor_fails": floor_fails,
            "reflex_unanswered": reflex_unanswered,
            "reflex_waived": reflex_waived,
            "modern_web_issues": modern_issues,
        },
        pretty=args.pretty,
        exit_code=exit_code,
    )


def cmd_guide(args: argparse.Namespace) -> None:
    topic = args.guide.strip().lower()
    if not MODERN_GUIDE_PATH.is_file():
        emit_json({"status": "ERROR", "error": "No se encontró references/modern-web-platform.md"}, pretty=args.pretty, exit_code=1)
        return

    content = MODERN_GUIDE_PATH.read_text(encoding="utf-8")
    available = re.findall(r"<!--\s*GUIDE:([a-z0-9-]+)\s*-->", content)

    if topic == "list":
        emit_json({"status": "OK", "available_guides": available}, pretty=args.pretty)
        return

    pattern = re.compile(
        rf"<!--\s*GUIDE:{re.escape(topic)}\s*-->(.*?)<!--\s*END-GUIDE:{re.escape(topic)}\s*-->",
        re.DOTALL,
    )
    match = pattern.search(content)
    if not match:
        emit_json(
            {
                "status": "ERROR",
                "error": f"Guía '{topic}' no encontrada.",
                "available_guides": available,
            },
            pretty=args.pretty,
            exit_code=1,
        )
        return

    emit_json(
        {
            "status": "OK",
            "guide": topic,
            "source": "references/modern-web-platform.md",
            "content": match.group(1).strip(),
        },
        pretty=args.pretty,
    )


SLIDE_MAX_WORDS_RECOMMENDED = 80
SLIDE_HARD_WORDS_LIMIT = 115


MAX_PPTX_UNCOMPRESSED_BYTES = 30 * 1024 * 1024  # 30 MB Zip-Bomb defense ceiling


def extract_pptx_slides_stdlib(pptx_path: Path, media_out_dir: Optional[Path] = None) -> Dict[str, Any]:
    """
    Zero-dependency PowerPoint (.pptx) parser using Python's built-in `zipfile` and `xml.etree.ElementTree`.
    Enforces Zip-Bomb (<= 30 MB total uncompressed) and Zip-Slip path confinement defenses.
    Extracts slide titles, bullet paragraphs, speaker notes, and embedded media images.
    """
    if not pptx_path.exists() or not zipfile.is_zipfile(pptx_path):
        return {"status": "error", "detail": f"Invalid or missing .pptx archive: {pptx_path}"}

    slides_data: List[Dict[str, Any]] = []
    extracted_media: List[str] = []

    with zipfile.ZipFile(pptx_path, "r") as zf:
        infos = zf.infolist()
        total_uncompressed = sum(max(0, info.file_size) for info in infos)
        if total_uncompressed > MAX_PPTX_UNCOMPRESSED_BYTES:
            return {
                "status": "error",
                "code": "ZIP_BOMB_BLOCKED",
                "detail": (
                    f"Blocked .pptx extraction: total uncompressed size ({total_uncompressed} bytes) "
                    f"exceeds 30 MB ({MAX_PPTX_UNCOMPRESSED_BYTES} bytes) safety ceiling."
                ),
            }

        namelist = [info.filename for info in infos]

        if media_out_dir:
            base_media_dir = media_out_dir.resolve()
            media_files = [n for n in namelist if n.startswith("ppt/media/") and not n.endswith("/")]
            if media_files:
                base_media_dir.mkdir(parents=True, exist_ok=True)
                for mf in media_files:
                    # Zip-Slip guard: prevent directory traversal via malicious entry names
                    if ".." in Path(mf).parts or Path(mf).is_absolute():
                        return {
                            "status": "error",
                            "code": "ZIP_SLIP_BLOCKED",
                            "detail": f"Blocked unsafe media entry path traversal in .pptx: '{mf}'",
                        }
                    fname = Path(mf).name
                    if not fname or fname in (".", ".."):
                        continue
                    dest = (base_media_dir / fname).resolve()
                    try:
                        dest.relative_to(base_media_dir)
                    except ValueError:
                        return {
                            "status": "error",
                            "code": "ZIP_SLIP_BLOCKED",
                            "detail": f"Blocked Zip-Slip target escaping media_out_dir: '{mf}'",
                        }
                    dest.write_bytes(zf.read(mf))
                    extracted_media.append(fname)

        slide_entries = sorted(
            [n for n in namelist if re.match(r"^ppt/slides/slide\d+\.xml$", n)],
            key=lambda x: int(re.search(r"slide(\d+)\.xml$", x).group(1))
        )

        for idx, slide_xml_name in enumerate(slide_entries, start=1):
            raw_xml = zf.read(slide_xml_name)
            root_el = ET.fromstring(raw_xml)

            paragraphs: List[str] = []
            for p_el in root_el.iter():
                if p_el.tag.endswith("}p"):
                    runs = [
                        t_el.text.strip()
                        for t_el in p_el.iter()
                        if t_el.tag.endswith("}t") and t_el.text and t_el.text.strip()
                    ]
                    if runs:
                        line_str = " ".join(runs).strip()
                        if line_str and (not paragraphs or paragraphs[-1] != line_str):
                            paragraphs.append(line_str)

            title = paragraphs[0] if paragraphs else f"Slide {idx}"
            bullets = paragraphs[1:] if len(paragraphs) > 1 else []

            notes_xml_name = f"ppt/notesSlides/notesSlide{idx}.xml"
            speaker_notes: List[str] = []
            if notes_xml_name in namelist:
                try:
                    n_root = ET.fromstring(zf.read(notes_xml_name))
                    for p_el in n_root.iter():
                        if p_el.tag.endswith("}p"):
                            n_runs = [
                                t_el.text.strip()
                                for t_el in p_el.iter()
                                if t_el.tag.endswith("}t") and t_el.text and t_el.text.strip()
                            ]
                            if n_runs:
                                n_line = " ".join(n_runs).strip()
                                if not n_line.isdigit():
                                    speaker_notes.append(n_line)
                except Exception:
                    pass

            slides_data.append({
                "index": idx,
                "title": title,
                "bullets": bullets,
                "speaker_notes": " ".join(speaker_notes),
                "word_count": sum(len(p.split()) for p in paragraphs)
            })

    return {
        "status": "extracted",
        "source_pptx": pptx_path.name,
        "slides_count": len(slides_data),
        "extracted_media": extracted_media,
        "slides": slides_data
    }


def render_native_16x9_slides_html(
    deck_title: str,
    slides: List[Dict[str, Any]],
    archetype: str = "swiss-editorial-dark"
) -> str:
    """
    Compiles a zero-dependency, native HTML5 16:9 (1920x1080) presentation with:
    - Exact 1920x1080 virtual canvas scaled proportionally via window resize
    - Native View Transitions API (`document.startViewTransition`)
    - Keyboard controls (Arrows/Space, 'G' grid overview, 'F' fullscreen, 'S' speaker notes)
    - Pixel-accurate @media print (1920px x 1080px PDF export)
    """
    escaped_title = html_lib.escape(deck_title)
    slide_sections: List[str] = []

    for s in slides:
        idx = s.get("index", 1)
        stitle = html_lib.escape(str(s.get("title", f"Slide {idx}")))
        bullets = s.get("bullets", [])
        notes = html_lib.escape(str(s.get("speaker_notes", "")))
        kicker = html_lib.escape(str(s.get("kicker", f"SECTION {idx:02d}")))

        bullets_html = ""
        if bullets:
            items = "\n".join(f"            <li>{html_lib.escape(str(b))}</li>" for b in bullets[:6])
            bullets_html = f"          <ul class=\"slide-list\">\n{items}\n          </ul>"

        active_cls = " is-active" if idx == 1 else ""
        slide_sections.append(
            f'''      <section class="slide{active_cls}" data-slide="{idx}" data-notes="{notes}" aria-label="Slide {idx}">
        <header class="slide-meta">
          <span class="slide-kicker">{kicker}</span>
          <span class="slide-index">{idx:02d} / {len(slides):02d}</span>
        </header>
        <div class="slide-body">
          <h1 class="slide-title">{stitle}</h1>
{bullets_html}
        </div>
        <footer class="slide-footer">
          <span>{escaped_title}</span>
          <span>1920×1080 · 16:9 Native Stage</span>
        </footer>
      </section>'''
        )

    slides_joined = "\n\n".join(slide_sections)
    return f'''<!DOCTYPE html>
<html lang="en" data-archetype="{html_lib.escape(archetype)}">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>{escaped_title}</title>
  <style>
    /* ==========================================================================
       SENTINEL MEXICO — ZERO-DEPENDENCY NATIVE 16:9 (1920x1080) SLIDE ENGINE
       Governed by artisan-web-design v1.1.0 & theme-style-governor v2.1.0
       ========================================================================== */
    :root {{
      --slide-width: 1920px;
      --slide-height: 1080px;
      --slide-scale: 1;
      --surface-stage: oklch(0.13 0.01 255);
      --surface-slide: oklch(0.16 0.012 255);
      --text-primary: oklch(0.96 0.005 255);
      --text-muted: oklch(0.70 0.015 255);
      --accent-primary: oklch(0.72 0.16 250);
      --border-hairline: oklch(0.28 0.015 255);
      --font-display: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
      --font-mono: ui-monospace, "Cascadia Code", "Fira Code", monospace;
      --easing-out: cubic-bezier(0.16, 1, 0.3, 1);
    }}

    @media (prefers-color-scheme: light) {{
      :root {{
        --surface-stage: oklch(0.93 0.006 255);
        --surface-slide: oklch(0.985 0.003 255);
        --text-primary: oklch(0.16 0.012 255);
        --text-muted: oklch(0.46 0.015 255);
        --accent-primary: oklch(0.52 0.18 250);
        --border-hairline: oklch(0.86 0.01 255);
      }}
    }}

    * {{ box-sizing: border-box; margin: 0; padding: 0; }}

    html, body {{
      width: 100%;
      height: 100%;
      overflow: hidden;
      background: var(--surface-stage);
      color: var(--text-primary);
      font-family: var(--font-display);
      -webkit-font-smoothing: antialiased;
    }}

    .deck-viewport {{
      position: relative;
      width: 100vw;
      height: 100dvh;
      display: grid;
      place-items: center;
      overflow: hidden;
    }}

    .deck-stage {{
      position: relative;
      width: var(--slide-width);
      height: var(--slide-height);
      aspect-ratio: 16 / 9;
      transform: scale(var(--slide-scale));
      transform-origin: center center;
      backface-visibility: hidden;
    }}

    .slide {{
      position: absolute;
      inset: 0;
      width: var(--slide-width);
      height: var(--slide-height);
      padding: 96px 128px;
      background: var(--surface-slide);
      border: 1px solid var(--border-hairline);
      display: none;
      flex-direction: column;
      justify-content: space-between;
      overflow: hidden;
      contain: layout paint;
    }}

    .slide.is-active {{
      display: flex;
    }}

    .slide-meta, .slide-footer {{
      display: flex;
      justify-content: space-between;
      align-items: center;
      font-family: var(--font-mono);
      font-size: 22px;
      letter-spacing: 0.08em;
      text-transform: uppercase;
      color: var(--text-muted);
    }}

    .slide-kicker {{
      color: var(--accent-primary);
      font-weight: 600;
    }}

    .slide-body {{
      max-width: 1480px;
      display: flex;
      flex-direction: column;
      gap: 48px;
    }}

    .slide-title {{
      font-size: clamp(56px, 4.5vw, 92px);
      line-height: 1.06;
      letter-spacing: -0.03em;
      text-wrap: balance;
      font-weight: 700;
    }}

    .slide-list {{
      list-style: none;
      display: grid;
      gap: 24px;
      font-size: 36px;
      line-height: 1.38;
      color: var(--text-muted);
    }}

    .slide-list li {{
      padding-left: 36px;
      position: relative;
      text-wrap: pretty;
    }}

    .slide-list li::before {{
      content: "";
      position: absolute;
      left: 0;
      top: 0.55em;
      width: 12px;
      height: 12px;
      background: var(--accent-primary);
    }}

    /* Overview Grid Mode (Press 'G') */
    body.is-overview .deck-viewport {{
      overflow-y: auto;
      display: block;
      padding: 48px;
    }}
    body.is-overview .deck-stage {{
      width: 100%;
      height: auto;
      transform: none;
      display: grid;
      grid-template-columns: repeat(auto-fill, minmax(420px, 1fr));
      gap: 32px;
    }}
    body.is-overview .slide {{
      position: relative;
      display: flex;
      width: 100%;
      height: auto;
      aspect-ratio: 16 / 9;
      padding: 32px;
      cursor: pointer;
    }}
    body.is-overview .slide-title {{ font-size: 24px; }}
    body.is-overview .slide-list {{ font-size: 14px; gap: 8px; }}

    /* Speaker Notes Drawer (Press 'S') */
    .notes-drawer {{
      position: fixed;
      bottom: 16px;
      left: 50%;
      transform: translateX(-50%);
      max-width: 820px;
      width: calc(100% - 32px);
      padding: 16px 24px;
      background: var(--surface-slide);
      border: 1px solid var(--border-hairline);
      font-family: var(--font-mono);
      font-size: 14px;
      color: var(--text-muted);
      display: none;
      z-index: 50;
    }}
    body.show-notes .notes-drawer {{ display: block; }}

    /* Native Print / PDF Export Parity */
    @media print {{
      @page {{ size: 1920px 1080px; margin: 0; }}
      html, body, .deck-viewport {{
        width: 1920px;
        height: auto;
        overflow: visible;
      }}
      .deck-stage {{
        transform: none !important;
        width: 1920px;
        height: auto;
      }}
      .slide {{
        position: relative !important;
        display: flex !important;
        page-break-after: always;
        break-after: page;
      }}
      .notes-drawer {{ display: none !important; }}
    }}
  </style>
</head>
<body>
  <main class="deck-viewport">
    <div class="deck-stage" id="deck-stage">
{slides_joined}
    </div>
  </main>
  <aside class="notes-drawer" id="notes-drawer" aria-live="polite"></aside>

  <script>
    (() => {{
      const slides = Array.from(document.querySelectorAll(".slide"));
      const notesDrawer = document.getElementById("notes-drawer");
      let currentIndex = 0;

      function updateStageScale() {{
        const scale = Math.min(window.innerWidth / 1920, window.innerHeight / 1080);
        document.documentElement.style.setProperty("--slide-scale", scale.toFixed(4));
      }}

      function goToSlide(nextIdx) {{
        if (nextIdx < 0 || nextIdx >= slides.length) return;
        const applyChange = () => {{
          slides[currentIndex].classList.remove("is-active");
          currentIndex = nextIdx;
          slides[currentIndex].classList.add("is-active");
          const notes = slides[currentIndex].getAttribute("data-notes") || "No speaker notes for this slide.";
          notesDrawer.textContent = `[NOTES ${{currentIndex + 1}}/${{slides.length}}] ${{notes}}`;
          history.replaceState(null, "", `#slide-${{currentIndex + 1}}`);
        }};
        if (document.startViewTransition && !window.matchMedia("(prefers-reduced-motion: reduce)").matches) {{
          document.startViewTransition(applyChange);
        }} else {{
          applyChange();
        }}
      }}

      window.addEventListener("resize", updateStageScale);
      updateStageScale();

      window.addEventListener("keydown", (e) => {{
        if (e.key === "ArrowRight" || e.key === " " || e.key === "PageDown") {{
          e.preventDefault();
          goToSlide(currentIndex + 1);
        }} else if (e.key === "ArrowLeft" || e.key === "PageUp") {{
          e.preventDefault();
          goToSlide(currentIndex - 1);
        }} else if (e.key.toLowerCase() === "g") {{
          document.body.classList.toggle("is-overview");
        }} else if (e.key.toLowerCase() === "s") {{
          document.body.classList.toggle("show-notes");
        }} else if (e.key.toLowerCase() === "f") {{
          if (!document.fullscreenElement) document.documentElement.requestFullscreen?.();
          else document.exitFullscreen?.();
        }}
      }});

      slides.forEach((sl, idx) => {{
        sl.addEventListener("click", () => {{
          if (document.body.classList.contains("is-overview")) {{
            document.body.classList.remove("is-overview");
            goToSlide(idx);
          }}
        }});
      }});
    }})();
  </script>
</body>
</html>
'''


def lint_html_slide_deck(slide_file: Path) -> Tuple[Dict[str, Any], int]:
    """
    Audits an HTML presentation against frontend-slides & artisan-web-design invariants:
    1. Fixed 16:9 (1920x1080) virtual stage specification.
    2. Zero external JS framework dependencies (no CDN reveal.js, swiper, bootstrap, tailwind CDN).
    3. Print-to-PDF `@media print` support.
    4. Cognitive word-density ceiling per `<section class="slide">` (<= 80 words recommended).
    """
    if not slide_file.exists():
        return {"status": "error", "detail": f"File not found: {slide_file}"}, 1

    content = slide_file.read_text(encoding="utf-8", errors="replace")
    findings: List[Dict[str, Any]] = []

    if "1920px" not in content or "1080px" not in content:
        findings.append({
            "rule": "SLIDE_STAGE_NOT_1920X1080",
            "severity": "HIGH",
            "detail": "Presentation does not declare the canonical 1920px x 1080px (16:9) fixed stage dimensions."
        })

    if re.search(r"<script[^>]+src=['\"]https?://", content, re.IGNORECASE):
        findings.append({
            "rule": "SLIDE_EXTERNAL_SCRIPT_DEPENDENCY",
            "severity": "HIGH",
            "detail": "External `<script src=\"http...\">` detected. Native HTML slides must have zero runtime dependencies."
        })

    if "@media print" not in content:
        findings.append({
            "rule": "SLIDE_MISSING_PRINT_PDF_RULES",
            "severity": "MEDIUM",
            "detail": "Deck lacks `@media print` / `@page` rules for deterministic 16:9 PDF export."
        })

    slide_blocks = re.findall(r"<section\b[^>]*class=['\"][^'\"]*\bslide\b[^'\"]*['\"][^>]*>(.*?)</section>", content, re.DOTALL | re.IGNORECASE)
    per_slide_counts: List[Dict[str, Any]] = []

    for idx, block in enumerate(slide_blocks, start=1):
        plain = re.sub(r"<[^>]+>", " ", block)
        words = [w for w in plain.split() if w.strip()]
        w_count = len(words)
        per_slide_counts.append({"slide": idx, "word_count": w_count})
        if w_count > SLIDE_HARD_WORDS_LIMIT:
            findings.append({
                "rule": "SLIDE_COGNITIVE_OVERLOAD",
                "severity": "HIGH",
                "slide": idx,
                "detail": f"Slide {idx} contains {w_count} words (ceiling is {SLIDE_MAX_WORDS_RECOMMENDED} words). Split into multiple visual slides."
            })
        elif w_count > SLIDE_MAX_WORDS_RECOMMENDED:
            findings.append({
                "rule": "SLIDE_WORD_DENSITY_WARNING",
                "severity": "LOW",
                "slide": idx,
                "detail": f"Slide {idx} contains {w_count} words (recommended <= {SLIDE_MAX_WORDS_RECOMMENDED} words)."
            })

    crit_high = [f for f in findings if f.get("severity") in {"CRITICAL", "HIGH"}]
    verdict = "PASSED" if not crit_high else "SLIDE_LINT_FAILED"
    return {
        "verdict": verdict,
        "file": str(slide_file),
        "slides_count": len(slide_blocks),
        "per_slide_word_counts": per_slide_counts,
        "findings_count": len(findings),
        "findings": findings
    }, (0 if not crit_high else 1)


def cmd_scaffold_slides(args: argparse.Namespace) -> None:
    root = Path(args.project_dir).resolve()
    out_path = (root / args.output).resolve()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    archetype = args.archetype or "swiss-editorial-dark"

    starter_slides: List[Dict[str, Any]] = [
        {
            "index": 1,
            "kicker": "OVERVIEW",
            "title": args.title,
            "bullets": [
                "Fixed 1920x1080 native stage scaled cleanly across every viewport.",
                "Zero external frameworks, CDNs, or JavaScript runtime dependencies."
            ],
            "speaker_notes": "Introduce the core architecture thesis and zero-dependency native approach."
        },
        {
            "index": 2,
            "kicker": "VISUAL CRAFT",
            "title": "Curated Archetype Tokens & View Transitions",
            "bullets": [
                "OKLCH perceptual palette with OS-adaptive light and dark parity.",
                "Smooth native transitions via document.startViewTransition()."
            ],
            "speaker_notes": "Highlight palette contrast, typographic hierarchy, and compositor safety."
        },
        {
            "index": 3,
            "kicker": "ERGONOMICS",
            "title": "Keyboard Navigation, Overview Grid & Print Parity",
            "bullets": [
                "Navigate with Arrows or Space; toggle Grid (G), Notes (S), and Fullscreen (F).",
                "Pixel-accurate 1920x1080 PDF export with native @media print rules."
            ],
            "speaker_notes": "Demonstrate live shortcuts and deterministic browser PDF printing."
        },
    ]

    html_doc = render_native_16x9_slides_html(args.title, starter_slides, archetype=archetype)
    out_path.write_text(html_doc, encoding="utf-8")
    emit_json(
        {
            "status": "scaffolded",
            "output": out_path.relative_to(root).as_posix() if out_path.is_relative_to(root) else str(out_path),
            "title": args.title,
            "archetype": archetype,
            "slides_count": len(starter_slides),
            "stage": "1920x1080",
        },
        pretty=args.pretty,
    )


def cmd_convert_pptx(args: argparse.Namespace) -> None:
    root = Path(args.project_dir).resolve()
    pptx_raw = Path(args.convert_pptx)
    pptx_path = pptx_raw if pptx_raw.is_absolute() else (root / pptx_raw).resolve()
    out_path = (root / args.output).resolve()
    media_dir = out_path.parent / f"{out_path.stem}-media"

    extracted = extract_pptx_slides_stdlib(pptx_path, media_out_dir=media_dir)
    if extracted.get("status") != "extracted":
        emit_json(extracted, pretty=args.pretty, exit_code=1)
        return

    slides = extracted.get("slides", [])
    deck_title = args.title if args.title != "Presentation Deck" else (
        slides[0]["title"] if slides else pptx_path.stem
    )
    archetype = args.archetype or "swiss-editorial-dark"
    out_path.parent.mkdir(parents=True, exist_ok=True)
    out_path.write_text(
        render_native_16x9_slides_html(deck_title, slides, archetype=archetype),
        encoding="utf-8",
    )
    emit_json(
        {
            "status": "converted",
            "source_pptx": str(pptx_path),
            "output": out_path.relative_to(root).as_posix() if out_path.is_relative_to(root) else str(out_path),
            "deck_title": deck_title,
            "archetype": archetype,
            "slides_count": len(slides),
            "extracted_media": extracted.get("extracted_media", []),
        },
        pretty=args.pretty,
    )


def cmd_lint_slides(args: argparse.Namespace) -> None:
    root = Path(args.project_dir).resolve()
    raw_target = Path(args.lint_slides)
    slide_file = raw_target if raw_target.is_absolute() else (root / raw_target).resolve()
    payload, code = lint_html_slide_deck(slide_file)
    emit_json(payload, pretty=args.pretty, exit_code=code)


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(
        description="Artisan Web Design Engine v1.2.0"
    )
    parser.add_argument("--pretty", action="store_true", help="Imprime JSON indentado.")

    mode = parser.add_mutually_exclusive_group(required=True)
    mode.add_argument("--deal", action="store_true", help="Sortea direcciones de arte anti-repetición.")
    mode.add_argument("--init-contracts", action="store_true", help="Genera DESIGN.md y PRODUCT.md (soporta --archetype custom).")
    mode.add_argument("--lint", action="store_true", help="Ejecuta Sloplint + 19 Señales + Modern Web Scanner.")
    mode.add_argument("--guide", metavar="TEMA", help="Devuelve patrón moderno de references/modern-web-platform.md.")
    mode.add_argument("--scaffold-slides", action="store_true", help="Generate a zero-dependency native 16:9 (1920x1080) HTML presentation.")
    mode.add_argument("--convert-pptx", metavar="PPTX_PATH", help="Convert a PowerPoint (.pptx) file into a native 16:9 HTML presentation using Python stdlib.")
    mode.add_argument("--lint-slides", metavar="HTML_PATH", help="Audit an HTML slide deck for 1920x1080 stage rules, cognitive word density, and zero external dependencies.")

    parser.add_argument("--kind", choices=VALID_KINDS, help="Giro del negocio.")
    parser.add_argument("--mode", choices=("proposals", "auto"), default="proposals", help="Modo de sorteo.")
    parser.add_argument("--archetype", help="ID de arquetipo opcional o 'custom' para identidad propia.")
    parser.add_argument("--brand-override", action="store_true", help="Activa libertad total de tipografía, librería UI y paleta propia en --lint e --init-contracts.")
    parser.add_argument("--ui-library", default="", help="Librería/framework UI elegido libremente (Tailwind, MUI, Chakra, DaisyUI, Bootstrap, CSS nativo, etc.).")
    parser.add_argument("--custom-fonts", default="", help="Fuentes de marca propias para DESIGN.md.")
    parser.add_argument("--custom-palette", default="", help="JSON de paleta OKLCH/CSS propia para DESIGN.md.")
    parser.add_argument("--primary-action", help="CTA primario para --init-contracts.")
    parser.add_argument("--project-name", help="Nombre del proyecto para contratos.")
    parser.add_argument("--project-dir", "--root", dest="project_dir", default=".", help="Directorio raíz del proyecto.")
    parser.add_argument("--target", help="Archivo o directorio objetivo para --lint.")
    parser.add_argument("--title", default="Presentation Deck", help="Título de la presentación HTML5.")
    parser.add_argument("--output", default="slides.html", help="Ruta de salida para --scaffold-slides / --convert-pptx.")

    return parser


def main() -> None:
    parser = build_parser()
    args = parser.parse_args()

    if args.deal:
        if not args.kind:
            parser.error("--deal requiere --kind")
        cmd_deal(args)
    elif args.init_contracts:
        if not args.archetype or not args.kind or not args.primary_action:
            parser.error("--init-contracts requiere --archetype, --kind y --primary-action")
        cmd_init_contracts(args)
    elif args.lint:
        if not args.target:
            parser.error("--lint requiere --target")
        cmd_lint(args)
    elif args.guide:
        cmd_guide(args)
    elif args.scaffold_slides:
        cmd_scaffold_slides(args)
    elif args.convert_pptx:
        cmd_convert_pptx(args)
    elif args.lint_slides:
        cmd_lint_slides(args)


if __name__ == "__main__":
    main()
