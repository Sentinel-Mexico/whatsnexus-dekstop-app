#!/usr/bin/env python3
"""
Deterministic Universal Theme, Style & 100% Responsive Architecture Governor (v2.2.0).
Supports selectable theme policies ('dual-os', 'dark-only', 'light-only', 'multi-theme') with
automatic OS/Browser preference detection ('system' default) inside a user-selected '/styles/' or
'/themes/' master directory, and enforces 100% responsive mobile/tablet/desktop compliance plus
library/aesthetic-agnostic 60fps UX motion polish.

Subsystems:
1. Interactive Folder ('styles' | 'themes') & Light/Dark Configurator (--configure)
2. 7-Subfolder Visual Architecture Scaffolder + layouts/responsive.css & utilities/animations.css (60fps Shield)
3. 100% Light/Dark Token Parity & WCAG 2.1 Contrast Ratio Auditor (--audit)
4. Zero-Hardcoded Visuals Source Scanner (--scan-hardcoded)
5. 100% Responsive & Mobile-First Compliance Scanner (--scan-responsive, integrated into --audit)
6. Stray Stylesheet Normalizer (--normalize-dirs)
7. OS-First Auto-Theme CSS & Runtime Switcher Compiler (--compile)
8. Aesthetic-Agnostic 60fps UX Motion & Anti-Glitch Scanner (--scan-motion, integrated into --audit)
"""
import argparse
import json
import os
import re
import shutil
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

ALLOWED_FOLDER_NAMES: Tuple[str, str] = ("styles", "themes")
ALLOWED_THEMES: Tuple[str, str] = ("light", "dark")
VALID_THEME_POLICIES: Tuple[str, ...] = ("dual-os", "dark-only", "light-only", "multi-theme")

REQUIRED_SUBFOLDERS: List[str] = [
    "tokens",
    "themes",
    "base",
    "layouts",
    "components",
    "utilities",
    "adapters",
]

IGNORED_DIRS: Set[str] = {
    "node_modules", ".git", ".next", ".turbo", ".nuxt", "dist", "build",
    "out", "coverage", "__pycache__", ".pytest_cache", ".venv", "venv",
    "env", "target", "vendor", ".agent", ".agents", ".claude", ".cursor",
    ".windsurf", "skills", "templates"
}

KNOWN_UI_WORKSPACES: Set[str] = {
    "frontend", "web", "app", "client", "desktop", "mobile", "admin", "ui"
}

DEFAULT_TOKENS_FILES: Dict[str, Dict[str, Any]] = {
    "typography.json": {
        "font_family": {
            "display": "'Plus Jakarta Sans', 'Segoe UI', sans-serif",
            "body": "'DM Sans', system-ui, -apple-system, sans-serif",
            "mono": "'JetBrains Mono', 'Fira Code', monospace"
        },
        "font_size": {
            "xs": "clamp(0.75rem, 0.72rem + 0.15vw, 0.8125rem)",
            "sm": "clamp(0.875rem, 0.84rem + 0.18vw, 0.9375rem)",
            "base": "clamp(1rem, 0.96rem + 0.22vw, 1.0625rem)",
            "lg": "clamp(1.125rem, 1.06rem + 0.35vw, 1.25rem)",
            "xl": "clamp(1.25rem, 1.15rem + 0.5vw, 1.5rem)",
            "2xl": "clamp(1.5rem, 1.32rem + 0.9vw, 2rem)",
            "3xl": "clamp(2rem, 1.65rem + 1.75vw, 3rem)",
            "hero": "clamp(2.25rem, 1.85rem + 2.5vw, 4.25rem)"
        },
        "font_weight": {
            "regular": "400",
            "medium": "500",
            "semibold": "600",
            "bold": "700"
        },
        "line_height": {
            "tight": "1.15",
            "snug": "1.3",
            "normal": "1.55",
            "relaxed": "1.7"
        }
    },
    "spacing-layout.json": {
        "space": {
            "2xs": "0.25rem",
            "xs": "0.5rem",
            "sm": "0.75rem",
            "md": "1rem",
            "lg": "1.5rem",
            "xl": "2rem",
            "2xl": "3rem",
            "3xl": "4.5rem",
            "section": "clamp(3rem, 6vw, 6.5rem)"
        },
        "container": {
            "xs": "320px",
            "sm": "640px",
            "md": "768px",
            "lg": "1024px",
            "xl": "1280px",
            "2xl": "1536px",
            "max": "1440px"
        },
        "breakpoint": {
            "xs": "320px",
            "sm": "640px",
            "md": "768px",
            "lg": "1024px",
            "xl": "1280px",
            "2xl": "1536px"
        },
        "touch_target": {
            "min_size": "2.75rem"
        },
        "z_index": {
            "base": "1",
            "sticky": "100",
            "dropdown": "200",
            "overlay": "400",
            "modal": "500",
            "toast": "600"
        }
    },
    "borders-radius.json": {
        "radius": {
            "none": "0px",
            "sm": "0.375rem",
            "md": "0.625rem",
            "lg": "0.875rem",
            "xl": "1.25rem",
            "full": "9999px"
        },
        "border_width": {
            "hairline": "1px",
            "medium": "1.5px",
            "thick": "2px"
        }
    },
    "motion-elevation.json": {
        "duration": {
            "instant": "75ms",
            "fast": "150ms",
            "normal": "220ms",
            "smooth": "280ms",
            "slow": "350ms"
        },
        "easing": {
            "standard": "cubic-bezier(0.22, 1, 0.36, 1)",
            "out": "cubic-bezier(0.16, 1, 0.3, 1)",
            "in": "cubic-bezier(0.32, 0, 0.67, 0)",
            "in_out": "cubic-bezier(0.4, 0, 0.2, 1)",
            "spring": "cubic-bezier(0.34, 1.56, 0.64, 1)"
        },
        "scale": {
            "press": "0.97",
            "hover_subtle": "1.015"
        },
        "shadow": {
            "sm": "0 1px 2px 0 rgba(0, 0, 0, 0.08)",
            "md": "0 6px 16px -4px rgba(0, 0, 0, 0.14)",
            "lg": "0 16px 32px -8px rgba(0, 0, 0, 0.22)"
        }
    }
}


def load_themes_presets() -> Dict[str, Any]:
    cpath = Path(__file__).resolve().parent.parent / "assets" / "themes-presets.json"
    if cpath.exists():
        try:
            return json.loads(cpath.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {"version": "2.1.0", "supported_modes": ["light", "dark"], "themes": {}}


def get_config_path(root: Path) -> Path:
    return root / ".agent" / "theme-style-config.json"


def load_project_config(root: Path) -> Optional[Dict[str, Any]]:
    cpath = get_config_path(root)
    if cpath.exists():
        try:
            return json.loads(cpath.read_text(encoding="utf-8"))
        except Exception:
            pass
    return None


def save_project_config(root: Path, config: Dict[str, Any]) -> Path:
    cpath = get_config_path(root)
    cpath.parent.mkdir(parents=True, exist_ok=True)
    cpath.write_text(json.dumps(config, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    return cpath


def flatten_dict(d: Dict[str, Any], parent_key: str = "", sep: str = ".") -> Dict[str, str]:
    items: List[Tuple[str, str]] = []
    for k, v in d.items():
        new_key = f"{parent_key}{sep}{k}" if parent_key else str(k)
        if isinstance(v, dict):
            items.extend(flatten_dict(v, new_key, sep=sep).items())
        else:
            items.append((new_key, "" if v is None else str(v)))
    return dict(items)


def unflatten_dict(d: Dict[str, str], sep: str = ".") -> Dict[str, Any]:
    result: Dict[str, Any] = {}
    for k in sorted(d.keys()):
        v = d[k]
        parts = k.split(sep)
        curr = result
        for part in parts[:-1]:
            if part not in curr or not isinstance(curr[part], dict):
                curr[part] = {}
            curr = curr[part]
        curr[parts[-1]] = v
    return result


def discover_ui_workspaces(root: Path, folder_name: str = "styles") -> Dict[str, Dict[str, Any]]:
    workspaces: Dict[str, Dict[str, Any]] = {}
    detected_subs: List[Path] = []

    for child in sorted(root.iterdir()):
        if not child.is_dir() or child.name in IGNORED_DIRS or child.name.startswith("."):
            continue
        if child.name.lower() in KNOWN_UI_WORKSPACES:
            detected_subs.append(child)

    target_roots: List[Tuple[str, Path]] = []
    if detected_subs:
        for sub in detected_subs:
            target_roots.append((sub.name, sub))
    else:
        target_roots.append(("root", root))

    for domain, droot in target_roots:
        style_dir = droot / folder_name
        subfolders_present = [
            sf for sf in REQUIRED_SUBFOLDERS
            if (style_dir / sf).is_dir()
        ] if style_dir.exists() else []

        themes_dir = style_dir / "themes"
        theme_files = sorted([f.name for f in themes_dir.glob("*.json")]) if themes_dir.exists() else []

        workspaces[domain] = {
            "domain": domain,
            "domain_root": str(droot.relative_to(root)) if droot != root else ".",
            "master_dir": str(style_dir.relative_to(root)),
            "master_dir_exists": style_dir.exists(),
            "subfolders_present": subfolders_present,
            "missing_subfolders": [sf for sf in REQUIRED_SUBFOLDERS if sf not in subfolders_present],
            "theme_files": theme_files,
            "responsive_css_exists": (style_dir / "layouts" / "responsive.css").exists()
        }

    return workspaces


def parse_hex_to_rgb(color_str: str) -> Optional[Tuple[int, int, int]]:
    s = color_str.strip()
    m = re.match(r"^#([0-9a-fA-F]{3}|[0-9a-fA-F]{6})$", s)
    if not m:
        return None
    hex_part = m.group(1)
    if len(hex_part) == 3:
        hex_part = "".join(c * 2 for c in hex_part)
    return int(hex_part[0:2], 16), int(hex_part[2:4], 16), int(hex_part[4:6], 16)


def relative_luminance(rgb: Tuple[int, int, int]) -> float:
    def channel(c: int) -> float:
        v = c / 255.0
        return v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4
    r, g, b = rgb
    return 0.2126 * channel(r) + 0.7152 * channel(g) + 0.0722 * channel(b)


def calculate_contrast_ratio(hex1: str, hex2: str) -> Optional[float]:
    rgb1 = parse_hex_to_rgb(hex1)
    rgb2 = parse_hex_to_rgb(hex2)
    if not rgb1 or not rgb2:
        return None
    l1 = relative_luminance(rgb1)
    l2 = relative_luminance(rgb2)
    lighter = max(l1, l2)
    darker = min(l1, l2)
    return round((lighter + 0.05) / (darker + 0.05), 2)


def compile_domain_styles(
    root: Path,
    style_dir: Path,
    primary_theme: str,
    enabled_themes: List[str]
) -> List[str]:
    """
    Deterministically compiles JSON tokens + light/dark themes into:
    - base/variables.css (OS-first prefers-color-scheme + explicit [data-theme="light"|"dark"])
    - base/reset.css & base/typography.css
    - layouts/grid-system.css, layouts/app-shell.css & layouts/responsive.css (100% Responsive Shield)
    - components/buttons.css, surfaces-cards.css, forms-inputs.css, overlays-modals.css
    - utilities/animations.css & utilities/helpers.css
    - adapters/fouc-guard.js, adapters/theme-switcher.ts, adapters/tailwind.theme.js, adapters/desktop-palette.json
    - index.css
    """
    generated: List[str] = []
    both_enabled = ("light" in enabled_themes and "dark" in enabled_themes)

    for sf in REQUIRED_SUBFOLDERS:
        (style_dir / sf).mkdir(parents=True, exist_ok=True)

    # 1. Read static tokens/*.json
    tokens_dir = style_dir / "tokens"
    flat_static_tokens: Dict[str, str] = {}
    for tfile in sorted(tokens_dir.glob("*.json")):
        try:
            data = json.loads(tfile.read_text(encoding="utf-8"))
            for k, v in flatten_dict(data, sep="-").items():
                var_name = f"--{k.replace('_', '-')}"
                flat_static_tokens[var_name] = v
        except Exception:
            pass

    # 2. Read light.json and/or dark.json from themes/
    themes_dir = style_dir / "themes"
    theme_dicts: Dict[str, Dict[str, str]] = {}
    for tid in enabled_themes:
        tf = themes_dir / f"{tid}.json"
        if not tf.exists():
            continue
        try:
            raw = json.loads(tf.read_text(encoding="utf-8"))
            token_block = raw.get("tokens", raw)
            flat_t = {}
            for k, v in flatten_dict(token_block, sep="-").items():
                if k in ("id", "name_es", "name_en", "mode"):
                    continue
                var_name = f"--{k.replace('_', '-')}"
                flat_t[var_name] = v
            theme_dicts[tid] = flat_t
        except Exception:
            pass

    # 3. Compile base/variables.css with OS-First Auto Detection
    css_lines: List[str] = [
        "/* AUTO-GENERATED BY theme-style-governor v2.0.0 — DO NOT EDIT MANUALLY */",
        "/* Modify JSON files in tokens/ and themes/ then run: theme_manager.py --compile */",
        "",
        "@layer tokens {"
    ]

    if both_enabled and "light" in theme_dicts and "dark" in theme_dicts:
        css_lines.append("  /* 1. Static Design Tokens & Default Light Baseline (OS Light Mode) */")
        css_lines.append("  :root {")
        css_lines.append("    color-scheme: light dark;")
        for var_k, var_v in sorted(flat_static_tokens.items()):
            css_lines.append(f"    {var_k}: {var_v};")
        for var_k, var_v in sorted(theme_dicts["light"].items()):
            css_lines.append(f"    {var_k}: {var_v};")
        css_lines.append("  }")
        css_lines.append("")
        css_lines.append("  /* 2. Automatic OS/Browser Dark Mode Detection (when no manual override is active) */")
        css_lines.append("  @media (prefers-color-scheme: dark) {")
        css_lines.append("    :root:not([data-theme=\"light\"]) {")
        for var_k, var_v in sorted(theme_dicts["dark"].items()):
            css_lines.append(f"      {var_k}: {var_v};")
        css_lines.append("    }")
        css_lines.append("  }")
        css_lines.append("")
        css_lines.append("  /* 3. Explicit Manual Override: Light Mode */")
        css_lines.append("  [data-theme=\"light\"] {")
        css_lines.append("    color-scheme: light;")
        for var_k, var_v in sorted(theme_dicts["light"].items()):
            css_lines.append(f"    {var_k}: {var_v};")
        css_lines.append("  }")
        css_lines.append("")
        css_lines.append("  /* 4. Explicit Manual Override: Dark Mode */")
        css_lines.append("  [data-theme=\"dark\"] {")
        css_lines.append("    color-scheme: dark;")
        for var_k, var_v in sorted(theme_dicts["dark"].items()):
            css_lines.append(f"    {var_k}: {var_v};")
        css_lines.append("  }")
    else:
        only_theme = enabled_themes[0] if enabled_themes else primary_theme
        only_vars = theme_dicts.get(only_theme, {})
        css_lines.append(f"  :root, [data-theme=\"{only_theme}\"] {{")
        css_lines.append(f"    color-scheme: {only_theme};")
        for var_k, var_v in sorted(flat_static_tokens.items()):
            css_lines.append(f"    {var_k}: {var_v};")
        for var_k, var_v in sorted(only_vars.items()):
            css_lines.append(f"    {var_k}: {var_v};")
        css_lines.append("  }")

    css_lines.append("}")
    vars_path = style_dir / "base" / "variables.css"
    vars_path.write_text("\n".join(css_lines) + "\n", encoding="utf-8")
    generated.append(str(vars_path.relative_to(root)))

    # 4. Provision modular CSS files including layouts/responsive.css
    starter_css_files: Dict[str, str] = {
        "base/reset.css": (
            "@layer reset {\n"
            "  *, *::before, *::after { box-sizing: border-box; margin: 0; padding: 0; }\n"
            "  html, body { width: 100%; max-width: 100%; overflow-x: clip; min-height: 100dvh; background-color: var(--surface-background); color: var(--ink-primary); font-family: var(--font-family-body); line-height: var(--line-height-normal); -webkit-font-smoothing: antialiased; -webkit-text-size-adjust: 100%; transition: background-color var(--duration-fast) var(--easing-standard), color var(--duration-fast) var(--easing-standard); }\n"
            "  img, picture, video, canvas, svg, iframe { display: block; max-width: 100%; height: auto; }\n"
            "}\n"
        ),
        "base/typography.css": (
            "@layer base {\n"
            "  h1, h2, h3, h4, h5, h6 { font-family: var(--font-family-display); line-height: var(--line-height-tight); color: var(--ink-primary); text-wrap: balance; overflow-wrap: break-word; }\n"
            "  h1 { font-size: var(--font-size-hero); font-weight: var(--font-weight-bold); }\n"
            "  h2 { font-size: var(--font-size-2xl); font-weight: var(--font-weight-semibold); }\n"
            "  h3 { font-size: var(--font-size-xl); font-weight: var(--font-weight-semibold); }\n"
            "  p, li, dd { color: var(--ink-secondary); text-wrap: pretty; max-width: 68ch; overflow-wrap: break-word; }\n"
            "  code, pre { font-family: var(--font-family-mono); }\n"
            "  pre { max-width: 100%; overflow-x: auto; }\n"
            "}\n"
        ),
        "layouts/grid-system.css": (
            "@layer layouts {\n"
            "  .container { width: min(100% - (var(--space-lg) * 2), var(--container-xl)); margin-inline: auto; }\n"
            "  .grid-auto { display: grid; gap: var(--space-lg); grid-template-columns: repeat(auto-fit, minmax(min(100%, 18rem), 1fr)); }\n"
            "  .grid-auto > * { min-width: 0; }\n"
            "  .section-stage { padding-block: var(--space-section); }\n"
            "}\n"
        ),
        "layouts/app-shell.css": (
            "@layer layouts {\n"
            "  .app-shell { display: grid; min-height: 100dvh; grid-template-rows: auto 1fr auto; width: 100%; max-width: 100%; }\n"
            "  .app-shell-sidebar { display: grid; min-height: 100dvh; grid-template-columns: minmax(15rem, 18rem) minmax(0, 1fr); gap: var(--space-lg); }\n"
            "  .navbar-surface { position: sticky; top: 0; z-index: var(--z-index-sticky); background-color: var(--surface-overlay); backdrop-filter: blur(12px); border-bottom: var(--border-width-hairline) solid var(--border-subtle); }\n"
            "}\n"
        ),
        "layouts/responsive.css": (
            "/* 100% RESPONSIVE SHIELD — GOVERNED BY theme-style-governor v2.0.0 */\n"
            "@layer layouts {\n"
            "  /* 1. Safe-Area Insets for Notched Mobile Devices (iOS / Android) */\n"
            "  .safe-area-pad {\n"
            "    padding-top: env(safe-area-inset-top, 0px);\n"
            "    padding-bottom: env(safe-area-inset-bottom, 0px);\n"
            "    padding-left: env(safe-area-inset-left, 0px);\n"
            "    padding-right: env(safe-area-inset-right, 0px);\n"
            "  }\n\n"
            "  /* 2. Flex/Grid & i18n Long-Word Overflow Guard */\n"
            "  .flex-row, .flex-wrap, .surface-card, .surface-elevated {\n"
            "    min-width: 0;\n"
            "    max-width: 100%;\n"
            "    overflow-wrap: break-word;\n"
            "  }\n\n"
            "  /* 3. Responsive Data Tables & Wide Code Containers */\n"
            "  .table-responsive {\n"
            "    width: 100%;\n"
            "    max-width: 100%;\n"
            "    overflow-x: auto;\n"
            "    -webkit-overflow-scrolling: touch;\n"
            "  }\n"
            "  .table-responsive table {\n"
            "    width: 100%;\n"
            "    border-collapse: collapse;\n"
            "  }\n\n"
            "  /* 4. Native Container Query Wrapper */\n"
            "  .cq-box {\n"
            "    container-type: inline-size;\n"
            "    width: 100%;\n"
            "  }\n\n"
            "  /* 5. Touch Target Enforcement (44x44px / 2.75rem on Mobile & Tablets) */\n"
            "  @media (pointer: coarse) {\n"
            "    button, .btn, [role=\"button\"], a.nav-link, input, select, textarea, summary {\n"
            "      min-height: var(--touch-target-min-size, 2.75rem);\n"
            "      min-width: var(--touch-target-min-size, 2.75rem);\n"
            "    }\n"
            "  }\n\n"
            "  /* 6. Tablet & Mobile Breakpoint Collapse (<= 1024px & <= 768px) */\n"
            "  @media (max-width: 1023.98px) {\n"
            "    .app-shell-sidebar {\n"
            "      grid-template-columns: minmax(0, 1fr);\n"
            "    }\n"
            "  }\n\n"
            "  @media (max-width: 767.98px) {\n"
            "    .container {\n"
            "      width: min(100% - (var(--space-md) * 2), 100%);\n"
            "    }\n"
            "    .stack-on-mobile {\n"
            "      display: flex !important;\n"
            "      flex-direction: column !important;\n"
            "      align-items: stretch !important;\n"
            "      gap: var(--space-md) !important;\n"
            "    }\n"
            "    .hide-on-mobile {\n"
            "      display: none !important;\n"
            "    }\n"
            "    .full-width-on-mobile {\n"
            "      width: 100% !important;\n"
            "    }\n"
            "  }\n\n"
            "  /* 7. Ultra-Small Viewport Protection (320px - 375px) */\n"
            "  @media (max-width: 374.98px) {\n"
            "    .container {\n"
            "      width: calc(100% - var(--space-md));\n"
            "    }\n"
            "    .surface-card, .surface-elevated {\n"
            "      padding: var(--space-md);\n"
            "    }\n"
            "  }\n"
            "}\n"
        ),
        "components/buttons.css": (
            "@layer components {\n"
            "  .btn { display: inline-flex; align-items: center; justify-content: center; gap: var(--space-xs); padding: var(--space-sm) var(--space-lg); min-height: 2.5rem; border-radius: var(--radius-md); font-weight: var(--font-weight-medium); font-size: var(--font-size-sm); border: var(--border-width-hairline) solid transparent; cursor: pointer; transition: transform var(--duration-fast) var(--easing-standard), background-color var(--duration-fast) var(--easing-standard); }\n"
            "  .btn-primary { background-color: var(--accent-primary); color: var(--ink-inverse); }\n"
            "  .btn-primary:hover { background-color: var(--accent-primary-hover); transform: translateY(-1px); }\n"
            "  .btn-secondary { background-color: var(--surface-elevated); color: var(--ink-primary); border-color: var(--border-default); }\n"
            "  .btn:focus-visible { outline: 2px solid var(--accent-primary); outline-offset: 2px; }\n"
            "}\n"
        ),
        "components/surfaces-cards.css": (
            "@layer components {\n"
            "  .surface-card { background-color: var(--surface-card); border: var(--border-width-hairline) solid var(--border-subtle); border-radius: var(--radius-lg); padding: var(--space-lg); box-shadow: var(--shadow-sm); min-width: 0; }\n"
            "  .surface-elevated { background-color: var(--surface-elevated); border: var(--border-width-hairline) solid var(--border-default); border-radius: var(--radius-lg); box-shadow: var(--shadow-md); min-width: 0; }\n"
            "}\n"
        ),
        "components/forms-inputs.css": (
            "@layer components {\n"
            "  .input-field { width: 100%; max-width: 100%; padding: var(--space-sm) var(--space-md); min-height: 2.5rem; background-color: var(--surface-elevated); color: var(--ink-primary); border: var(--border-width-hairline) solid var(--border-default); border-radius: var(--radius-md); font-size: var(--font-size-base); field-sizing: content; }\n"
            "  .input-field:focus-visible { outline: none; border-color: var(--accent-primary); box-shadow: 0 0 0 3px var(--accent-focus-ring); }\n"
            "  .input-field:user-invalid { border-color: var(--status-danger); }\n"
            "}\n"
        ),
        "components/overlays-modals.css": (
            "@layer components {\n"
            "  dialog.modal-surface { margin: auto; padding: clamp(var(--space-md), 4vw, var(--space-xl)); background-color: var(--surface-elevated); color: var(--ink-primary); border: var(--border-width-hairline) solid var(--border-default); border-radius: var(--radius-xl); box-shadow: var(--shadow-lg); width: min(92vw, var(--container-md)); max-height: 90dvh; overflow-y: auto; }\n"
            "  dialog.modal-surface::backdrop { background-color: var(--surface-overlay); backdrop-filter: blur(4px); }\n"
            "}\n"
        ),
        "utilities/animations.css": (
            "/* 60FPS UX MOTION & ANTI-GLITCH SHIELD (AESTHETIC-AGNOSTIC) — theme-style-governor v2.1.0 */\n"
            "@layer utilities {\n"
            "  /* 1. GPU Compositor Layer Isolation (Prevents Repaint Flickering & Subpixel Jitter) */\n"
            "  .gpu-layer, .motion-enter, .btn, .surface-card, .surface-elevated, dialog.modal-surface {\n"
            "    backface-visibility: hidden;\n"
            "    -webkit-backface-visibility: hidden;\n"
            "    transform: translateZ(0);\n"
            "  }\n\n"
            "  /* 2. Staged DOM Entry Shield (Prevents Spontaneous Pop-In on Mount / Hydration) */\n"
            "  .motion-enter {\n"
            "    opacity: 1;\n"
            "    transform: translate3d(0, 0, 0) scale(1);\n"
            "    transition:\n"
            "      opacity var(--duration-normal, 220ms) var(--easing-out, cubic-bezier(0.16, 1, 0.3, 1)),\n"
            "      transform var(--duration-smooth, 280ms) var(--easing-out, cubic-bezier(0.16, 1, 0.3, 1));\n"
            "  }\n"
            "  @starting-style {\n"
            "    .motion-enter, dialog.modal-surface[open] {\n"
            "      opacity: 0;\n"
            "      transform: translate3d(0, 0.375rem, 0) scale(0.985);\n"
            "    }\n"
            "  }\n\n"
            "  /* 3. Tactile 60fps Press Feedback (Adapts via --scale-press token to any UI aesthetic) */\n"
            "  .btn:active, .press-scale:active, [role=\"button\"]:active {\n"
            "    transform: scale(var(--scale-press, 0.97));\n"
            "    transition-duration: var(--duration-instant, 75ms);\n"
            "  }\n\n"
            "  /* 4. Zero-CLS Async Skeleton & Media Slot Reservation (Prevents Layout Jumps) */\n"
            "  .skeleton-box {\n"
            "    position: relative;\n"
            "    overflow: hidden;\n"
            "    background-color: var(--surface-card);\n"
            "    border-radius: var(--radius-md);\n"
            "    contain: layout paint;\n"
            "  }\n"
            "  .skeleton-box::after {\n"
            "    content: \"\";\n"
            "    position: absolute;\n"
            "    inset: 0;\n"
            "    transform: translateX(-100%);\n"
            "    background: linear-gradient(90deg, transparent, var(--border-subtle), transparent);\n"
            "    animation: sentinel-shimmer 1.6s var(--easing-in-out, ease-in-out) infinite;\n"
            "  }\n"
            "  @keyframes sentinel-shimmer {\n"
            "    100% { transform: translateX(100%); }\n"
            "  }\n\n"
            "  /* 5. Universal Accessibility Reduced-Motion Override */\n"
            "  @media (prefers-reduced-motion: reduce) {\n"
            "    *, *::before, *::after {\n"
            "      animation-duration: 0.01ms !important;\n"
            "      animation-iteration-count: 1 !important;\n"
            "      transition-duration: 0.01ms !important;\n"
            "      scroll-behavior: auto !important;\n"
            "    }\n"
            "    .skeleton-box::after {\n"
            "      animation: none !important;\n"
            "    }\n"
            "  }\n"
            "}\n"
        ),
        "utilities/helpers.css": (
            "@layer utilities {\n"
            "  .sr-only { position: absolute; width: 1px; height: 1px; padding: 0; margin: -1px; overflow: hidden; clip: rect(0, 0, 0, 0); white-space: nowrap; border-width: 0; }\n"
            "  .text-muted { color: var(--ink-muted); }\n"
            "  .text-accent { color: var(--accent-primary); }\n"
            "  .full-viewport-stage { min-height: 100dvh; }\n"
            "}\n"
        ),
    }

    for rel_css, content_css in starter_css_files.items():
        cpath = style_dir / rel_css
        if not cpath.exists() or rel_css in {"layouts/responsive.css", "utilities/animations.css"}:
            cpath.write_text(content_css, encoding="utf-8")
            generated.append(str(cpath.relative_to(root)))

    # 5. Write adapters:
    fouc_guard = style_dir / "adapters" / "fouc-guard.js"
    if both_enabled:
        fouc_guard.write_text(
            "/* AUTO-GENERATED Zero-FOUC OS Theme Detector (place in <head>) */\n"
            "(function() {\n"
            "  try {\n"
            "    var saved = localStorage.getItem('theme_preference');\n"
            "    var osDark = window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches;\n"
            "    var resolved = (saved === 'light' || saved === 'dark') ? saved : (osDark ? 'dark' : 'light');\n"
            "    document.documentElement.setAttribute('data-theme', resolved);\n"
            "    document.documentElement.setAttribute('data-theme-source', (saved === 'light' || saved === 'dark') ? 'user' : 'system');\n"
            "  } catch (e) {}\n"
            "})();\n",
            encoding="utf-8"
        )
    else:
        only_t = enabled_themes[0] if enabled_themes else primary_theme
        fouc_guard.write_text(
            "/* AUTO-GENERATED Single-Theme Guard */\n"
            f"document.documentElement.setAttribute('data-theme', '{only_t}');\n",
            encoding="utf-8"
        )
    generated.append(str(fouc_guard.relative_to(root)))

    ts_switcher = style_dir / "adapters" / "theme-switcher.ts"
    ts_switcher.write_text(
        "// AUTO-GENERATED BY theme-style-governor v2.0.0\n"
        "// Default behavior: detects the user's OS/Browser theme ('light' or 'dark') automatically\n"
        "// until the user explicitly switches themes.\n\n"
        "export type ThemeMode = 'light' | 'dark';\n"
        "export type ThemePreference = ThemeMode | 'system';\n\n"
        "const STORAGE_KEY = 'theme_preference';\n"
        f"export const SUPPORTED_THEMES: ThemeMode[] = {json.dumps(enabled_themes)};\n"
        f"export const PRIMARY_REFERENCE_THEME: ThemeMode = '{primary_theme}';\n\n"
        "export function getSystemTheme(): ThemeMode {\n"
        "  if (typeof window !== 'undefined' && window.matchMedia) {\n"
        "    return window.matchMedia('(prefers-color-scheme: dark)').matches ? 'dark' : 'light';\n"
        "  }\n"
        f"  return '{primary_theme}';\n"
        "}\n\n"
        "export function getSavedPreference(): ThemePreference {\n"
        "  if (typeof localStorage === 'undefined') return 'system';\n"
        "  const saved = localStorage.getItem(STORAGE_KEY);\n"
        "  return (saved === 'light' || saved === 'dark') ? saved : 'system';\n"
        "}\n\n"
        "export function resolveActiveTheme(): ThemeMode {\n"
        "  if (SUPPORTED_THEMES.length === 1) return SUPPORTED_THEMES[0];\n"
        "  const pref = getSavedPreference();\n"
        "  return pref === 'system' ? getSystemTheme() : pref;\n"
        "}\n\n"
        "export function applyResolvedTheme(mode: ThemeMode, source: 'system' | 'user'): void {\n"
        "  if (typeof document !== 'undefined') {\n"
        "    document.documentElement.setAttribute('data-theme', mode);\n"
        "    document.documentElement.setAttribute('data-theme-source', source);\n"
        "  }\n"
        "}\n\n"
        "export function initThemeGovernor(): ThemeMode {\n"
        "  const pref = getSavedPreference();\n"
        "  const active = resolveActiveTheme();\n"
        "  applyResolvedTheme(active, pref === 'system' ? 'system' : 'user');\n\n"
        "  if (typeof window !== 'undefined' && window.matchMedia && SUPPORTED_THEMES.length > 1) {\n"
        "    const mq = window.matchMedia('(prefers-color-scheme: dark)');\n"
        "    mq.addEventListener('change', (e) => {\n"
        "      if (getSavedPreference() === 'system') {\n"
        "        applyResolvedTheme(e.matches ? 'dark' : 'light', 'system');\n"
        "      }\n"
        "    });\n"
        "  }\n"
        "  return active;\n"
        "}\n\n"
        "export function setTheme(mode: ThemeMode): ThemeMode {\n"
        "  if (typeof localStorage !== 'undefined') {\n"
        "    localStorage.setItem(STORAGE_KEY, mode);\n"
        "  }\n"
        "  applyResolvedTheme(mode, 'user');\n"
        "  return mode;\n"
        "}\n\n"
        "export function toggleTheme(): ThemeMode {\n"
        "  const current = resolveActiveTheme();\n"
        "  const next: ThemeMode = current === 'light' ? 'dark' : 'light';\n"
        "  return setTheme(next);\n"
        "}\n\n"
        "export function resetToSystemTheme(): ThemeMode {\n"
        "  if (typeof localStorage !== 'undefined') {\n"
        "    localStorage.removeItem(STORAGE_KEY);\n"
        "  }\n"
        "  const sys = getSystemTheme();\n"
        "  applyResolvedTheme(sys, 'system');\n"
        "  return sys;\n"
        "}\n",
        encoding="utf-8"
    )
    generated.append(str(ts_switcher.relative_to(root)))

    tw_adapter = style_dir / "adapters" / "tailwind.theme.js"
    tw_adapter.write_text(
        "// AUTO-GENERATED BY theme-style-governor v2.0.0\n"
        "module.exports = {\n"
        "  screens: {\n"
        "    xs: '320px',\n"
        "    sm: '640px',\n"
        "    md: '768px',\n"
        "    lg: '1024px',\n"
        "    xl: '1280px',\n"
        "    '2xl': '1536px',\n"
        "  },\n"
        "  colors: {\n"
        "    surface: {\n"
        "      background: 'var(--surface-background)',\n"
        "      elevated: 'var(--surface-elevated)',\n"
        "      card: 'var(--surface-card)',\n"
        "      overlay: 'var(--surface-overlay)',\n"
        "    },\n"
        "    ink: {\n"
        "      primary: 'var(--ink-primary)',\n"
        "      secondary: 'var(--ink-secondary)',\n"
        "      muted: 'var(--ink-muted)',\n"
        "      inverse: 'var(--ink-inverse)',\n"
        "    },\n"
        "    accent: {\n"
        "      primary: 'var(--accent-primary)',\n"
        "      hover: 'var(--accent-primary-hover)',\n"
        "      secondary: 'var(--accent-secondary)',\n"
        "    },\n"
        "    border: {\n"
        "      subtle: 'var(--border-subtle)',\n"
        "      DEFAULT: 'var(--border-default)',\n"
        "      strong: 'var(--border-strong)',\n"
        "    },\n"
        "    status: {\n"
        "      success: 'var(--status-success)',\n"
        "      warning: 'var(--status-warning)',\n"
        "      danger: 'var(--status-danger)',\n"
        "      info: 'var(--status-info)',\n"
        "    }\n"
        "  }\n"
        "};\n",
        encoding="utf-8"
    )
    generated.append(str(tw_adapter.relative_to(root)))

    desktop_bundle = style_dir / "adapters" / "desktop-palette.json"
    desktop_bundle.write_text(
        json.dumps(
            {
                "default_resolution": "system" if both_enabled else enabled_themes[0],
                "primary_reference_theme": primary_theme,
                "enabled_themes": enabled_themes,
                "themes": theme_dicts,
                "tokens": flat_static_tokens
            },
            indent=2,
            ensure_ascii=False
        ) + "\n",
        encoding="utf-8"
    )
    generated.append(str(desktop_bundle.relative_to(root)))

    # 6. Write master entry point index.css (including layouts/responsive.css)
    index_css = style_dir / "index.css"
    index_lines = [
        "/* MASTER VISUAL & 100% RESPONSIVE ENTRY POINT — GOVERNED BY theme-style-governor v2.0.0 */",
        "@layer reset, tokens, base, layouts, components, utilities;",
        "",
        "@import './base/variables.css';",
        "@import './base/reset.css';",
        "@import './base/typography.css';",
        "@import './layouts/grid-system.css';",
        "@import './layouts/app-shell.css';",
        "@import './layouts/responsive.css';",
        "@import './components/buttons.css';",
        "@import './components/surfaces-cards.css';",
        "@import './components/forms-inputs.css';",
        "@import './components/overlays-modals.css';",
        "@import './utilities/animations.css';",
        "@import './utilities/helpers.css';",
    ]
    for extra_folder in ("layouts", "components", "utilities"):
        for extra_css in sorted((style_dir / extra_folder).glob("*.css")):
            rel_imp = f"./{extra_folder}/{extra_css.name}"
            if not any(rel_imp in l for l in index_lines):
                index_lines.append(f"@import '{rel_imp}';")

    index_css.write_text("\n".join(index_lines) + "\n", encoding="utf-8")
    generated.append(str(index_css.relative_to(root)))

    return generated


def configure_project_themes(
    root: Path,
    folder_name: str,
    primary_raw: str,
    modes_raw: str = "both",
    theme_policy: Optional[str] = None
) -> Dict[str, Any]:
    if folder_name not in ALLOWED_FOLDER_NAMES:
        return {
            "status": "error",
            "code": "INVALID_FOLDER_NAME",
            "message": f"Folder name must be strictly 'styles' or 'themes' (received '{folder_name}')."
        }

    primary_id = primary_raw.strip().lower()
    if primary_id not in ALLOWED_THEMES and (theme_policy or "") != "multi-theme":
        return {
            "status": "error",
            "code": "INVALID_PRIMARY_THEME",
            "message": f"Primary reference theme must be 'light' or 'dark' (received '{primary_raw}')."
        }

    # Resolve selectable theme policy (explicit flag -> blueprint -> derived from --modes)
    bp_policy = None
    bp_path = root / ".agent" / "project-blueprint.json"
    if not theme_policy and bp_path.is_file():
        try:
            bp = json.loads(bp_path.read_text(encoding="utf-8"))
            cand = bp.get("design_preferences", {}).get("theme_policy")
            if cand in VALID_THEME_POLICIES:
                bp_policy = cand
        except Exception:
            pass

    mode_clean = modes_raw.strip().lower()
    resolved_policy = theme_policy or bp_policy
    if not resolved_policy:
        if mode_clean in ("dark", "dark-only"):
            resolved_policy = "dark-only"
        elif mode_clean in ("light", "light-only"):
            resolved_policy = "light-only"
        else:
            resolved_policy = "dual-os"

    if resolved_policy not in VALID_THEME_POLICIES:
        return {
            "status": "error",
            "code": "INVALID_THEME_POLICY",
            "message": f"Theme policy must be one of {VALID_THEME_POLICIES}."
        }

    if resolved_policy == "dark-only":
        enabled_themes = ["dark"]
        primary_id = "dark"
    elif resolved_policy == "light-only":
        enabled_themes = ["light"]
        primary_id = "light"
    elif resolved_policy == "multi-theme":
        enabled_themes = ["light", "dark"]
    else:  # dual-os
        if mode_clean in ("light", "light-only"):
            enabled_themes = ["light"]
            primary_id = "light"
            resolved_policy = "light-only"
        elif mode_clean in ("dark", "dark-only"):
            enabled_themes = ["dark"]
            primary_id = "dark"
            resolved_policy = "dark-only"
        else:
            enabled_themes = ["light", "dark"]

    presets = load_themes_presets().get("themes", {})
    workspaces = discover_ui_workspaces(root, folder_name=folder_name)
    created_files: List[str] = []

    for domain, info in workspaces.items():
        style_dir = root / info["master_dir"]
        for sf in REQUIRED_SUBFOLDERS:
            (style_dir / sf).mkdir(parents=True, exist_ok=True)

        for tf_name, tf_data in DEFAULT_TOKENS_FILES.items():
            tf_path = style_dir / "tokens" / tf_name
            if not tf_path.exists():
                tf_path.write_text(json.dumps(tf_data, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
                created_files.append(str(tf_path.relative_to(root)))

        for tid in enabled_themes:
            tpath = style_dir / "themes" / f"{tid}.json"
            if not tpath.exists() and tid in presets:
                tpath.write_text(json.dumps(presets[tid], indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
                created_files.append(str(tpath.relative_to(root)))

        compiled = compile_domain_styles(root, style_dir, primary_id, enabled_themes)
        created_files.extend(compiled)

    both_active = ("light" in enabled_themes and "dark" in enabled_themes)
    config_payload = {
        "schema_version": "2.2.0",
        "configured_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "canonical_folder_name": folder_name,
        "theme_policy": resolved_policy,
        "required_subfolders": REQUIRED_SUBFOLDERS,
        "primary_theme": primary_id,
        "enabled_themes": enabled_themes,
        "default_theme_behavior": "system" if both_active else enabled_themes[0],
        "os_auto_detection_enabled": both_active,
        "zero_hardcoding_enforced": True,
        "responsive_shield_enforced": True,
        "wcag_min_contrast": 4.5,
        "domains": list(workspaces.keys())
    }
    cpath = save_project_config(root, config_payload)

    return {
        "status": "configured",
        "config_path": str(cpath.relative_to(root)),
        "canonical_folder_name": folder_name,
        "theme_policy": resolved_policy,
        "primary_theme": primary_id,
        "enabled_themes": enabled_themes,
        "default_theme_behavior": config_payload["default_theme_behavior"],
        "os_auto_detection_enabled": both_active,
        "responsive_shield_enforced": True,
        "domains": list(workspaces.keys()),
        "files_provisioned": sorted(list(set(created_files)))
    }


def normalize_stray_stylesheets(root: Path) -> Dict[str, Any]:
    config = load_project_config(root) or {}
    folder_name = config.get("canonical_folder_name", "styles")
    workspaces = discover_ui_workspaces(root, folder_name=folder_name)
    migrated: List[Dict[str, str]] = []

    for domain, info in workspaces.items():
        droot = root if info["domain_root"] == "." else (root / info["domain_root"])
        canonical_style_dir = root / info["master_dir"]
        for sf in REQUIRED_SUBFOLDERS:
            (canonical_style_dir / sf).mkdir(parents=True, exist_ok=True)

        for dirpath, dirnames, filenames in os.walk(droot):
            dirnames[:] = [
                d for d in sorted(dirnames)
                if d not in IGNORED_DIRS and not d.startswith(".")
                and (Path(dirpath) / d) != canonical_style_dir
            ]
            curr_p = Path(dirpath)
            if canonical_style_dir in curr_p.parents or curr_p == canonical_style_dir:
                continue

            for fname in sorted(filenames):
                if not fname.lower().endswith(".css"):
                    continue
                src_css = curr_p / fname
                lower_name = fname.lower()
                if any(k in lower_name for k in ("reset", "global", "vars", "variable", "base")):
                    dest_sub = "base"
                elif any(k in lower_name for k in ("layout", "grid", "shell", "page", "responsive")):
                    dest_sub = "layouts"
                elif any(k in lower_name for k in ("util", "anim", "helper")):
                    dest_sub = "utilities"
                else:
                    dest_sub = "components"

                dest_css = canonical_style_dir / dest_sub / fname
                if dest_css.exists():
                    dest_css = canonical_style_dir / dest_sub / f"{curr_p.name}_{fname}"

                shutil.move(str(src_css), str(dest_css))
                migrated.append({
                    "domain": domain,
                    "from": str(src_css.relative_to(root)),
                    "to": str(dest_css.relative_to(root)),
                    "assigned_subfolder": dest_sub
                })

        if config:
            compile_domain_styles(
                root,
                canonical_style_dir,
                config.get("primary_theme", "dark"),
                config.get("enabled_themes", ["light", "dark"])
            )

    return {
        "status": "normalized",
        "canonical_folder_name": folder_name,
        "migrated_stylesheets_count": len(migrated),
        "migrations": migrated
    }


def scan_hardcoded_visuals(root: Path, max_findings: int = 80) -> Dict[str, Any]:
    config = load_project_config(root) or {}
    folder_name = config.get("canonical_folder_name", "styles")
    target_exts = {".tsx", ".jsx", ".vue", ".svelte", ".html", ".css", ".scss", ".ts", ".js", ".py"}

    patterns = [
        (
            "hardcoded_hex_color",
            re.compile(r"(?<![A-Za-z0-9_&])(#[0-9a-fA-F]{3,8})\b"),
            f"Replace raw hex color with a semantic CSS token from /{folder_name}/themes/ (e.g., var(--surface-card), var(--accent-primary), var(--ink-primary))."
        ),
        (
            "hardcoded_rgb_hsl_color",
            re.compile(r"\b((?:rgb|rgba|hsl|hsla)\s*\([^)]+\))"),
            f"Move raw RGB/HSL color literal into /{folder_name}/themes/light.json & dark.json and reference via var(--...)."
        ),
        (
            "inline_style_attribute",
            re.compile(r"\b(style\s*=\s*(?:\{\{[^}]+\}\}|[\"'][^\"']{4,120}[\"']))"),
            f"Move inline styles into a modular class inside /{folder_name}/components/ or /{folder_name}/layouts/."
        ),
        (
            "raw_tailwind_palette_class",
            re.compile(
                r"\b((?:bg|text|border|ring|from|to|via)-(?:slate|gray|zinc|neutral|stone|red|orange|amber|yellow|lime|green|emerald|teal|cyan|sky|blue|indigo|violet|purple|fuchsia|pink|rose)-[1-9]00)\b"
            ),
            f"Use semantic theme classes mapped in /{folder_name}/adapters/tailwind.theme.js (e.g., bg-surface-card, text-ink-primary, bg-accent-primary)."
        ),
    ]

    findings: List[Dict[str, Any]] = []
    files_scanned = 0

    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [
            d for d in sorted(dirnames)
            if d not in IGNORED_DIRS and not d.startswith(".")
        ]
        curr_p = Path(dirpath)
        for fname in sorted(filenames):
            fpath = curr_p / fname
            if fpath.suffix.lower() not in target_exts:
                continue
            rel_path = fpath.relative_to(root).as_posix()

            if f"{folder_name}/base/variables.css" in rel_path or f"{folder_name}/adapters/" in rel_path:
                continue
            if any(k in fname.lower() for k in (".test.", ".spec.", ".min.", "tailwind.config", "vite.config")):
                continue

            files_scanned += 1
            try:
                lines = fpath.read_text(encoding="utf-8", errors="ignore").splitlines()
            except Exception:
                continue

            for idx, line in enumerate(lines, start=1):
                stripped = line.strip()
                if stripped.startswith(("//", "/*", "*", "#", "<!--")):
                    continue

                for pat_name, regex, remediation in patterns:
                    if f"{folder_name}/" in rel_path and pat_name in ("inline_style_attribute", "raw_tailwind_palette_class"):
                        continue
                    for m in regex.finditer(stripped):
                        findings.append({
                            "file": rel_path,
                            "line": idx,
                            "violation": pat_name,
                            "detected_value": m.group(1),
                            "remediation": remediation
                        })
                        if len(findings) >= max_findings:
                            break
                    if len(findings) >= max_findings:
                        break
                if len(findings) >= max_findings:
                    break
            if len(findings) >= max_findings:
                break

    return {
        "status": "clean" if not findings else "hardcoded_visuals_detected",
        "files_scanned": files_scanned,
        "findings_count": len(findings),
        "findings": findings
    }


def scan_responsive_compliance(root: Path, max_findings: int = 80) -> Dict[str, Any]:
    """
    Deterministic 100% Responsive Scanner (--scan-responsive).
    Audits HTML, JSX/TSX, Vue, Svelte, Astro, and CSS/SCSS files for mobile/tablet/desktop traps:
    1. Missing <meta name="viewport" content="width=device-width, initial-scale=1.0"> in HTML entry documents,
       or accessibility-breaking 'user-scalable=no' / 'maximum-scale=1'.
    2. Fixed pixel widths ('width: 600px', 'min-width: 500px' where px > 320) instead of fluid 'min(100%, Xpx)' or 'max-width'.
    3. Rigid multi-column grids ('grid-template-columns: 300px 400px' or non-mobile-first 'grid-cols-3' without 'grid-cols-1 md:grid-cols-3').
    4. Viewport traps ('100vh' instead of '100dvh'/'100svh', or 'width: 100vw').
    5. Unwrapped '<table>' elements lacking '.table-responsive' or 'overflow-x-auto'.
    6. Hardcoded pixel heading font sizes ('font-size: 32px' where px >= 20) instead of 'clamp()' / 'var(--font-size-*)'.
    """
    config = load_project_config(root) or {}
    folder_name = config.get("canonical_folder_name", "styles")
    target_exts = {".html", ".tsx", ".jsx", ".vue", ".svelte", ".astro", ".css", ".scss"}

    re_fixed_width = re.compile(r"(?<![a-zA-Z-])(?:width|min-width)\s*:\s*([3-9]\d{2}|\d{4,})px\b")
    re_rigid_px_grid = re.compile(r"grid-template-columns\s*:\s*\d+px\s+\d+px")
    re_unprefixed_tw_grid = re.compile(r'(?:class|className)\s*=\s*["\'][^"\']*(?<![a-z0-9]:)\b(grid-cols-(?:[3-9]|1[0-2]))\b[^"\']*["\']')
    re_100vh = re.compile(r"\b(?:height|min-height|max-height)\s*:\s*100vh\b|\b(?:h-screen|min-h-screen)\b")
    re_100vw = re.compile(r"\b(?:width|min-width)\s*:\s*100vw\b|\bw-screen\b")
    re_px_fontsize = re.compile(r"\bfont-size\s*:\s*([2-9]\d|\d{3,})px\b")
    re_zoom_lock = re.compile(r"user-scalable\s*=\s*no|maximum-scale\s*=\s*1(?:\.0)?\b", re.IGNORECASE)

    findings: List[Dict[str, Any]] = []
    files_scanned = 0

    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [
            d for d in sorted(dirnames)
            if d not in IGNORED_DIRS and not d.startswith(".")
        ]
        curr_p = Path(dirpath)
        for fname in sorted(filenames):
            fpath = curr_p / fname
            ext = fpath.suffix.lower()
            if ext not in target_exts:
                continue
            rel_path = fpath.relative_to(root).as_posix()

            if f"{folder_name}/base/variables.css" in rel_path or f"{folder_name}/adapters/" in rel_path:
                continue
            if any(k in fname.lower() for k in (".test.", ".spec.", ".min.")):
                continue

            files_scanned += 1
            try:
                content = fpath.read_text(encoding="utf-8", errors="ignore")
                lines = content.splitlines()
            except Exception:
                continue

            # Check 1: Full HTML entry documents must declare a responsive viewport meta tag
            if ext == ".html" and "<head" in content.lower():
                if not re.search(r'<meta[^>]+name=["\']viewport["\'][^>]*>', content, re.IGNORECASE):
                    findings.append({
                        "file": rel_path,
                        "line": 1,
                        "violation": "missing_viewport_meta",
                        "detected_value": "<head> without <meta name=\"viewport\">",
                        "remediation": "Add <meta name=\"viewport\" content=\"width=device-width, initial-scale=1.0\" /> inside <head>."
                    })
                m_zoom = re_zoom_lock.search(content)
                if m_zoom:
                    findings.append({
                        "file": rel_path,
                        "line": 1,
                        "violation": "accessibility_zoom_locked",
                        "detected_value": m_zoom.group(0),
                        "remediation": "Remove user-scalable=no and maximum-scale=1 so mobile users can pinch-to-zoom."
                    })

            # Check 5: Unwrapped <table> in markup files without .table-responsive or overflow-x-auto
            if ext in {".html", ".tsx", ".jsx", ".vue", ".svelte", ".astro"} and "<table" in content:
                if "table-responsive" not in content and "overflow-x-auto" not in content and "overflow-x: auto" not in content:
                    for idx, l in enumerate(lines, start=1):
                        if "<table" in l:
                            findings.append({
                                "file": rel_path,
                                "line": idx,
                                "violation": "unwrapped_table_overflow",
                                "detected_value": "<table> without .table-responsive wrapper",
                                "remediation": "Wrap <table> inside <div class=\"table-responsive\"> to prevent mobile horizontal page overflow."
                            })
                            break

            # Line-by-line responsive checks
            for idx, line in enumerate(lines, start=1):
                stripped = line.strip()
                if stripped.startswith(("//", "/*", "*", "<!--")):
                    continue

                m_fw = re_fixed_width.search(stripped)
                if m_fw and "max-width" not in stripped and "@media" not in stripped:
                    findings.append({
                        "file": rel_path,
                        "line": idx,
                        "violation": "fixed_pixel_width_trap",
                        "detected_value": m_fw.group(0),
                        "remediation": f"Replace fixed width '{m_fw.group(0)}' with fluid 'width: min(100%, {m_fw.group(1)}px)' or 'max-width: {m_fw.group(1)}px; width: 100%'."
                    })

                m_grid = re_rigid_px_grid.search(stripped)
                if m_grid:
                    findings.append({
                        "file": rel_path,
                        "line": idx,
                        "violation": "rigid_multi_column_grid",
                        "detected_value": m_grid.group(0),
                        "remediation": "Use fluid 'repeat(auto-fit, minmax(min(100%, 18rem), 1fr))' or collapse columns under @media (max-width: 768px)."
                    })

                m_tw_grid = re_unprefixed_tw_grid.search(stripped)
                if m_tw_grid:
                    col_cls = m_tw_grid.group(1)
                    if not re.search(r"\b(?:sm|md|lg|xl):grid-cols-", stripped):
                        findings.append({
                            "file": rel_path,
                            "line": idx,
                            "violation": "non_mobile_first_tailwind_grid",
                            "detected_value": col_cls,
                            "remediation": f"Use mobile-first grid classes: 'grid-cols-1 md:{col_cls}' so mobile screens stack cleanly."
                        })

                m_vh = re_100vh.search(stripped)
                if m_vh:
                    findings.append({
                        "file": rel_path,
                        "line": idx,
                        "violation": "legacy_100vh_mobile_clip",
                        "detected_value": m_vh.group(0),
                        "remediation": "Use '100dvh' / '100svh' (or '.full-viewport-stage' / 'min-h-dvh') to prevent clipping behind mobile browser address bars."
                    })

                m_vw = re_100vw.search(stripped)
                if m_vw:
                    findings.append({
                        "file": rel_path,
                        "line": idx,
                        "violation": "horizontal_overflow_100vw",
                        "detected_value": m_vw.group(0),
                        "remediation": "Replace '100vw' / 'w-screen' with 'width: 100%' to prevent horizontal scrollbars."
                    })

                m_fs = re_px_fontsize.search(stripped)
                if m_fs:
                    findings.append({
                        "file": rel_path,
                        "line": idx,
                        "violation": "fixed_pixel_heading_fontsize",
                        "detected_value": m_fs.group(0),
                        "remediation": "Replace fixed pixel font-size with fluid 'var(--font-size-xl)' / 'var(--font-size-hero)' or 'clamp()'."
                    })

                if len(findings) >= max_findings:
                    break
            if len(findings) >= max_findings:
                break

    return {
        "status": "clean" if not findings else "responsive_violations_detected",
        "files_scanned": files_scanned,
        "findings_count": len(findings),
        "findings": findings
    }


def scan_motion_polish(root: Path, max_findings: int = 80) -> Dict[str, Any]:
    """
    Deterministic 60fps UX Motion & Anti-Glitch Scanner (--scan-motion).
    Aesthetic- and UI-library-agnostic. Audits source files for 5 rendering & visual stability traps:
    1. transition_all_glitch: 'transition: all' or Tailwind 'transition-all' (causes hydration flicker & layout thrashing).
    2. non_compositor_layout_animation: animating CPU-bound layout properties (width, height, top, left, right, bottom, margin, padding)
       instead of 60fps GPU compositor properties (transform, opacity).
    3. sluggish_transition_duration: interactive UI transition durations > 400ms (500ms-2000ms or >= 0.5s).
    4. robotic_linear_spatial_easing: using 'linear' easing on spatial transform transitions instead of natural curves.
    5. unreserved_image_cls_pop_in: <img> tags lacking explicit width/height or aspect-ratio reservation (causes CLS layout jumps).
    """
    config = load_project_config(root) or {}
    folder_name = config.get("canonical_folder_name", "styles")
    target_exts = {".html", ".tsx", ".jsx", ".vue", ".svelte", ".astro", ".css", ".scss"}

    re_transition_all = re.compile(r"\btransition\s*:\s*all\b|\btransition-all\b")
    re_layout_transition = re.compile(
        r"\btransition(?:-property)?\s*:[^;{}]*\b(width|height|top|left|right|bottom|margin|padding)\b"
    )
    re_sluggish_ms = re.compile(
        r"\btransition(?:-duration)?\s*:[^;{}]*\b([4-9]\d{2}|[1-9]\d{3,})ms\b"
    )
    re_sluggish_sec = re.compile(
        r"\btransition(?:-duration)?\s*:[^;{}]*\b(0\.[5-9]\d*|[1-9](?:\.\d+)?)s\b"
    )
    re_linear_spatial = re.compile(
        r"\btransition\s*:[^;{}]*\btransform\b[^;{}]*\blinear\b"
    )
    re_img_tag = re.compile(r"<img\b([^>]+)>", re.IGNORECASE)

    findings: List[Dict[str, Any]] = []
    files_scanned = 0

    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [
            d for d in sorted(dirnames)
            if d not in IGNORED_DIRS and not d.startswith(".")
        ]
        curr_p = Path(dirpath)
        for fname in sorted(filenames):
            fpath = curr_p / fname
            ext = fpath.suffix.lower()
            if ext not in target_exts:
                continue
            rel_path = fpath.relative_to(root).as_posix()

            if f"{folder_name}/base/variables.css" in rel_path or f"{folder_name}/adapters/" in rel_path:
                continue
            if any(k in fname.lower() for k in (".test.", ".spec.", ".min.")):
                continue

            files_scanned += 1
            try:
                lines = fpath.read_text(encoding="utf-8", errors="ignore").splitlines()
            except Exception:
                continue

            for idx, line in enumerate(lines, start=1):
                stripped = line.strip()
                if stripped.startswith(("//", "/*", "*", "<!--")):
                    continue

                m_all = re_transition_all.search(stripped)
                if m_all:
                    findings.append({
                        "file": rel_path,
                        "line": idx,
                        "violation": "transition_all_glitch",
                        "detected_value": m_all.group(0),
                        "remediation": "Never use 'transition: all' or 'transition-all' (triggers hydration flicker and layout thrashing). Declare explicit GPU compositor properties: 'transition: transform var(--duration-fast) var(--easing-out), opacity var(--duration-fast) var(--easing-out)'."
                    })

                m_lay = re_layout_transition.search(stripped)
                if m_lay:
                    findings.append({
                        "file": rel_path,
                        "line": idx,
                        "violation": "non_compositor_layout_animation",
                        "detected_value": m_lay.group(0),
                        "remediation": f"Animating layout property '{m_lay.group(1)}' forces main-thread CPU reflow/repaint on every frame. Animate 60fps GPU compositor properties ('transform: translate3d/scale', 'opacity') instead."
                    })

                m_ms = re_sluggish_ms.search(stripped)
                m_sec = re_sluggish_sec.search(stripped)
                if m_ms or m_sec:
                    val = m_ms.group(0) if m_ms else m_sec.group(0)
                    findings.append({
                        "file": rel_path,
                        "line": idx,
                        "violation": "sluggish_transition_duration",
                        "detected_value": val,
                        "remediation": "Keep interactive UI transitions under 300ms-350ms using var(--duration-fast) (150ms) or var(--duration-normal) (220ms) for responsive 60fps feedback."
                    })

                m_lin = re_linear_spatial.search(stripped)
                if m_lin:
                    findings.append({
                        "file": rel_path,
                        "line": idx,
                        "violation": "robotic_linear_spatial_easing",
                        "detected_value": m_lin.group(0),
                        "remediation": "Replace 'linear' spatial easing with natural deceleration curves from tokens/motion-elevation.json: var(--easing-out) or var(--easing-standard)."
                    })

                if ext in {".html", ".tsx", ".jsx", ".vue", ".svelte", ".astro"} and "<img" in stripped.lower():
                    for m_img in re_img_tag.finditer(stripped):
                        attrs = m_img.group(1).lower()
                        has_dims = ("width=" in attrs and "height=" in attrs) or ("aspect-" in attrs) or ("aspect-ratio" in attrs)
                        if not has_dims:
                            findings.append({
                                "file": rel_path,
                                "line": idx,
                                "violation": "unreserved_image_cls_pop_in",
                                "detected_value": m_img.group(0)[:80],
                                "remediation": "Specify explicit 'width' and 'height' attributes or an 'aspect-ratio' class on <img> to prevent spontaneous layout jumps (CLS pop-in) when media finishes loading."
                            })

                if len(findings) >= max_findings:
                    break
            if len(findings) >= max_findings:
                break

    return {
        "status": "clean" if not findings else "motion_polish_violations_detected",
        "files_scanned": files_scanned,
        "findings_count": len(findings),
        "findings": findings
    }


def audit_domain_themes(
    root: Path,
    style_dir: Path,
    primary_theme: str,
    enabled_themes: List[str],
    min_contrast: float = 4.5,
    theme_policy: str = "dual-os"
) -> Dict[str, Any]:
    missing_subfolders = [sf for sf in REQUIRED_SUBFOLDERS if not (style_dir / sf).is_dir()]
    responsive_css_present = (style_dir / "layouts" / "responsive.css").exists()
    themes_dir = style_dir / "themes"
    primary_file = themes_dir / f"{primary_theme}.json"

    if not primary_file.exists():
        return {
            "status": "missing_primary_theme",
            "message": f"Primary theme file '{primary_file.relative_to(root)}' does not exist."
        }

    discovered_ids = [f.stem for f in sorted(themes_dir.glob("*.json"))]
    if theme_policy == "multi-theme":
        extra_unauthorized = []
        themes_to_audit = sorted(list(set(enabled_themes) | set(discovered_ids)))
    elif theme_policy in ("dark-only", "light-only"):
        allowed_single = ["dark"] if theme_policy == "dark-only" else ["light"]
        extra_unauthorized = []
        themes_to_audit = allowed_single
    else:
        extra_unauthorized = [
            f.name for f in sorted(themes_dir.glob("*.json"))
            if f.stem not in ALLOWED_THEMES
        ]
        themes_to_audit = enabled_themes

    try:
        primary_raw = json.loads(primary_file.read_text(encoding="utf-8"))
        primary_tokens = flatten_dict(primary_raw.get("tokens", primary_raw))
    except Exception as e:
        return {"status": "invalid_primary_json", "message": str(e)}

    discrepancies: Dict[str, Any] = {}
    theme_progress: Dict[str, Any] = {}

    for tid in themes_to_audit:
        tfile = themes_dir / f"{tid}.json"
        if not tfile.exists():
            discrepancies[tid] = {
                "file_missing": True,
                "missing_or_empty_tokens": primary_tokens,
                "contrast_failures": []
            }
            theme_progress[tid] = {
                "file_exists": False,
                "valid_tokens": 0,
                "total_required": len(primary_tokens),
                "completion_pct": 0.0,
                "wcag_contrast_pass": False
            }
            continue

        try:
            traw = json.loads(tfile.read_text(encoding="utf-8"))
            ttokens = flatten_dict(traw.get("tokens", traw))
        except Exception:
            ttokens = {}

        missing_or_empty: Dict[str, str] = {}
        for k, base_v in primary_tokens.items():
            if k not in ttokens or not str(ttokens[k]).strip():
                missing_or_empty[k] = base_v

        contrast_failures: List[Dict[str, Any]] = []
        bg_hex = ttokens.get("surface.background", "")
        card_hex = ttokens.get("surface.card", "")
        ink_primary_hex = ttokens.get("ink.primary", "")

        for surf_label, surf_hex in [("surface.background", bg_hex), ("surface.card", card_hex)]:
            ratio = calculate_contrast_ratio(surf_hex, ink_primary_hex)
            if ratio is not None and ratio < min_contrast:
                contrast_failures.append({
                    "pair": f"{surf_label} ({surf_hex}) vs ink.primary ({ink_primary_hex})",
                    "contrast_ratio": ratio,
                    "required_min": min_contrast
                })

        valid_count = max(0, len(primary_tokens) - len(missing_or_empty))
        pct = round((valid_count / len(primary_tokens)) * 100.0, 2) if primary_tokens else 100.0

        theme_progress[tid] = {
            "file_exists": True,
            "valid_tokens": valid_count,
            "total_required": len(primary_tokens),
            "completion_pct": pct,
            "wcag_contrast_pass": len(contrast_failures) == 0
        }

        if missing_or_empty or contrast_failures:
            discrepancies[tid] = {
                "file_missing": False,
                "missing_count": len(missing_or_empty),
                "missing_or_empty_tokens": missing_or_empty,
                "contrast_failures": contrast_failures
            }

    status_ok = (
        (not discrepancies)
        and (not missing_subfolders)
        and (not extra_unauthorized)
        and responsive_css_present
    )
    return {
        "status": "synced" if status_ok else "action_required",
        "missing_subfolders": missing_subfolders,
        "responsive_css_present": responsive_css_present,
        "unauthorized_extra_themes": extra_unauthorized,
        "primary_theme": primary_theme,
        "enabled_themes": enabled_themes,
        "total_primary_tokens": len(primary_tokens),
        "theme_progress": theme_progress,
        "discrepancies": discrepancies
    }


def run_full_audit(root: Path, skip_code_scans: bool = False) -> Tuple[int, Dict[str, Any]]:
    config = load_project_config(root)
    if not config:
        return 1, {
            "status": "configuration_required",
            "message": (
                "theme-style-governor is not configured yet. "
                "Prompt the user to choose: (1) Master folder name ('styles' or 'themes'), "
                "(2) Supported modes ('both' [light + dark with automatic OS detection], 'light', or 'dark'), "
                "and (3) Primary reference theme ('dark' or 'light'), then run --configure."
            ),
            "allowed_folder_names": list(ALLOWED_FOLDER_NAMES),
            "allowed_themes": list(ALLOWED_THEMES)
        }

    folder_name = config.get("canonical_folder_name", "styles")
    primary_theme = config["primary_theme"]
    theme_policy = config.get("theme_policy", "dual-os")
    enabled_themes = config.get("enabled_themes", ["light", "dark"])
    if theme_policy == "dark-only":
        enabled_themes = ["dark"]
    elif theme_policy == "light-only":
        enabled_themes = ["light"]
    min_contrast = float(config.get("wcag_min_contrast", 4.5))

    workspaces = discover_ui_workspaces(root, folder_name=folder_name)
    overall: Dict[str, Any] = {}
    all_ok = True

    for domain, info in workspaces.items():
        style_dir = root / info["master_dir"]
        rep = audit_domain_themes(
            root, style_dir, primary_theme, enabled_themes,
            min_contrast=min_contrast, theme_policy=theme_policy
        )
        if rep.get("status") != "synced":
            all_ok = False
        overall[domain] = {
            "master_dir": info["master_dir"],
            "report": rep
        }

    hardcoded_rep = scan_hardcoded_visuals(root) if not skip_code_scans else None
    responsive_rep = scan_responsive_compliance(root) if not skip_code_scans else None
    motion_rep = scan_motion_polish(root) if not skip_code_scans else None

    hardcoded_ok = (not hardcoded_rep) or (hardcoded_rep["status"] == "clean")
    responsive_ok = (not responsive_rep) or (responsive_rep["status"] == "clean")
    motion_ok = (not motion_rep) or (motion_rep["status"] == "clean")

    final_ok = all_ok and hardcoded_ok and responsive_ok and motion_ok
    payload = {
        "status": "synced" if final_ok else "action_required",
        "canonical_folder_name": folder_name,
        "theme_policy": theme_policy,
        "primary_theme": primary_theme,
        "enabled_themes": enabled_themes,
        "default_theme_behavior": config.get("default_theme_behavior", "system"),
        "os_auto_detection_enabled": config.get("os_auto_detection_enabled", True),
        "responsive_shield_enforced": True,
        "motion_polish_shield_enforced": True,
        "workspaces": overall
    }
    if hardcoded_rep is not None:
        payload["hardcoded_scan"] = hardcoded_rep
    if responsive_rep is not None:
        payload["responsive_scan"] = responsive_rep
    if motion_rep is not None:
        payload["motion_scan"] = motion_rep

    return (0 if final_ok else 1), payload


def get_theme_diff(root: Path, domain_target: str, theme_id: str) -> Dict[str, Any]:
    if theme_id not in ALLOWED_THEMES:
        return {"status": "error", "message": f"Target theme must be 'light' or 'dark' (received '{theme_id}')."}
    config = load_project_config(root)
    if not config:
        return {"status": "error", "message": "Project not configured. Run --configure first."}

    folder_name = config.get("canonical_folder_name", "styles")
    primary_theme = config["primary_theme"]
    workspaces = discover_ui_workspaces(root, folder_name=folder_name)
    matched = workspaces.get(domain_target) or (next(iter(workspaces.values())) if len(workspaces) == 1 else None)
    if not matched:
        return {"status": "error", "message": f"Domain '{domain_target}' not found."}

    style_dir = root / matched["master_dir"]
    rep = audit_domain_themes(root, style_dir, primary_theme, config.get("enabled_themes", ["light", "dark"]))
    disc = rep.get("discrepancies", {}).get(theme_id, {})

    return {
        "status": "diff_ready",
        "domain": matched["domain"],
        "master_dir": matched["master_dir"],
        "primary_theme": primary_theme,
        "target_theme": theme_id,
        "missing_or_empty_tokens": disc.get("missing_or_empty_tokens", {}),
        "contrast_failures": disc.get("contrast_failures", [])
    }


def apply_theme_patch(root: Path, domain_target: str, theme_id: str, patch_json_or_path: str) -> Dict[str, Any]:
    if theme_id not in ALLOWED_THEMES:
        return {"status": "error", "message": f"Target theme must be 'light' or 'dark' (received '{theme_id}')."}
    config = load_project_config(root)
    if not config:
        return {"status": "error", "message": "Project not configured. Run --configure first."}

    folder_name = config.get("canonical_folder_name", "styles")
    workspaces = discover_ui_workspaces(root, folder_name=folder_name)
    matched = workspaces.get(domain_target) or (next(iter(workspaces.values())) if len(workspaces) == 1 else None)
    if not matched:
        return {"status": "error", "message": f"Domain '{domain_target}' not found."}

    style_dir = root / matched["master_dir"]
    tfile = style_dir / "themes" / f"{theme_id}.json"

    cpath = Path(patch_json_or_path)
    raw_patch = cpath.read_text(encoding="utf-8") if (cpath.exists() and cpath.is_file()) else patch_json_or_path
    try:
        patch_flat = flatten_dict(json.loads(raw_patch))
    except Exception as e:
        return {"status": "error", "message": f"Invalid JSON patch: {e}"}

    if tfile.exists():
        try:
            existing_raw = json.loads(tfile.read_text(encoding="utf-8"))
        except Exception:
            existing_raw = {"id": theme_id, "mode": theme_id, "tokens": {}}
    else:
        existing_raw = {"id": theme_id, "mode": theme_id, "tokens": {}}

    existing_tokens = flatten_dict(existing_raw.get("tokens", existing_raw))
    existing_tokens.update(patch_flat)
    existing_raw["tokens"] = unflatten_dict(existing_tokens)

    tfile.write_text(json.dumps(existing_raw, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    compiled = compile_domain_styles(
        root,
        style_dir,
        config["primary_theme"],
        config.get("enabled_themes", ["light", "dark"])
    )

    return {
        "status": "applied",
        "domain": matched["domain"],
        "theme_file": str(tfile.relative_to(root)),
        "tokens_updated": len(patch_flat),
        "recompiled_artifacts": compiled
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Deterministic Universal Theme, Style, 100%% Responsive & 60fps Motion Governor v2.2.0"
    )
    parser.add_argument("--root", type=str, default=".", help="Project root path")
    parser.add_argument("--list-themes", action="store_true", help="List the official light and dark presets")
    parser.add_argument("--configure", action="store_true", help="Configure master folder ('styles' or 'themes'), policy, modes, and primary reference theme")
    parser.add_argument("--folder-name", type=str, default="styles", choices=["styles", "themes"], help="Canonical visual root folder name ('styles' or 'themes')")
    parser.add_argument("--modes", type=str, default="both", choices=["both", "light", "dark"], help="Enable 'both' (light + dark with OS auto-detect), 'light', or 'dark'")
    parser.add_argument("--theme-policy", type=str, default=None, choices=list(VALID_THEME_POLICIES), help="Selectable theme policy: dual-os | dark-only | light-only | multi-theme")
    parser.add_argument("--primary", type=str, default="dark", choices=["light", "dark"], help="Primary reference theme ID ('light' or 'dark')")
    parser.add_argument("--normalize-dirs", action="store_true", help="Migrate stray .css files into canonical subfolders")
    parser.add_argument("--scan-hardcoded", action="store_true", help="Scan source files for hardcoded colors, inline styles, or raw Tailwind palettes")
    parser.add_argument("--scan-responsive", action="store_true", help="Scan source files for mobile/tablet/desktop responsive traps")
    parser.add_argument("--scan-motion", action="store_true", help="Scan source files for 60fps motion violations, transition:all, non-compositor layout animations, and CLS pop-in traps")
    parser.add_argument("--audit", action="store_true", help="Full audit: 100%% light/dark parity, WCAG contrast, zero hardcoded visuals, 100%% responsive compliance, and 60fps motion polish")
    parser.add_argument("--skip-code-scans", action="store_true", help="In --audit, only check JSON theme token dictionaries")
    parser.add_argument("--compile", action="store_true", help="Compile tokens/ and themes/ JSON files into variables.css, responsive.css, animations.css, and adapters")
    parser.add_argument("--get-diff", action="store_true", help="Extract missing tokens or contrast failures for 'light' or 'dark'")
    parser.add_argument("--apply-patch", type=str, help="Inject JSON token patch into 'light' or 'dark' and recompile CSS")
    parser.add_argument("--env", type=str, default="root", help="Target workspace domain (e.g., root, frontend, web, desktop)")
    parser.add_argument("--target", type=str, choices=["light", "dark"], help="Target theme ID ('light' or 'dark')")

    args = parser.parse_args()
    root = Path(args.root).resolve()

    if args.list_themes:
        print(json.dumps(load_themes_presets(), indent=2, ensure_ascii=False))
        return 0

    if args.configure:
        res = configure_project_themes(
            root,
            folder_name=args.folder_name,
            primary_raw=args.primary,
            modes_raw=args.modes,
            theme_policy=args.theme_policy
        )
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0 if res.get("status") == "configured" else 1

    if args.normalize_dirs:
        print(json.dumps(normalize_stray_stylesheets(root), indent=2, ensure_ascii=False))
        return 0

    if args.scan_hardcoded:
        res = scan_hardcoded_visuals(root)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0 if res["status"] == "clean" else 1

    if args.scan_responsive:
        res = scan_responsive_compliance(root)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0 if res["status"] == "clean" else 1

    if args.scan_motion:
        res = scan_motion_polish(root)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0 if res["status"] == "clean" else 1

    if args.compile:
        config = load_project_config(root)
        if not config:
            print(json.dumps({"status": "error", "message": "Run --configure first."}))
            return 1
        folder_name = config.get("canonical_folder_name", "styles")
        workspaces = discover_ui_workspaces(root, folder_name=folder_name)
        compiled_all = []
        for _, info in workspaces.items():
            compiled_all.extend(
                compile_domain_styles(
                    root,
                    root / info["master_dir"],
                    config["primary_theme"],
                    config.get("enabled_themes", ["light", "dark"])
                )
            )
        print(json.dumps({"status": "compiled", "artifacts": compiled_all}, indent=2, ensure_ascii=False))
        return 0

    if args.audit:
        code, res = run_full_audit(root, skip_code_scans=args.skip_code_scans)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return code

    if args.get_diff:
        if not args.target:
            print(json.dumps({"status": "error", "message": "--target [light|dark] is required with --get-diff"}))
            return 1
        print(json.dumps(get_theme_diff(root, args.env, args.target), indent=2, ensure_ascii=False))
        return 0

    if args.apply_patch:
        if not args.target:
            print(json.dumps({"status": "error", "message": "--target [light|dark] is required with --apply-patch"}))
            return 1
        res = apply_theme_patch(root, args.env, args.target, args.apply_patch)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0 if res.get("status") == "applied" else 1

    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
