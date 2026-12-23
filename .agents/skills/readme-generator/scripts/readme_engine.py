#!/usr/bin/env python3
"""
Deterministic Polyglot README Engine (v2.0.0) for Sentinel Mexico.
Subsystems:
1. 5-Changelog Cadence & Version-Bump Exclusion Gate (protects version-sync boundary)
2. Polyglot Metadata, Scripts, Env Vars, Locale & Skills Catalog Extractor
3. Official Shields.io 'for-the-badge' Synthesizer (+25 technologies)
4. Media Asset & Custom Protected Block Harvester (<!-- SENTINEL:CUSTOM:START -->)
5. Post-Generation Local Link & Placeholder Verifier (--verify)
6. State & Language Preference Persistence (assets/readme-state.json)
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

IGNORED_DIRS: Set[str] = {
    ".git", "node_modules", "dist", "build", "out", "coverage",
    ".next", ".turbo", ".nuxt", "__pycache__", ".pytest_cache",
    ".venv", "venv", "env", "target", "vendor", ".agent", ".agents",
    ".claude", ".cursor", ".idea", ".vscode"
}

MANIFEST_PRIORITY: List[str] = [
    "package.json",
    "pyproject.toml",
    "Cargo.toml",
    "composer.json",
    "version.txt",
    "VERSION",
]

VERSION_ONLY_FILES: Set[str] = {
    "package.json", "pyproject.toml", "Cargo.toml", "composer.json",
    "version.txt", "VERSION", ".version", "release.txt",
    "version-manifest.json", "semver-ledger.json"
}

BADGE_CATALOG: Dict[str, str] = {
    "agentskills": "[![AgentSkills](https://img.shields.io/badge/Standard-agentskills.io-6B46C1?style=for-the-badge&logo=sparkles&logoColor=white)](https://agentskills.io)",
    "electron": "[![Electron](https://img.shields.io/badge/Electron-v30+-47848F?style=for-the-badge&logo=electron&logoColor=white)](https://www.electronjs.org/)",
    "tauri": "[![Tauri](https://img.shields.io/badge/Tauri-2.0-FFC131?style=for-the-badge&logo=tauri&logoColor=black)](https://tauri.app/)",
    "node": "[![NodeJS](https://img.shields.io/badge/Node.js-v20+-339933?style=for-the-badge&logo=nodedotjs&logoColor=white)](https://nodejs.org/)",
    "typescript": "[![TypeScript](https://img.shields.io/badge/TypeScript-5.0+-3178C6?style=for-the-badge&logo=typescript&logoColor=white)](https://www.typescriptlang.org/)",
    "react": "[![React](https://img.shields.io/badge/React-18+-61DAFB?style=for-the-badge&logo=react&logoColor=black)](https://react.dev/)",
    "nextjs": "[![Next.js](https://img.shields.io/badge/Next.js-App_Router-000000?style=for-the-badge&logo=nextdotjs&logoColor=white)](https://nextjs.org/)",
    "vue": "[![Vue.js](https://img.shields.io/badge/Vue.js-3.x-4FC08D?style=for-the-badge&logo=vuedotjs&logoColor=white)](https://vuejs.org/)",
    "svelte": "[![Svelte](https://img.shields.io/badge/Svelte-5-FF3E00?style=for-the-badge&logo=svelte&logoColor=white)](https://svelte.dev/)",
    "tailwind": "[![TailwindCSS](https://img.shields.io/badge/Tailwind_CSS-38B2AC?style=for-the-badge&logo=tailwind-css&logoColor=white)](https://tailwindcss.com/)",
    "m3": "[![Material 3](https://img.shields.io/badge/Material%203-Expressive-00639B?style=for-the-badge&logo=materialdesign&logoColor=white)](https://m3.material.io/)",
    "vite": "[![Vite](https://img.shields.io/badge/Vite-646CFF?style=for-the-badge&logo=vite&logoColor=white)](https://vitejs.dev/)",
    "python": "[![Python](https://img.shields.io/badge/Python-3.10+-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)",
    "fastapi": "[![FastAPI](https://img.shields.io/badge/FastAPI-009688?style=for-the-badge&logo=fastapi&logoColor=white)](https://fastapi.tiangolo.com/)",
    "pyqt": "[![PyQt6](https://img.shields.io/badge/PyQt6-Desktop-41CD52?style=for-the-badge&logo=qt&logoColor=white)](https://www.riverbankcomputing.com/software/pyqt/)",
    "rust": "[![Rust](https://img.shields.io/badge/Rust-Edition_2021-000000?style=for-the-badge&logo=rust&logoColor=white)](https://www.rust-lang.org/)",
    "go": "[![Go](https://img.shields.io/badge/Go-1.22+-00ADD8?style=for-the-badge&logo=go&logoColor=white)](https://go.dev/)",
    "docker": "[![Docker](https://img.shields.io/badge/Docker-Ready-2496ED?style=for-the-badge&logo=docker&logoColor=white)](https://www.docker.com/)",
    "postgres": "[![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?style=for-the-badge&logo=postgresql&logoColor=white)](https://www.postgresql.org/)",
    "sqlite": "[![SQLite](https://img.shields.io/badge/SQLite-Embedded-003B57?style=for-the-badge&logo=sqlite&logoColor=white)](https://www.sqlite.org/)",
    "redis": "[![Redis](https://img.shields.io/badge/Redis-DC382D?style=for-the-badge&logo=redis&logoColor=white)](https://redis.io/)",
    "prisma": "[![Prisma](https://img.shields.io/badge/Prisma-2D3748?style=for-the-badge&logo=prisma&logoColor=white)](https://www.prisma.io/)",
    "bash": "[![Bash](https://img.shields.io/badge/Shell-Bash-4EAA25?style=for-the-badge&logo=gnubash&logoColor=white)](https://www.gnu.org/software/bash/)",
}


def get_state_file() -> Path:
    return Path(__file__).resolve().parent.parent / "assets" / "readme-state.json"


def load_state() -> Dict[str, Any]:
    sf = get_state_file()
    if sf.exists():
        try:
            return json.loads(sf.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {
        "last_sync_entries": 0,
        "last_synced_version": None,
        "preferred_language": None,
        "optional_modules": {
            "comparative_table": False,
            "architecture_security": True,
            "repository_structure": True
        },
        "updated_at": None
    }


def save_state(state: Dict[str, Any]) -> None:
    sf = get_state_file()
    sf.parent.mkdir(parents=True, exist_ok=True)
    sf.write_text(json.dumps(state, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")


def run_git(root: Path, args: List[str]) -> Tuple[int, str]:
    res = subprocess.run(
        ["git"] + args,
        cwd=str(root),
        capture_output=True,
        text=True,
        errors="replace"
    )
    return res.returncode, res.stdout.strip()


def count_total_changelog_entries(root: Path) -> Tuple[int, List[str]]:
    """
    Counts distinct version headers ## [X.Y.Z] across root changelog files (case-insensitive).
    Returns (total_count, recent_headers).
    """
    seen_entries: List[str] = []
    targets: List[Path] = []
    if root.is_dir():
        for entry in sorted(root.iterdir(), key=lambda p: p.name):
            if entry.is_file() and entry.name.lower() in ("changelog.md", "changelog-dev.md"):
                targets.append(entry)
    for fpath in targets:
        content = fpath.read_text(encoding="utf-8", errors="replace")
        matches = re.findall(r"^##\s+\[([^\]]+)\][^\n]*", content, flags=re.MULTILINE)
        for m in matches:
            if m.lower() != "unreleased" and m not in seen_entries:
                seen_entries.append(m)
    return len(seen_entries), seen_entries[:5]


def is_only_version_bump(root: Path) -> bool:
    """
    Strict Exclusion Gate: returns True if the only modified files in git status
    are version manifests or version-sync artifacts.
    """
    code, status_out = run_git(root, ["status", "--porcelain"])
    if code != 0 or not status_out:
        return False

    modified_paths: List[str] = []
    for line in status_out.splitlines():
        if len(line) > 3:
            modified_paths.append(Path(line[3:].strip()).name)

    if not modified_paths:
        return False

    return all(fname in VERSION_ONLY_FILES for fname in modified_paths)


def inspect_readme_files(root: Path) -> Dict[str, Any]:
    primary_path = root / "README.md"
    alt_path = root / "readme.md"
    active_path = primary_path if primary_path.exists() else (alt_path if alt_path.exists() else primary_path)

    exists = active_path.exists()
    content = active_path.read_text(encoding="utf-8", errors="replace").strip() if exists else ""
    lines = [l for l in content.splitlines() if l.strip()]
    is_empty = (not exists) or (len(content) == 0) or (len(lines) <= 3)

    custom_blocks = re.findall(
        r"(<!--\s*SENTINEL:CUSTOM:START[^>]*-->.*?<!--\s*SENTINEL:CUSTOM:END\s*-->)",
        content,
        flags=re.DOTALL
    )

    headings = re.findall(r"^##\s+(.+)$", content, flags=re.MULTILINE)

    mirrors = []
    for mname in ("README.es.md", "README.en.md", "README.pt.md", "README.fr.md"):
        if (root / mname).exists():
            mirrors.append(mname)

    return {
        "exists": exists,
        "path": active_path.name,
        "is_empty": is_empty,
        "line_count": len(lines),
        "existing_h2_sections": headings,
        "preserved_custom_blocks": custom_blocks,
        "existing_mirrors": mirrors
    }


def resolve_polyglot_metadata(root: Path) -> Dict[str, Any]:
    meta: Dict[str, Any] = {
        "name": root.name,
        "version": "1.0.0",
        "version_source": "default",
        "description": "",
        "license": "MIT",
        "author": "",
        "brand": "",
        "repository_url": "",
        "package_manager": "auto",
        "scripts": {},
        "dependencies_sample": []
    }

    bp_path = root / ".agent" / "project-blueprint.json"
    if bp_path.is_file():
        try:
            bp = json.loads(bp_path.read_text(encoding="utf-8"))
            if bp.get("project_name"):
                meta["name"] = str(bp["project_name"])
            if bp.get("project_summary"):
                meta["description"] = str(bp["project_summary"])
            bprof = bp.get("brand_profile", {}) if isinstance(bp.get("brand_profile"), dict) else {}
            if bprof.get("author_name"):
                meta["author"] = str(bprof["author_name"]).strip()
            if bprof.get("brand_name"):
                meta["brand"] = str(bprof["brand_name"]).strip()
            if bprof.get("license"):
                meta["license"] = str(bprof["license"]).strip()
        except Exception:
            pass

    code, remote_url = run_git(root, ["remote", "get-url", "origin"])
    if code == 0 and remote_url:
        clean_url = re.sub(r"\.git$", "", remote_url)
        if clean_url.startswith("git@github.com:"):
            clean_url = "https://github.com/" + clean_url.split("git@github.com:")[1]
        meta["repository_url"] = clean_url

    ledger_path = root / ".agent" / "semver-ledger.json"
    if ledger_path.exists():
        try:
            ledger = json.loads(ledger_path.read_text(encoding="utf-8"))
            active = ledger.get("active_cycle")
            if active and active.get("new_version"):
                meta["version"] = str(active["new_version"]).strip()
                meta["version_source"] = ".agent/semver-ledger.json"
            elif ledger.get("history"):
                for entry in reversed(ledger["history"]):
                    if isinstance(entry, dict) and entry.get("new_version"):
                        meta["version"] = str(entry["new_version"]).strip()
                        meta["version_source"] = ".agent/semver-ledger.json"
                        break
        except Exception:
            pass

    pkg_path = root / "package.json"
    if pkg_path.exists():
        try:
            data = json.loads(pkg_path.read_text(encoding="utf-8", errors="replace"))
            meta["name"] = data.get("name", meta["name"])
            if meta["version_source"] == "default" and data.get("version"):
                meta["version"] = str(data["version"]).strip()
                meta["version_source"] = "package.json"
            if not meta["description"]:
                meta["description"] = data.get("description", meta["description"])
            meta["license"] = data.get("license", meta["license"])
            if not meta["author"] and data.get("author"):
                raw_auth = data["author"]
                meta["author"] = raw_auth.get("name", "") if isinstance(raw_auth, dict) else str(raw_auth)
            meta["scripts"] = data.get("scripts", {})
            deps = list(data.get("dependencies", {}).keys()) + list(data.get("devDependencies", {}).keys())
            meta["dependencies_sample"] = deps[:25]
            meta["package_manager"] = "npm"
        except Exception:
            pass

    for toml_name in ("pyproject.toml", "Cargo.toml"):
        tpath = root / toml_name
        if tpath.exists():
            tcontent = tpath.read_text(encoding="utf-8", errors="replace")
            if meta["version_source"] == "default":
                vm = re.search(r'^\s*version\s*=\s*["\']([^"\']+)["\']', tcontent, re.MULTILINE)
                if vm:
                    meta["version"] = vm.group(1).strip()
                    meta["version_source"] = toml_name
            if not meta["description"]:
                dm = re.search(r'^\s*description\s*=\s*["\']([^"\']+)["\']', tcontent, re.MULTILINE)
                if dm:
                    meta["description"] = dm.group(1).strip()
            if not meta["author"]:
                am = re.search(r'name\s*=\s*["\']([^"\']+)["\']', tcontent) if "authors" in tcontent else None
                am_cargo = re.search(r'^\s*authors\s*=\s*\[\s*["\']([^"\']+)["\']', tcontent, re.MULTILINE)
                if am_cargo:
                    meta["author"] = am_cargo.group(1).strip()
                elif am:
                    meta["author"] = am.group(1).strip()

    pubspec = root / "pubspec.yaml"
    if pubspec.exists():
        pcontent = pubspec.read_text(encoding="utf-8", errors="replace")
        if meta["version_source"] == "default":
            pm = re.search(r'^\s*version\s*:\s*["\']?([^"\'\s+#]+)', pcontent, re.MULTILINE)
            if pm:
                meta["version"] = pm.group(1).strip()
                meta["version_source"] = "pubspec.yaml"
        if not meta["description"]:
            dm = re.search(r'^\s*description\s*:\s*["\']?([^\n"\']+)', pcontent, re.MULTILINE)
            if dm:
                meta["description"] = dm.group(1).strip()

    comp = root / "composer.json"
    if comp.exists():
        try:
            cdata = json.loads(comp.read_text(encoding="utf-8", errors="replace"))
            if meta["version_source"] == "default" and cdata.get("version"):
                meta["version"] = str(cdata["version"]).strip()
                meta["version_source"] = "composer.json"
            if not meta["description"] and cdata.get("description"):
                meta["description"] = str(cdata["description"])
            if not meta["license"] and cdata.get("license"):
                meta["license"] = str(cdata["license"])
        except Exception:
            pass

    for vtxt in ("version.txt", "VERSION"):
        vpath = root / vtxt
        if vpath.exists() and meta["version_source"] == "default":
            vcontent = vpath.read_text(encoding="utf-8", errors="replace").strip().lstrip("vV")
            if re.match(r"^\d+\.\d+\.\d+", vcontent):
                meta["version"] = vcontent.splitlines()[0].strip()
                meta["version_source"] = vtxt

    lic_file = root / "LICENSE"
    if lic_file.exists():
        ltext = lic_file.read_text(encoding="utf-8", errors="replace")[:700]
        if "MIT License" in ltext:
            meta["license"] = "MIT"
        elif "Apache License" in ltext:
            meta["license"] = "Apache-2.0"
        elif "GNU GENERAL PUBLIC LICENSE" in ltext:
            meta["license"] = "GPL-3.0"
        elif "Redistribution and use in source and binary forms" in ltext:
            meta["license"] = "BSD-3-Clause"
        if not meta["author"]:
            cm = re.search(r"Copyright\s+\(c\)\s+(?:\d{4}(?:-\d{4})?\s+)?([^\n]+)", ltext, re.IGNORECASE)
            if cm:
                meta["author"] = cm.group(1).strip()

    if (root / "pnpm-lock.yaml").exists():
        meta["package_manager"] = "pnpm"
    elif (root / "yarn.lock").exists():
        meta["package_manager"] = "yarn"
    elif (root / "bun.lockb").exists() or (root / "bun.lock").exists():
        meta["package_manager"] = "bun"
    elif (root / "uv.lock").exists():
        meta["package_manager"] = "uv"
    elif (root / "poetry.lock").exists():
        meta["package_manager"] = "poetry"
    elif (root / "Cargo.lock").exists():
        meta["package_manager"] = "cargo"
    elif (root / "go.mod").exists():
        meta["package_manager"] = "go"

    return meta


def detect_tech_stack_and_badges(root: Path, meta: Dict[str, Any]) -> Tuple[List[str], List[str]]:
    detected_tech: List[str] = []
    deps_lower = {d.lower() for d in meta.get("dependencies_sample", [])}

    if (root / "skills").is_dir():
        detected_tech.append("agentskills")
    if "electron" in deps_lower:
        detected_tech.append("electron")
    if "@tauri-apps/api" in deps_lower or (root / "src-tauri").is_dir():
        detected_tech.append("tauri")
    if (root / "package.json").exists():
        detected_tech.append("node")
    if "typescript" in deps_lower or (root / "tsconfig.json").exists():
        detected_tech.append("typescript")
    if "next" in deps_lower:
        detected_tech.append("nextjs")
    elif "react" in deps_lower:
        detected_tech.append("react")
    if "vue" in deps_lower:
        detected_tech.append("vue")
    if "svelte" in deps_lower:
        detected_tech.append("svelte")
    if "tailwindcss" in deps_lower:
        detected_tech.append("tailwind")
    if "vite" in deps_lower:
        detected_tech.append("vite")
    if "prisma" in deps_lower or "@prisma/client" in deps_lower:
        detected_tech.append("prisma")

    py_indicators = (root / "pyproject.toml").exists() or (root / "requirements.txt").exists()
    has_py_scripts = any(root.glob("skills/*/scripts/*.py")) or any(root.glob("scripts/*.py"))
    if py_indicators or has_py_scripts:
        detected_tech.append("python")
        req_text = ""
        for rname in ("pyproject.toml", "requirements.txt"):
            if (root / rname).exists():
                req_text += (root / rname).read_text(encoding="utf-8", errors="ignore").lower()
        if "fastapi" in req_text:
            detected_tech.append("fastapi")
        if "pyqt6" in req_text or "pyside6" in req_text:
            detected_tech.append("pyqt")

    if (root / "Cargo.toml").exists():
        detected_tech.append("rust")
    if (root / "go.mod").exists():
        detected_tech.append("go")
    if (root / "Dockerfile").exists() or (root / "docker-compose.yml").exists():
        detected_tech.append("docker")
    if any(root.glob("scripts/*.sh")):
        detected_tech.append("bash")

    ver_source = meta["version_source"] if meta["version_source"] != "default" else "package.json"
    badges: List[str] = [
        f"[![Version](https://img.shields.io/badge/version-{meta['version']}-blue?style=for-the-badge)]({ver_source})"
    ]
    for tech in detected_tech:
        if tech in BADGE_CATALOG:
            badges.append(BADGE_CATALOG[tech])

    lic_clean = meta["license"].replace("-", "--")
    badges.append(
        f"[![License](https://img.shields.io/badge/License-{lic_clean}-red?style=for-the-badge)](LICENSE)"
    )

    return detected_tech, badges


def extract_env_example(root: Path) -> List[Dict[str, str]]:
    env_vars: List[Dict[str, str]] = []
    for ename in (".env.example", ".env.template", ".env.sample"):
        epath = root / ename
        if not epath.exists():
            continue
        last_comment = ""
        for line in epath.read_text(encoding="utf-8", errors="ignore").splitlines():
            s = line.strip()
            if not s:
                last_comment = ""
                continue
            if s.startswith("#"):
                last_comment = s.lstrip("#").strip()
                continue
            if "=" in s:
                k, val = s.split("=", 1)
                env_vars.append({
                    "name": k.strip(),
                    "default_example": val.strip(),
                    "description": last_comment or "Configuration variable"
                })
                last_comment = ""
        break
    return env_vars


def discover_media_assets(root: Path) -> Dict[str, List[str]]:
    logos: List[str] = []
    screenshots: List[str] = []
    for folder in ("assets", "img", "images", "docs", "screenshots", "public", "figures"):
        dpath = root / folder
        if not dpath.is_dir():
            continue
        for f in sorted(dpath.rglob("*")):
            if not f.is_file():
                continue
            if f.suffix.lower() in (".png", ".jpg", ".jpeg", ".gif", ".svg", ".webp"):
                rel = f.relative_to(root).as_posix()
                if any(k in f.name.lower() for k in ("logo", "banner", "icon", "header")):
                    logos.append(rel)
                else:
                    screenshots.append(rel)
    return {"logos": logos[:5], "screenshots": screenshots[:8]}


def discover_locales(root: Path) -> List[str]:
    for ldir in ("locale", "locales", "src/locale", "src/locales", "i18n"):
        p = root / ldir
        if p.is_dir():
            langs = [f.stem for f in sorted(p.glob("*.json"))]
            if langs:
                return langs
    return []


def discover_skills_catalog(root: Path) -> List[Dict[str, str]]:
    skills_dir = root / "skills"
    if not skills_dir.is_dir():
        return []
    catalog: List[Dict[str, str]] = []
    for skill_md in sorted(skills_dir.glob("*/SKILL.md")):
        text = skill_md.read_text(encoding="utf-8", errors="ignore")
        m = re.match(r"^---\s*\n(.*?)\n---", text, re.DOTALL)
        if not m:
            continue
        fm = m.group(1)
        name_m = re.search(r'^name:\s*["\']?([^"\'\n]+)["\']?', fm, re.MULTILINE)
        desc_m = re.search(r'^description:\s*["\']?([^"\'\n]+)["\']?', fm, re.MULTILINE)
        ver_m = re.search(r'version:\s*["\']?([0-9]+\.[0-9]+\.[0-9]+[^"\'\s]*)["\']?', fm)
        catalog.append({
            "name": name_m.group(1).strip() if name_m else skill_md.parent.name,
            "version": ver_m.group(1).strip() if ver_m else "1.0.0",
            "description": desc_m.group(1).strip() if desc_m else "",
            "path": skill_md.parent.relative_to(root).as_posix()
        })
    return catalog


def get_clean_tree(root: Path, max_depth: int = 2) -> str:
    lines: List[str] = [f"{root.name}/"]

    def walk(directory: Path, prefix: str = "", current_depth: int = 0) -> None:
        if current_depth >= max_depth:
            return
        try:
            entries = sorted(
                [
                    e for e in directory.iterdir()
                    if e.name not in IGNORED_DIRS and not e.name.startswith(".")
                ],
                key=lambda s: (not s.is_dir(), s.name.lower())
            )
        except Exception:
            return
        for i, entry in enumerate(entries):
            is_last = (i == len(entries) - 1)
            connector = "└── " if is_last else "├── "
            lines.append(f"{prefix}{connector}{entry.name}{'/' if entry.is_dir() else ''}")
            if entry.is_dir():
                walk(entry, prefix + ("    " if is_last else "│   "), current_depth + 1)

    walk(root)
    return "\n".join(lines[:45])


def inspect_repository(root: Path, force: bool = False) -> Dict[str, Any]:
    state = load_state()
    readme_info = inspect_readme_files(root)
    total_entries, recent_releases = count_total_changelog_entries(root)
    last_synced = int(state.get("last_sync_entries", 0))
    delta = max(0, total_entries - last_synced)

    if is_only_version_bump(root) and not force and not readme_info["is_empty"]:
        return {
            "can_generate": False,
            "reason": "version_bump_only_delegated_to_version_sync",
            "message": "Strict Exclusion Gate: Only version manifest changes detected. Delegated exclusively to version-sync.",
            "unreflected_changes": delta
        }

    meta = resolve_polyglot_metadata(root)
    stack, badges = detect_tech_stack_and_badges(root, meta)
    env_vars = extract_env_example(root)
    media = discover_media_assets(root)
    locales = discover_locales(root)
    skills_cat = discover_skills_catalog(root)

    if readme_info["is_empty"]:
        can_gen = True
        reason = "empty_readme"
    elif force:
        can_gen = True
        reason = "explicit_user_request"
    elif delta >= 5:
        can_gen = True
        reason = "changelog_delta_5_reached"
    else:
        can_gen = False
        reason = f"fresh_readme_delta_{delta}_of_5"

    return {
        "can_generate": can_gen,
        "reason": reason,
        "cadence": {
            "total_changelog_entries": total_entries,
            "last_sync_entries": last_synced,
            "unreflected_changes": delta,
            "threshold": 5,
            "recent_releases": recent_releases
        },
        "saved_preferences": {
            "preferred_language": state.get("preferred_language"),
            "optional_modules": state.get("optional_modules")
        },
        "readme_state": readme_info,
        "metadata": meta,
        "detected_stack": stack,
        "badges": badges,
        "env_vars": env_vars,
        "media_assets": media,
        "detected_locales": locales,
        "skills_catalog": skills_cat,
        "tree": get_clean_tree(root)
    }


def reset_counter(
    root: Path,
    lang: Optional[str] = None,
    modules_csv: Optional[str] = None
) -> Dict[str, Any]:
    state = load_state()
    total_entries, _ = count_total_changelog_entries(root)
    meta = resolve_polyglot_metadata(root)

    state["last_sync_entries"] = total_entries
    state["last_synced_version"] = meta["version"]
    if lang:
        state["preferred_language"] = lang.lower().strip()
    if modules_csv is not None:
        mods = {m.strip().lower() for m in modules_csv.split(",") if m.strip()}
        state["optional_modules"] = {
            "comparative_table": "comparative" in mods or "1" in mods or "all" in mods,
            "architecture_security": "architecture" in mods or "2" in mods or "all" in mods,
            "repository_structure": "structure" in mods or "3" in mods or "all" in mods,
        }
    state["updated_at"] = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")
    save_state(state)

    return {
        "status": "counter_reset",
        "last_sync_entries": total_entries,
        "unreflected_changes": 0,
        "synced_version": meta["version"],
        "preferred_language": state.get("preferred_language"),
        "optional_modules": state.get("optional_modules")
    }


def verify_readme(root: Path, target_file: str = "README.md") -> Dict[str, Any]:
    """
    Audits the generated README for:
    1. Non-empty content
    2. Unresolved placeholders (TODO, TBD, [INSERT, <REPOSITORY_NAME>)
    3. Broken relative file links ([label](relative/path))
    """
    rpath = root / target_file
    if not rpath.exists():
        return {"status": "error", "message": f"{target_file} does not exist."}

    content = rpath.read_text(encoding="utf-8", errors="replace")
    issues: List[str] = []

    placeholder_hits = re.findall(
        r"\b(?:TODO|TBD|FIXME)\b|\[REPOSITORY_NAME\]|\[VERSION\]|<Repository Name>",
        content
    )
    if placeholder_hits:
        issues.append(f"Unresolved placeholders detected: {sorted(list(set(placeholder_hits)))}")

    content_no_code = re.sub(r"```.*?```", "", content, flags=re.DOTALL)

    broken_links: List[str] = []
    for m in re.finditer(r"\[[^\]]+\]\(([^)]+)\)", content_no_code):
        raw_link = m.group(1).strip().split()[0]
        if (
            not raw_link
            or raw_link.startswith(("http://", "https://", "mailto:", "#"))
        ):
            continue
        clean_rel = raw_link.split("#")[0].split("?")[0]
        if clean_rel and not (root / clean_rel).exists():
            broken_links.append(clean_rel)

    if broken_links:
        issues.append(f"Broken relative links pointing to non-existent files: {sorted(list(set(broken_links)))}")

    return {
        "status": "clean" if not issues else "issues_found",
        "file": target_file,
        "line_count": len(content.splitlines()),
        "issues": issues
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Deterministic Polyglot README Engine v2.0.0")
    parser.add_argument("--root", type=str, default=".", help="Repository root path")
    parser.add_argument("--inspect", action="store_true", help="Inspect metadata, badges, and 5-change cadence")
    parser.add_argument("--force", action="store_true", help="Force generation on explicit user request")
    parser.add_argument("--reset-counter", action="store_true", help="Reset changelog counter to 0 after updating README")
    parser.add_argument("--lang", type=str, default=None, help="Persist selected language code (es, en, bi)")
    parser.add_argument("--modules", type=str, default=None, help="Persist selected optional modules (e.g. '2,3' or 'architecture,structure')")
    parser.add_argument("--verify", action="store_true", help="Verify generated README for broken links or placeholders")
    parser.add_argument("--file", type=str, default="README.md", help="Target README filename for --verify")

    args = parser.parse_args()
    root = Path(args.root).resolve()

    if args.inspect:
        print(json.dumps(inspect_repository(root, force=args.force), indent=2, ensure_ascii=False))
        return 0

    if args.reset_counter:
        print(json.dumps(reset_counter(root, lang=args.lang, modules_csv=args.modules), indent=2, ensure_ascii=False))
        return 0

    if args.verify:
        res = verify_readme(root, target_file=args.file)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0 if res["status"] == "clean" else 1

    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
