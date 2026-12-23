#!/usr/bin/env python3
"""
Deterministic Project Architect, Multi-Device Template & Grill-Me Decision Engine (v2.1.0).
Universal, User-Choice Agnostic scaffolder & blueprint governor.

Subsystems:
1. Codebase-First Inspector & Installed Governor Detector (--inspect)
2. Grill-Me Decision-Tree Frontier Generator with Recommended Answers (--grill-tree)
3. Polyglot & Brand-Agnostic Project Scaffolder (--scaffold)
4. Dynamic Ecosystem Handshake (optional i18n-governor & theme-style-governor)
5. Non-Destructive Adaptation & Integration Retrofitter (modes: new | adaptation | integration)
6. Architectural Doctor & Blueprint Memory (.agent/project-blueprint.json) (--doctor)
"""
import argparse
import json
import os
import re
import subprocess
import sys
from datetime import datetime, timezone
from pathlib import Path
from typing import Any, Dict, List, Optional, Set, Tuple

VALID_LIFECYCLE_MODES = ("new", "adaptation", "integration")
VALID_PROJECT_TYPES = ("website", "webapp", "mobile_app", "desktop_app", "api_backend", "hybrid_ecosystem")
VALID_DEVICES = ("phone", "tablet", "desktop", "tv", "watch")
VALID_LICENSES = ("MIT", "Apache-2.0", "GPL-3.0", "BSD-3-Clause", "Proprietary", "Custom")
SUPPORTED_LANGUAGES = (
    "typescript", "javascript", "python", "go", "rust", "csharp", "java",
    "kotlin", "swift", "dart", "php", "ruby", "elixir", "cpp", "zig", "custom"
)
VALID_MANIFESTS = (
    "auto", "package.json", "pyproject.toml", "Cargo.toml", "go.mod",
    "pubspec.yaml", "composer.json", "version.txt", "none"
)
VALID_THEME_POLICIES = ("dual-os", "dark-only", "light-only", "multi-theme")
DEFAULT_CAPABILITIES: Dict[str, bool] = {
    "i18n": True,
    "theming": True,
    "database": False,
    "api": False,
    "mcp": False,
    "cli": False,
    "ci_cd": False,
}

SKILL_SEARCH_PATHS = [
    "skills",
    ".agent/skills",
    ".agents/skills",
    ".claude/skills",
]


def load_templates_catalog() -> Dict[str, Any]:
    tpath = Path(__file__).resolve().parent.parent / "assets" / "repo-templates.json"
    if tpath.exists():
        try:
            return json.loads(tpath.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {"version": "2.0.0", "project_types": {}, "device_overlays": {}}


def run_cmd(root: Path, args: List[str]) -> Tuple[int, str, str]:
    res = subprocess.run(
        args,
        cwd=str(root),
        capture_output=True,
        text=True,
        errors="replace"
    )
    return res.returncode, res.stdout.strip(), res.stderr.strip()


def find_governor_script(root: Path, skill_name: str, script_name: str) -> Optional[Path]:
    """
    Locates a sibling governor script either inside the target project,
    the parent skill cluster, or user home skill directories.
    """
    candidates: List[Path] = []
    # 1. Inside target repository
    for prefix in SKILL_SEARCH_PATHS:
        candidates.append(root / prefix / skill_name / "scripts" / script_name)
    # 2. Sibling to this script's own skill directory
    own_skills_root = Path(__file__).resolve().parent.parent.parent
    candidates.append(own_skills_root / skill_name / "scripts" / script_name)
    # 3. Global home directories
    home = Path.home()
    candidates.append(home / ".agent" / "skills" / skill_name / "scripts" / script_name)
    candidates.append(home / ".claude" / "skills" / skill_name / "scripts" / script_name)

    for c in candidates:
        if c.exists() and c.is_file():
            return c
    return None


def detect_ecosystem_governors(root: Path) -> Dict[str, Any]:
    i18n_script = find_governor_script(root, "i18n-governor", "i18n_manager.py")
    theme_script = find_governor_script(root, "theme-style-governor", "theme_manager.py")
    semver_script = find_governor_script(root, "semver-governor", "semver_bump.py")
    vsync_script = find_governor_script(root, "version-sync", "sync_version.py")
    rgraph_script = find_governor_script(root, "repo-graph-index", "repo_graph.py")

    i18n_cfg = root / ".agent" / "i18n-config.json"
    theme_cfg = root / ".agent" / "theme-style-config.json"

    return {
        "i18n_governor": {
            "detected": i18n_script is not None or i18n_cfg.exists(),
            "script_path": str(i18n_script) if i18n_script else None,
            "configured": i18n_cfg.exists(),
            "config": json.loads(i18n_cfg.read_text(encoding="utf-8")) if i18n_cfg.exists() else None
        },
        "theme_style_governor": {
            "detected": theme_script is not None or theme_cfg.exists(),
            "script_path": str(theme_script) if theme_script else None,
            "configured": theme_cfg.exists(),
            "config": json.loads(theme_cfg.read_text(encoding="utf-8")) if theme_cfg.exists() else None
        },
        "semver_governor": {
            "detected": semver_script is not None,
            "script_path": str(semver_script) if semver_script else None
        },
        "version_sync": {
            "detected": vsync_script is not None,
            "script_path": str(vsync_script) if vsync_script else None
        },
        "repo_graph_index": {
            "detected": rgraph_script is not None,
            "script_path": str(rgraph_script) if rgraph_script else None
        }
    }


def resolve_root_file(root: Path, canonical_name: str) -> Path:
    """
    Case-insensitive resolution for root governance files (e.g., README.md vs readme.md,
    CHANGELOG.md vs changelog.md, CHANGELOG-dev.md vs changelog-dev.md).
    Returns the existing file on disk if found, otherwise defaults to uppercase `canonical_name`.
    """
    if root.is_dir():
        target_low = canonical_name.lower()
        exact = root / canonical_name
        if exact.exists():
            return exact
        for entry in sorted(root.iterdir(), key=lambda p: p.name):
            if entry.is_file() and entry.name.lower() == target_low:
                return entry
    return root / canonical_name


def infer_manifest_for_language(lang: str, explicit_manifest: str = "auto") -> str:
    """Selects the native package/version manifest matching the chosen tech stack."""
    if explicit_manifest and explicit_manifest != "auto":
        return explicit_manifest
    norm = lang.strip().lower()
    mapping = {
        "typescript": "package.json",
        "ts": "package.json",
        "javascript": "package.json",
        "js": "package.json",
        "python": "pyproject.toml",
        "py": "pyproject.toml",
        "rust": "Cargo.toml",
        "go": "go.mod",
        "golang": "go.mod",
        "dart": "pubspec.yaml",
        "flutter": "pubspec.yaml",
        "php": "composer.json",
    }
    return mapping.get(norm, "version.txt")


def parse_capabilities(raw_caps: Optional[str], project_type: str) -> Dict[str, bool]:
    """Parses optional enabled_capabilities overrides without forcing unnecessary modules."""
    caps = dict(DEFAULT_CAPABILITIES)
    if project_type == "api_backend":
        caps["theming"] = False
        caps["api"] = True

    if raw_caps and raw_caps.strip():
        for token in re.split(r"[,;\s]+", raw_caps.strip()):
            tok = token.strip()
            if not tok:
                continue
            if "=" in tok:
                k, v = tok.split("=", 1)
                key = k.strip().lower()
                if key in caps:
                    caps[key] = v.strip().lower() in ("1", "true", "yes", "on")
            elif tok.startswith("!") or tok.lower().startswith("no-"):
                key = tok.lstrip("!").lower()
                if key.startswith("no-"):
                    key = key[3:]
                if key in caps:
                    caps[key] = False
            else:
                key = tok.lower()
                if key in caps:
                    caps[key] = True
    return caps


def write_polyglot_manifest(
    root: Path,
    manifest_name: str,
    project_name: str,
    summary: str,
    author_name: str,
    license_id: str,
) -> List[str]:
    """Creates a native manifest file appropriate for the user's chosen language without forcing package.json."""
    created: List[str] = []
    if manifest_name == "none":
        return created

    known_manifests = (
        "package.json", "pyproject.toml", "Cargo.toml", "go.mod",
        "pubspec.yaml", "composer.json", "version.txt", "VERSION"
    )
    if any((root / m).exists() for m in known_manifests):
        return created

    slug = re.sub(r"[^a-zA-Z0-9_\-]", "-", project_name.strip().lower()).strip("-") or "app"
    desc = summary or f"{project_name}"
    author = author_name.strip()

    if manifest_name == "package.json":
        payload: Dict[str, Any] = {
            "name": slug,
            "version": "1.0.0",
            "description": desc,
            "license": license_id,
            "private": True,
        }
        if author:
            payload["author"] = author
        (root / "package.json").write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        created.append("package.json")
    elif manifest_name == "pyproject.toml":
        author_block = f'authors = [{{ name = "{author}" }}]\n' if author else ""
        (root / "pyproject.toml").write_text(
            f'[project]\nname = "{slug}"\nversion = "1.0.0"\ndescription = "{desc}"\n'
            f'license = {{ text = "{license_id}" }}\nrequires-python = ">=3.10"\n{author_block}',
            encoding="utf-8",
        )
        created.append("pyproject.toml")
    elif manifest_name == "Cargo.toml":
        author_line = f'authors = ["{author}"]\n' if author else ""
        (root / "Cargo.toml").write_text(
            f'[package]\nname = "{slug}"\nversion = "1.0.0"\nedition = "2021"\n'
            f'license = "{license_id}"\ndescription = "{desc}"\n{author_line}',
            encoding="utf-8",
        )
        created.append("Cargo.toml")
    elif manifest_name == "go.mod":
        (root / "go.mod").write_text(f"module {slug}\n\ngo 1.22\n", encoding="utf-8")
        (root / "version.txt").write_text("1.0.0\n", encoding="utf-8")
        created.extend(["go.mod", "version.txt"])
    elif manifest_name == "pubspec.yaml":
        (root / "pubspec.yaml").write_text(
            f"name: {slug.replace('-', '_')}\ndescription: {desc}\nversion: 1.0.0\n",
            encoding="utf-8",
        )
        created.append("pubspec.yaml")
    elif manifest_name == "composer.json":
        payload_c: Dict[str, Any] = {
            "name": f"{re.sub(r'[^a-z0-9-]', '-', (author or slug).lower()) or 'vendor'}/{slug}",
            "version": "1.0.0",
            "description": desc,
            "license": license_id,
        }
        (root / "composer.json").write_text(json.dumps(payload_c, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
        created.append("composer.json")
    else:
        (root / "version.txt").write_text("1.0.0\n", encoding="utf-8")
        created.append("version.txt")

    return created


def inspect_workspace(root: Path) -> Dict[str, Any]:
    """
    Codebase-First Inspection (Grill-Me Rule #1):
    Answers everything the existing repository can already tell us so the agent never wastes
    the user's time asking redundant questions.
    """
    git_exists = (root / ".git").exists()
    branches: List[str] = []
    current_branch = "none"
    if git_exists:
        _, b_out, _ = run_cmd(root, ["git", "branch", "--format=%(refname:short)"])
        branches = [b.strip() for b in b_out.splitlines() if b.strip()]
        _, c_out, _ = run_cmd(root, ["git", "branch", "--show-current"])
        current_branch = c_out or "detached"

    manifests_found = [
        m for m in (
            "package.json", "pyproject.toml", "Cargo.toml", "go.mod",
            "composer.json", "pubspec.yaml", "app.json", "version.txt", "VERSION"
        )
        if (root / m).exists()
    ]

    top_dirs = sorted([
        d.name for d in root.iterdir()
        if d.is_dir() and not d.name.startswith(".") and d.name not in ("node_modules", "venv", ".venv", "dist", "build")
    ]) if root.exists() else []

    blueprint_path = root / ".agent" / "project-blueprint.json"
    existing_blueprint = None
    if blueprint_path.exists():
        try:
            existing_blueprint = json.loads(blueprint_path.read_text(encoding="utf-8"))
        except Exception:
            pass

    readme_p = resolve_root_file(root, "README.md")
    cl_main_p = resolve_root_file(root, "CHANGELOG.md")
    cl_dev_p = resolve_root_file(root, "CHANGELOG-dev.md")
    glossary_p = resolve_root_file(root, "GLOSSARY.md")

    governors = detect_ecosystem_governors(root)
    is_greenfield = (len(manifests_found) == 0 and len(top_dirs) == 0)

    inferred_mode = "new" if is_greenfield else "integration"

    return {
        "status": "inspected",
        "root_name": root.name,
        "is_greenfield": is_greenfield,
        "inferred_lifecycle_mode": inferred_mode,
        "git": {
            "initialized": git_exists,
            "current_branch": current_branch,
            "branches": branches,
            "has_main": "main" in branches,
            "has_dev": "dev" in branches
        },
        "detected_manifests": manifests_found,
        "existing_top_directories": top_dirs,
        "existing_root_docs": {
            "readme": readme_p.exists(),
            "readme_file": readme_p.name if readme_p.exists() else None,
            "changelog_main": cl_main_p.exists(),
            "changelog_main_file": cl_main_p.name if cl_main_p.exists() else None,
            "changelog_dev": cl_dev_p.exists(),
            "changelog_dev_file": cl_dev_p.name if cl_dev_p.exists() else None,
            "glossary": glossary_p.exists()
        },
        "existing_blueprint": existing_blueprint,
        "ecosystem_governors": governors
    }


def generate_grill_frontier(
    root: Path,
    lifecycle_mode: str,
    project_type: str,
    devices_raw: str
) -> Dict[str, Any]:
    """
    Generates the intelligent Grill-Me decision tree frontier tailored to the exact
    project type, device form-factors, lifecycle mode, and detected governors.
    """
    catalog = load_templates_catalog()
    inspection = inspect_workspace(root)
    governors = inspection["ecosystem_governors"]

    pt_info = catalog.get("project_types", {}).get(project_type, {})
    dev_overlays = catalog.get("device_overlays", {})

    selected_devices = [
        d.strip().lower() for d in re.split(r"[,;\s]+", devices_raw)
        if d.strip().lower() in VALID_DEVICES
    ]
    if not selected_devices:
        selected_devices = ["desktop", "phone"] if pt_info.get("has_ui", True) else []

    frontier_rounds: List[Dict[str, Any]] = []
    existing_bp = inspection.get("existing_blueprint") or {}

    # Branch 0: Brand Profile, Tech Stack & Optional Capabilities (User-Choice Agnosticism)
    if not existing_bp.get("brand_profile"):
        frontier_rounds.append({
            "branch": "brand_profile",
            "question": (
                "Identidad y Licencia del Proyecto: ¿Qué nombre de marca/organización (`brand_name`), "
                "autor (`author_name`) y licencia (`MIT`, `Apache-2.0`, `GPL-3.0`, `BSD-3-Clause`, `Proprietary`, `Custom`) "
                "deseas aplicar (marca institucional, propia, marca blanca o proyecto personal)?"
            ),
            "recommended": "Especificar explícitamente tu marca/autor o `white-label` con licencia `MIT` (o `Apache-2.0`).",
            "decision_type": "grillable"
        })

    if not existing_bp.get("tech_stack"):
        frontier_rounds.append({
            "branch": "tech_stack",
            "question": (
                "Lenguaje, Framework y Manifiesto: ¿Qué lenguaje principal (`TypeScript`, `Python`, `Go`, `Rust`, `Dart/Flutter`, `C#`, `Java`, etc.), "
                "framework/librería UI y manifiesto nativo (`pyproject.toml`, `Cargo.toml`, `go.mod`, `package.json`, `version.txt`, etc.) prefieres usar?"
            ),
            "recommended": "Elegir el lenguaje y manifiesto nativo real de tu stack sin forzar `package.json` si no es Node.js.",
            "decision_type": "grillable"
        })

    if not existing_bp.get("enabled_capabilities"):
        frontier_rounds.append({
            "branch": "enabled_capabilities",
            "question": (
                "Módulos Opcionales (`enabled_capabilities`): ¿Deseas activar o desactivar módulos como "
                "`i18n` (`/locale/`), `theming` (`/styles/`), `database`, `api`, `mcp`, `cli` o `ci_cd`?"
            ),
            "recommended": (
                "Activar solo los módulos necesarios para tu arquitectura (por ejemplo, desactivar `i18n` y `theming` en backends o CLIs puros)."
            ),
            "decision_type": "grillable"
        })

    # Branch 1: Lifecycle & Adaptation/Integration Boundaries (if not brand new)
    if lifecycle_mode in ("adaptation", "integration"):
        frontier_rounds.append({
            "branch": "lifecycle_boundary",
            "question": (
                "Dado que es una Adaptación/Integración sobre una base existente: "
                "¿Qué módulos, contratos de datos o diccionarios (`/locale/` y tokens de tema) deben compartirse con el proyecto origen y qué debe aislarse en su propio entorno?"
            ),
            "recommended": (
                "Reutilizar `/locale/` y los tokens base de color (`light.json`/`dark.json`), pero aislar la nueva lógica y vistas del dispositivo en su propio sub-entorno sin alterar las rutas existentes."
            ),
            "decision_type": "grillable"
        })

    # Branch 2: Project-Type Core Architecture Questions
    for q in pt_info.get("grill_questions", []):
        frontier_rounds.append({
            "branch": f"project_type_{project_type}",
            "id": q["id"],
            "question": q["question"],
            "recommended": q["recommended"],
            "decision_type": "grillable"
        })

    # Branch 3: Device Form-Factor Specific Constraints (Phone, Tablet, Desktop, TV, Watch)
    for dev in selected_devices:
        ov = dev_overlays.get(dev)
        if ov and ov.get("grill_question"):
            rec_map = {
                "phone": "Bottom Tab Bar (máximo 4-5 iconos en zona del pulgar), áreas táctiles >= 44px y protección de notch `env(safe-area-inset-*)`.",
                "tablet": "Layout adaptable Master-Detail (lista + vista detallada simultánea) con Navigation Rail lateral.",
                "desktop": "Atajos de teclado rápidos, paneles colapsables y aprovechamiento de ancho hasta 1440px sin estirar líneas de texto (>68ch).",
                "tv": "Navegación 100% por foco espacial D-Pad (anillo de foco de 4px con escala 1.04x), margen Overscan del 5% y tipografía legible a 3 metros (>=24px).",
                "watch": "Fondo OLED negro puro (#000000), flujo de vistazo rápido (<5 segundos, 1 acción principal por pantalla) compatible con pantalla circular y rectangular."
            }
            frontier_rounds.append({
                "branch": f"device_{dev}",
                "device": dev,
                "question": ov["grill_question"],
                "recommended": rec_map.get(dev, "Aplicar layout nativo del factor de forma."),
                "decision_type": "grillable"
            })

    # Branch 4: Multi-Device Synchronization (if >1 device selected)
    if len(selected_devices) > 1:
        frontier_rounds.append({
            "branch": "multi_device_continuity",
            "question": f"Seleccionaste múltiples dispositivos ({', '.join(selected_devices)}): ¿El usuario podrá iniciar una acción en uno (ej. Celular/Reloj) y continuarla en tiempo real en otro (ej. WebApp/TV)?",
            "recommended": "Mantener el estado de sesión sincronizado mediante eventos ligeros y compartir el mismo catálogo `/locale/` y tokens semánticos.",
            "decision_type": "grillable"
        })

    # Branch 5: i18n-governor Integration Branch (if detected)
    if governors["i18n_governor"]["detected"]:
        i18n_cfg = governors["i18n_governor"]["config"]
        if i18n_cfg:
            frontier_rounds.append({
                "branch": "i18n_governor_detected",
                "already_answered_by_codebase": True,
                "note": f"i18n-governor ya está configurado con idioma principal '{i18n_cfg.get('primary_language')}' y {len(i18n_cfg.get('target_languages', []))} idiomas destino en `/locale/`."
            })
        else:
            frontier_rounds.append({
                "branch": "i18n_governor_setup",
                "question": "Se detectó `i18n-governor` en el clúster: ¿Cuál será el Idioma Principal de referencia (ej. `es` o `en`) y a cuáles de los 51 idiomas deseas traducir `/locale/`?",
                "recommended": "Definir `es` (o `en`) como referencia maestra y activar al menos `es, en, pt, fr, de` desde el inicio con cero texto quemado en código.",
                "decision_type": "grillable"
            })

    # Branch 6: theme-style-governor Integration Branch (if detected and project has UI)
    if governors["theme_style_governor"]["detected"] and pt_info.get("has_ui", True):
        theme_cfg = governors["theme_style_governor"]["config"]
        if theme_cfg:
            frontier_rounds.append({
                "branch": "theme_style_governor_detected",
                "already_answered_by_codebase": True,
                "note": f"theme-style-governor ya está configurado en `/{theme_cfg.get('canonical_folder_name', 'styles')}/` con modos {theme_cfg.get('enabled_themes')} y auto-detección del SO."
            })
        else:
            frontier_rounds.append({
                "branch": "theme_style_governor_setup",
                "question": "Se detectó `theme-style-governor`: ¿Prefieres nombrar la carpeta visual maestra `/styles/` o `/themes/`, y cuál archivo (`dark` o `light`) será tu referencia maestra con auto-detección del tema del Sistema Operativo?",
                "recommended": "Usar `/styles/`, habilitar ambos modos (`both`: `light` + `dark` con auto-detección del SO por defecto) y usar `dark` como archivo de referencia.",
                "decision_type": "grillable"
            })

    return {
        "status": "grill_frontier_ready",
        "lifecycle_mode": lifecycle_mode,
        "project_type": project_type,
        "selected_devices": selected_devices,
        "detected_governors": {
            "i18n_governor": governors["i18n_governor"]["detected"],
            "theme_style_governor": governors["theme_style_governor"]["detected"]
        },
        "frontier_questions": frontier_rounds
    }


def ensure_git_and_branches(root: Path, author_name: str = "") -> Dict[str, Any]:
    git_dir = root / ".git"
    if not git_dir.exists():
        run_cmd(root, ["git", "init", "-b", "main"])

    # Ensure initial commit exists if repo is completely empty so we can create 'dev' branch
    code_head, _, _ = run_cmd(root, ["git", "rev-parse", "--verify", "HEAD"])
    if code_head != 0:
        gitkeep = root / ".gitkeep"
        gitkeep.write_text("", encoding="utf-8")
        run_cmd(root, ["git", "add", ".gitkeep"])
        c_u, _, _ = run_cmd(root, ["git", "config", "--get", "user.name"])
        c_e, _, _ = run_cmd(root, ["git", "config", "--get", "user.email"])
        commit_cmd = ["git"]
        if c_u != 0:
            commit_cmd.extend(["-c", f"user.name={author_name.strip() or 'Project Maintainer'}"])
        if c_e != 0:
            commit_cmd.extend(["-c", "user.email=maintainer@localhost"])
        commit_cmd.extend(["commit", "-m", "chore: initial repository genesis"])
        run_cmd(root, commit_cmd)
        gitkeep.unlink(missing_ok=True)

    _, b_out, _ = run_cmd(root, ["git", "branch", "--format=%(refname:short)"])
    branches = [b.strip() for b in b_out.splitlines() if b.strip()]

    if "main" not in branches:
        run_cmd(root, ["git", "branch", "-M", "main"])
        branches.append("main")

    if "dev" not in branches:
        run_cmd(root, ["git", "branch", "dev"])
        branches.append("dev")

    return {"git_initialized": True, "branches": sorted(list(set(branches)))}


def scaffold_repository(
    root: Path,
    lifecycle_mode: str,
    project_type: str,
    devices_raw: str,
    workspaces_raw: Optional[str] = None,
    primary_lang: str = "es",
    target_langs: str = "en",
    style_folder: str = "styles",
    theme_modes: str = "both",
    primary_theme: str = "dark",
    project_summary: str = "",
    glossary_terms_json: Optional[str] = None,
    author_name: str = "",
    brand_name: str = "",
    license_id: str = "MIT",
    custom_brand_terms_raw: str = "",
    prog_lang: str = "typescript",
    framework: str = "",
    manifest_choice: str = "auto",
    capabilities_raw: Optional[str] = None,
    theme_policy: str = "dual-os",
    brand_override: bool = False,
    custom_fonts_raw: str = "",
    custom_palette_raw: str = "",
) -> Dict[str, Any]:
    """
    Applies the canonical repository structure template for `project_type` and `devices`,
    respecting User-Choice Agnosticism (custom brand, polyglot stack, optional capabilities)
    and dynamically adapting when `i18n-governor` and/or `theme-style-governor` are enabled.
    """
    catalog = load_templates_catalog()
    if project_type not in catalog.get("project_types", {}):
        return {"status": "error", "message": f"Unsupported project_type '{project_type}'. Choose from: {VALID_PROJECT_TYPES}"}

    pt_template = catalog["project_types"][project_type]
    dev_overlays = catalog.get("device_overlays", {})

    caps = parse_capabilities(capabilities_raw, project_type)
    i18n_enabled = caps.get("i18n", True)
    theming_enabled = caps.get("theming", True)

    selected_devices = [
        d.strip().lower() for d in re.split(r"[,;\s]+", devices_raw)
        if d.strip().lower() in VALID_DEVICES
    ]
    if not selected_devices and pt_template.get("has_ui", True):
        selected_devices = ["desktop", "phone"]

    if workspaces_raw and workspaces_raw.strip():
        workspaces = [w.strip() for w in re.split(r"[,;\s]+", workspaces_raw) if w.strip()]
    else:
        workspaces = list(pt_template.get("default_workspaces", ["root"]))
        if project_type == "hybrid_ecosystem":
            for d in selected_devices:
                if d in ("tv", "watch") and d not in workspaces:
                    workspaces.append(d)
                elif d in ("phone", "tablet") and "mobile" not in workspaces:
                    workspaces.append("mobile")

    governors = detect_ecosystem_governors(root)
    has_i18n_gov = i18n_enabled and governors["i18n_governor"]["detected"]
    has_ui = pt_template.get("has_ui", True)
    has_theme_gov = has_ui and theming_enabled and governors["theme_style_governor"]["detected"]

    resolved_manifest = infer_manifest_for_language(prog_lang, manifest_choice)
    resolved_brand = brand_name.strip() or author_name.strip() or root.name
    resolved_author = author_name.strip() or brand_name.strip()
    custom_brand_terms = [
        t.strip() for t in re.split(r"[,;]+", custom_brand_terms_raw) if t.strip()
    ]
    if brand_name.strip() and brand_name.strip() not in custom_brand_terms:
        custom_brand_terms.append(brand_name.strip())
    if author_name.strip() and author_name.strip() not in custom_brand_terms:
        custom_brand_terms.append(author_name.strip())

    created_dirs: List[str] = []
    created_files: List[str] = []
    governor_actions: Dict[str, Any] = {}

    # 1. Ensure Git & mandatory 'main' + 'dev' branches
    git_res = ensure_git_and_branches(root, author_name=resolved_author)

    # 2. Create root extra directories from template
    for rdir in pt_template.get("root_extra_dirs", []):
        p = root / rdir
        p.mkdir(parents=True, exist_ok=True)
        created_dirs.append(str(p.relative_to(root)))

    # 3. Provision each workspace environment
    for ws in workspaces:
        ws_root = root if ws == "root" else (root / ws)
        ws_root.mkdir(parents=True, exist_ok=True)

        ws_has_ui = has_ui and (ws.lower() not in ("backend", "api", "worker", "cli"))

        src_dir = ws_root / "src"
        src_subdirs = list(pt_template.get("src_subdirs", []))

        if not ws_has_ui:
            src_subdirs = list(catalog.get("project_types", {}).get("api_backend", {}).get("src_subdirs", ["routes", "services"]))
        else:
            for dev in selected_devices:
                ov = dev_overlays.get(dev, {})
                for extra_sd in ov.get("extra_src_dirs", []):
                    if extra_sd not in src_subdirs:
                        src_subdirs.append(extra_sd)

            if theming_enabled and not has_theme_gov and "styles" not in src_subdirs:
                src_subdirs.append("styles")

        for sd in src_subdirs:
            target_sd = src_dir / sd
            target_sd.mkdir(parents=True, exist_ok=True)
            created_dirs.append(str(target_sd.relative_to(root)))

        # 3b. Create /locale/ ONLY when i18n capability is enabled
        if i18n_enabled:
            locale_dir = ws_root / "locale"
            locale_dir.mkdir(parents=True, exist_ok=True)
            created_dirs.append(str(locale_dir.relative_to(root)))

    # 4. Dynamic Integration with i18n-governor (only if i18n_enabled)
    if i18n_enabled:
        if has_i18n_gov and governors["i18n_governor"]["script_path"]:
            i18n_script = governors["i18n_governor"]["script_path"]
            code_i, out_i, err_i = run_cmd(
                root,
                [sys.executable, i18n_script, "--root", str(root), "--configure", "--primary", primary_lang, "--targets", target_langs]
            )
            if code_i == 0:
                try:
                    governor_actions["i18n_governor"] = json.loads(out_i)
                except Exception:
                    governor_actions["i18n_governor"] = {"status": "configured"}
            else:
                governor_actions["i18n_governor"] = {"status": "error", "details": err_i or out_i}
        else:
            for ws in workspaces:
                ws_root = root if ws == "root" else (root / ws)
                loc_dir = ws_root / "locale"
                for lcode in [primary_lang] + [t.strip() for t in target_langs.split(",") if t.strip()]:
                    lf = loc_dir / f"{lcode}.json"
                    if not lf.exists():
                        lf.write_text(json.dumps({"app": {"title": resolved_brand}}, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
                        created_files.append(str(lf.relative_to(root)))

    # 5. Dynamic Integration with theme-style-governor (only if has_ui and theming_enabled)
    if has_ui and theming_enabled:
        eff_modes = theme_modes
        eff_primary = primary_theme
        if theme_policy == "dark-only":
            eff_modes = "dark"
            eff_primary = "dark"
        elif theme_policy == "light-only":
            eff_modes = "light"
            eff_primary = "light"

        if has_theme_gov and governors["theme_style_governor"]["script_path"]:
            theme_script = governors["theme_style_governor"]["script_path"]
            code_t, out_t, err_t = run_cmd(
                root,
                [
                    sys.executable, theme_script,
                    "--root", str(root),
                    "--configure",
                    "--folder-name", style_folder,
                    "--modes", eff_modes,
                    "--primary", eff_primary,
                    "--theme-policy", theme_policy
                ]
            )
            if code_t == 0:
                try:
                    governor_actions["theme_style_governor"] = json.loads(out_t)
                except Exception:
                    governor_actions["theme_style_governor"] = {"status": "configured"}
            else:
                governor_actions["theme_style_governor"] = {"status": "error", "details": err_t or out_t}

            for ws in workspaces:
                if ws.lower() in ("backend", "api", "worker", "cli"):
                    continue
                ws_root = root if ws == "root" else (root / ws)
                layouts_dir = ws_root / style_folder / "layouts"
                if layouts_dir.is_dir():
                    for dev in selected_devices:
                        ov = dev_overlays.get(dev)
                        if ov and ov.get("css_overlay_file"):
                            ov_path = layouts_dir / ov["css_overlay_file"]
                            if not ov_path.exists():
                                ov_path.write_text(ov["css_rules"], encoding="utf-8")
                                created_files.append(str(ov_path.relative_to(root)))
                    run_cmd(root, [sys.executable, theme_script, "--root", str(root), "--compile"])

    # 6. Root Governance Files (Non-destructive & Case-Insensitive)
    date_now = datetime.now().strftime("%Y-%m-%d")

    # 6a. Polyglot native manifest matching user tech_stack (never forces package.json for non-Node stacks)
    created_files.extend(
        write_polyglot_manifest(
            root=root,
            manifest_name=resolved_manifest,
            project_name=root.name,
            summary=project_summary or f"{root.name} ({pt_template.get('label_en', project_type)})",
            author_name=resolved_author,
            license_id=license_id,
        )
    )

    # 6b. Case-insensitive Changelogs & README (default uppercase when absent)
    changelog_main = resolve_root_file(root, "CHANGELOG.md")
    if not changelog_main.exists():
        changelog_main.write_text(
            f"# CHANGELOG — Producción (`main`)\n\n"
            f"## [1.0.0] - {date_now} (RELEASE)\n"
            f"### Resumen\n"
            f"- Inicialización arquitectónica (`{project_type}` / `{prog_lang}`) para dispositivos: `{', '.join(selected_devices) or 'server'}`.\n",
            encoding="utf-8"
        )
        created_files.append(changelog_main.name)

    changelog_dev = resolve_root_file(root, "CHANGELOG-dev.md")
    if not changelog_dev.exists():
        changelog_dev.write_text(
            f"# CHANGELOG-DEV — Desarrollo (`dev`)\n\n"
            f"## [1.0.0] - {date_now} (INIT)\n"
            f"### Resumen\n"
            f"- Configuración de plantilla `{project_type}` ({lifecycle_mode}), stack `{prog_lang}`.\n",
            encoding="utf-8"
        )
        created_files.append(changelog_dev.name)

    readme_path = resolve_root_file(root, "README.md")
    if not readme_path.exists():
        readme_path.write_text(f"# {root.name}\n", encoding="utf-8")
        created_files.append(readme_path.name)

    # 6c. Ubiquitous Language Glossary
    if glossary_terms_json:
        try:
            g_terms = json.loads(glossary_terms_json)
            g_path = root / "GLOSSARY.md"
            g_lines = [
                "# Domain Glossary (Ubiquitous Language)",
                "",
                "Términos canónicos acordados durante la sesión `grill-me` para mantener consistencia en código, base de datos y `/locale/`:",
                ""
            ]
            for term, definition in g_terms.items():
                g_lines.append(f"- **{term}**: {definition}")
            g_path.write_text("\n".join(g_lines) + "\n", encoding="utf-8")
            created_files.append("GLOSSARY.md")
        except Exception:
            pass

    # 6d. Security-hardened .gitignore
    gitignore = root / ".gitignore"
    if not gitignore.exists():
        gitignore.write_text(
            "# Dependencies & Build Artifacts\n"
            "node_modules/\ndist/\nbuild/\nout/\n.next/\n.turbo/\ntarget/\n__pycache__/\n*.py[cod]\n.venv/\nvenv/\n\n"
            "# Secrets & Environment Variables\n"
            ".env\n.env.local\n.env.*.local\n*.pem\n*.key\n*.keystore\n*.jks\n*.p12\n\n"
            "# OS & IDE\n"
            ".DS_Store\nThumbs.db\n.idea/\n.vscode/*\n!.vscode/extensions.json\n",
            encoding="utf-8"
        )
        created_files.append(".gitignore")

    # 7. Parse optional custom fonts/palette
    parsed_fonts: Any = [f.strip() for f in custom_fonts_raw.split(",") if f.strip()] if custom_fonts_raw.strip() else []
    if custom_fonts_raw.strip().startswith("{"):
        try:
            parsed_fonts = json.loads(custom_fonts_raw)
        except Exception:
            pass
    parsed_palette: Any = {}
    if custom_palette_raw.strip():
        try:
            parsed_palette = json.loads(custom_palette_raw)
        except Exception:
            parsed_palette = {"raw": custom_palette_raw.strip()}

    # 8. Persist Master Architectural Blueprint in .agent/project-blueprint.json
    blueprint_payload = {
        "schema_version": "2.1.0",
        "governed_by": "project-architect-governor",
        "updated_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "project_name": root.name,
        "project_summary": project_summary,
        "lifecycle_mode": lifecycle_mode,
        "project_type": project_type,
        "target_devices": selected_devices,
        "workspaces": workspaces,
        "brand_profile": {
            "author_name": resolved_author,
            "brand_name": resolved_brand,
            "license": license_id,
            "white_label": not bool(brand_name.strip() or author_name.strip()),
            "custom_brand_terms": custom_brand_terms,
        },
        "tech_stack": {
            "primary_language": prog_lang.strip().lower(),
            "framework": framework.strip(),
            "manifest": resolved_manifest,
        },
        "enabled_capabilities": caps,
        "design_preferences": {
            "brand_override": bool(brand_override or parsed_fonts or parsed_palette),
            "theme_policy": theme_policy,
            "custom_fonts": parsed_fonts,
            "custom_palette": parsed_palette,
        },
        "integrations": {
            "i18n_governor_active": has_i18n_gov,
            "primary_language": primary_lang if i18n_enabled else None,
            "target_languages": [t.strip() for t in target_langs.split(",") if t.strip()] if i18n_enabled else [],
            "theme_style_governor_active": has_theme_gov,
            "visual_master_folder": f"/{style_folder}/" if (has_ui and theming_enabled) else None,
            "theme_modes": theme_modes if (has_ui and theming_enabled) else None,
            "primary_theme": primary_theme if (has_ui and theming_enabled) else None,
            "theme_policy": theme_policy if (has_ui and theming_enabled) else None,
        }
    }
    bp_path = root / ".agent" / "project-blueprint.json"
    bp_path.parent.mkdir(parents=True, exist_ok=True)
    bp_path.write_text(json.dumps(blueprint_payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    created_files.append(".agent/project-blueprint.json")

    return {
        "status": "scaffolded",
        "lifecycle_mode": lifecycle_mode,
        "project_type": project_type,
        "tech_stack": blueprint_payload["tech_stack"],
        "brand_profile": blueprint_payload["brand_profile"],
        "enabled_capabilities": caps,
        "target_devices": selected_devices,
        "workspaces_provisioned": workspaces,
        "git": git_res,
        "governor_handshakes": governor_actions,
        "directories_created_count": len(created_dirs),
        "sample_directories": created_dirs[:25],
        "files_created": sorted(list(set(created_files))),
        "blueprint_path": ".agent/project-blueprint.json"
    }


def run_architect_doctor(root: Path) -> Tuple[int, Dict[str, Any]]:
    """
    Audits architectural compliance against the saved .agent/project-blueprint.json,
    respecting enabled_capabilities and case-insensitive root governance files.
    """
    inspection = inspect_workspace(root)
    bp = inspection["existing_blueprint"] or {}
    issues: List[str] = []

    if not inspection["git"]["initialized"]:
        issues.append("Git repository is not initialized.")
    else:
        if not inspection["git"]["has_main"]:
            issues.append("Missing mandatory production branch 'main'.")
        if not inspection["git"]["has_dev"]:
            issues.append("Missing mandatory development branch 'dev'.")

    if not inspection["existing_root_docs"]["changelog_main"]:
        issues.append("Missing root 'CHANGELOG.md' (or 'changelog.md').")
    if not inspection["existing_root_docs"]["changelog_dev"]:
        issues.append("Missing root 'CHANGELOG-dev.md' (or 'changelog-dev.md').")
    if not inspection["existing_root_docs"]["readme"]:
        issues.append("Missing root 'README.md' (or 'readme.md').")

    project_type = bp.get("project_type", "unconfigured")
    caps = bp.get("enabled_capabilities")
    if not isinstance(caps, dict):
        caps = {
            "i18n": True,
            "theming": project_type != "api_backend",
        }
    i18n_required = bool(caps.get("i18n", True))
    theming_required = bool(caps.get("theming", project_type != "api_backend")) and project_type != "api_backend"

    workspaces = bp.get("workspaces", ["root"]) if bp else ["root"]
    for ws in workspaces:
        ws_root = root if ws == "root" else (root / ws)
        ws_has_ui = theming_required and (ws.lower() not in ("backend", "api", "worker", "cli"))
        if not (ws_root / "src").is_dir():
            issues.append(f"Workspace '{ws}' is missing mandatory '/src/' directory.")
        elif ws_has_ui:
            for mdir in ("img", "video", "audio", "icons"):
                if not (ws_root / "src" / mdir).is_dir():
                    issues.append(f"Workspace '{ws}/src/' is missing UI media folder '{mdir}/'.")
        if i18n_required and not (ws_root / "locale").is_dir():
            issues.append(f"Workspace '{ws}' is missing '/locale/' directory (enabled_capabilities.i18n=true).")

    return (0 if not issues else 1), {
        "status": "healthy" if not issues else "architectural_drift_detected",
        "blueprint_loaded": bool(bp),
        "project_type": project_type,
        "enabled_capabilities": caps,
        "target_devices": bp.get("target_devices", []),
        "issues_count": len(issues),
        "issues": issues
    }


def main() -> int:
    parser = argparse.ArgumentParser(
        description="Deterministic Project Architect, Multi-Device Template & Grill-Me Engine v2.1.0"
    )
    parser.add_argument("--root", type=str, default=".", help="Target repository root")
    parser.add_argument("--inspect", action="store_true", help="Codebase-First inspection & installed governor detection")
    parser.add_argument("--list-templates", action="store_true", help="List all project type templates and device overlays")
    parser.add_argument("--grill-tree", action="store_true", help="Generate the dynamic Grill-Me decision frontier for a project type & devices")
    parser.add_argument("--scaffold", action="store_true", help="Apply project template, device overlays, and i18n/theme governor structures")
    parser.add_argument("--doctor", action="store_true", help="Audit repository structure against .agent/project-blueprint.json")

    parser.add_argument("--mode", type=str, default="new", choices=VALID_LIFECYCLE_MODES, help="Lifecycle mode: new | adaptation | integration")
    parser.add_argument("--type", type=str, default="webapp", choices=VALID_PROJECT_TYPES, help="Project type template")
    parser.add_argument("--devices", type=str, default="desktop,phone", help="Comma-separated devices: phone,tablet,desktop,tv,watch")
    parser.add_argument("--workspaces", type=str, default=None, help="Optional custom workspaces (e.g., 'frontend,backend,api,mobile')")
    parser.add_argument("--primary-lang", type=str, default="es", help="Primary reference language for i18n-governor (/locale/)")
    parser.add_argument("--target-langs", type=str, default="en", help="Comma-separated target languages")
    parser.add_argument("--style-folder", type=str, default="styles", choices=["styles", "themes"], help="Master visual folder for theme-style-governor")
    parser.add_argument("--theme-modes", type=str, default="both", choices=["both", "light", "dark"], help="Supported theme modes (default: both with OS auto-detect)")
    parser.add_argument("--theme-policy", type=str, default="dual-os", choices=VALID_THEME_POLICIES, help="Theme policy: dual-os | dark-only | light-only | multi-theme")
    parser.add_argument("--primary-theme", type=str, default="dark", choices=["dark", "light"], help="Primary reference theme file")
    parser.add_argument("--summary", type=str, default="", help="Concise project summary")
    parser.add_argument("--glossary", type=str, default=None, help="JSON object of domain glossary terms settled during grilling")
    parser.add_argument("--author", type=str, default="", help="Project author name (never defaults to Sentinel Mexico)")
    parser.add_argument("--brand", type=str, default="", help="Brand or organization name (or white-label)")
    parser.add_argument("--license", dest="license_id", type=str, default="MIT", choices=VALID_LICENSES, help="Project license")
    parser.add_argument("--custom-brand-terms", type=str, default="", help="Comma-separated brand terms protected from i18n untranslated/hardcoded warnings")
    parser.add_argument("--lang", dest="prog_lang", type=str, default="typescript", help="Primary programming language (typescript, python, go, rust, dart, php, etc.)")
    parser.add_argument("--framework", type=str, default="", help="Chosen framework or UI library")
    parser.add_argument("--manifest", type=str, default="auto", choices=VALID_MANIFESTS, help="Native manifest format (auto infers from --lang without forcing package.json)")
    parser.add_argument("--capabilities", type=str, default=None, help="Optional capability flags (e.g. 'i18n=false,theming=false,api=true,cli=true')")
    parser.add_argument("--brand-override", action="store_true", help="Enable custom brand typography/palette override for design linting")
    parser.add_argument("--custom-fonts", type=str, default="", help="Custom brand font stack (comma-separated or JSON)")
    parser.add_argument("--custom-palette", type=str, default="", help="Custom brand color palette JSON")

    args = parser.parse_args()
    root = Path(args.root).resolve()

    if args.inspect:
        print(json.dumps(inspect_workspace(root), indent=2, ensure_ascii=False))
        return 0

    if args.list_templates:
        print(json.dumps(load_templates_catalog(), indent=2, ensure_ascii=False))
        return 0

    if args.grill_tree:
        res = generate_grill_frontier(root, lifecycle_mode=args.mode, project_type=args.type, devices_raw=args.devices)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0

    if args.scaffold:
        res = scaffold_repository(
            root=root,
            lifecycle_mode=args.mode,
            project_type=args.type,
            devices_raw=args.devices,
            workspaces_raw=args.workspaces,
            primary_lang=args.primary_lang,
            target_langs=args.target_langs,
            style_folder=args.style_folder,
            theme_modes=args.theme_modes,
            primary_theme=args.primary_theme,
            project_summary=args.summary,
            glossary_terms_json=args.glossary,
            author_name=args.author,
            brand_name=args.brand,
            license_id=args.license_id,
            custom_brand_terms_raw=args.custom_brand_terms,
            prog_lang=args.prog_lang,
            framework=args.framework,
            manifest_choice=args.manifest,
            capabilities_raw=args.capabilities,
            theme_policy=args.theme_policy,
            brand_override=args.brand_override,
            custom_fonts_raw=args.custom_fonts,
            custom_palette_raw=args.custom_palette,
        )
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0 if res.get("status") == "scaffolded" else 1

    if args.doctor:
        code, res = run_architect_doctor(root)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return code

    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
