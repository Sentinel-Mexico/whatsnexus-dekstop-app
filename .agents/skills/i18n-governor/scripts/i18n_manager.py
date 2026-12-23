#!/usr/bin/env python3
"""
Deterministic Universal i18n & Localization Governor Engine (v2.0.0).
Works across any standalone or monorepo project (Sentinel Mexico & Public Open Source).
Subsystems:
1. Interactive Configuration & 51-Language Catalog Manager (--list-51 / --configure)
2. Strict '/locale/' Directory Enforcer & Domain Context Lock (--normalize-dirs)
3. Zero-Hardcoding Source Code AST/Regex Scanner (--scan-hardcoded)
4. 100% Key Parity, Placeholder Integrity & Anti-Untranslated-Copy Auditor (--audit)
5. Token-Optimized Differential Extractor & Atomic Patch Injector (--get-diff / --apply-patch)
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

CANONICAL_LOCALE_DIR_NAME = "locale"

LEGACY_LOCALE_DIR_NAMES: Set[str] = {
    "locales", "languages", "lang", "i18n", "translations", "messages"
}

ALL_CANDIDATE_LOCALE_DIRS: Set[str] = {CANONICAL_LOCALE_DIR_NAME} | LEGACY_LOCALE_DIR_NAMES

IGNORED_DIRS: Set[str] = {
    "node_modules", ".git", ".next", ".turbo", ".nuxt", "dist", "build",
    "out", "coverage", "__pycache__", ".pytest_cache", ".venv", "venv",
    "env", "target", "vendor", ".agent", ".agents", ".claude", ".cursor",
    ".windsurf", "skills", "templates"
}

KNOWN_WORKSPACES: Set[str] = {
    "frontend", "backend", "api", "app", "web", "mobile", "desktop",
    "admin", "client", "server", "public", "shared", "core"
}

UNIVERSAL_WHITELIST_TERMS: Set[str] = {
    "OK", "ID", "UUID", "HTTP", "HTTPS", "API", "REST", "GraphQL", "WebRTC",
    "JSON", "YAML", "TOML", "XML", "CSV", "PDF", "HTML", "CSS", "SQL",
    "JWT", "OAuth", "OAuth2", "SSH", "SSL", "TLS", "TCP", "UDP", "IP",
    "URL", "URI", "DNS", "FPS", "MB", "GB", "TB", "KB", "ms", "px", "rem",
    "GitHub", "GitLab", "Docker", "Kubernetes", "Linux", "Windows", "macOS",
    "Android", "iOS", "Electron", "React", "Next.js", "Vue", "Python",
    "TypeScript", "JavaScript", "Rust", "Go", "Sentinel Mexico", "MIT"
}

PLACEHOLDER_RE = re.compile(
    r"(\{\{[^{}]+\}\}|\{[a-zA-Z0-9_.-]+\}|%[sdif]|\$\{[^{}]+\}|\$t\([^)]+\))"
)


def load_51_catalog() -> Dict[str, Any]:
    catalog_path = Path(__file__).resolve().parent.parent / "assets" / "languages-51.json"
    if catalog_path.exists():
        try:
            return json.loads(catalog_path.read_text(encoding="utf-8"))
        except Exception:
            pass
    return {"version": "2.0.0", "total_languages": 0, "languages": []}


def get_valid_51_codes() -> Dict[str, Dict[str, str]]:
    cat = load_51_catalog()
    mapping: Dict[str, Dict[str, str]] = {}
    for item in cat.get("languages", []):
        code = item["code"]
        mapping[code.lower()] = item
    return mapping


def normalize_lang_code(raw_code: str, valid_map: Dict[str, Dict[str, str]]) -> Optional[str]:
    cleaned = raw_code.strip().replace("_", "-")
    low = cleaned.lower()
    if low in valid_map:
        return valid_map[low]["code"]
    return None


def get_config_path(root: Path) -> Path:
    return root / ".agent" / "i18n-config.json"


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


def discover_workspaces_and_locale_dirs(root: Path) -> Dict[str, Dict[str, Any]]:
    """
    Discovers all active environments (root or monorepo workspaces like frontend, backend, api)
    and identifies their canonical `/locale/` directory as well as any legacy locale folders.
    """
    workspaces: Dict[str, Dict[str, Any]] = {}

    detected_sub_envs: List[Path] = []
    for child in sorted(root.iterdir()):
        if not child.is_dir() or child.name in IGNORED_DIRS or child.name.startswith("."):
            continue
        if (
            child.name.lower() in KNOWN_WORKSPACES
            or (child / "package.json").exists()
            or (child / "pyproject.toml").exists()
            or (child / "Cargo.toml").exists()
            or (child / "locale").is_dir()
            or (child / "src").is_dir()
        ):
            if child.name.lower() not in ({"src", "public", "assets", "config", "docs", "scripts", "tests", "test"} | ALL_CANDIDATE_LOCALE_DIRS):
                detected_sub_envs.append(child)

    target_roots: List[Tuple[str, Path]] = []
    if detected_sub_envs:
        for env_path in detected_sub_envs:
            target_roots.append((env_path.name, env_path))
        if (root / CANONICAL_LOCALE_DIR_NAME).is_dir():
            target_roots.insert(0, ("root", root))
    else:
        target_roots.append(("root", root))

    for domain_name, domain_root in target_roots:
        canonical_dir = domain_root / CANONICAL_LOCALE_DIR_NAME
        legacy_dirs: List[Path] = []

        for current_dir, dirs, _ in os.walk(domain_root):
            dirs[:] = [
                d for d in sorted(dirs)
                if d not in IGNORED_DIRS
                and not d.startswith(".")
                and not (domain_name == "root" and any((domain_root / d) == sub for sub in detected_sub_envs))
            ]
            dpath = Path(current_dir)
            if dpath == canonical_dir:
                continue
            if dpath.name.lower() in ALL_CANDIDATE_LOCALE_DIRS:
                legacy_dirs.append(dpath)

        existing_json = sorted([f.name for f in canonical_dir.glob("*.json")]) if canonical_dir.exists() else []
        workspaces[domain_name] = {
            "domain": domain_name,
            "domain_root": str(domain_root.relative_to(root)) if domain_root != root else ".",
            "canonical_locale_dir": str(canonical_dir.relative_to(root)),
            "canonical_exists": canonical_dir.exists(),
            "existing_locale_files": existing_json,
            "legacy_dirs_detected": [str(p.relative_to(root)) for p in legacy_dirs]
        }

    return workspaces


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


def normalize_to_canonical_locale_dir(root: Path) -> Dict[str, Any]:
    """
    Consolidates any translation files found in legacy folders (locales/, src/i18n/, messages/, etc.)
    into the strict canonical `/locale/` directory for each isolated workspace domain.
    """
    workspaces = discover_workspaces_and_locale_dirs(root)
    migrated_actions: List[Dict[str, Any]] = []

    for domain, info in workspaces.items():
        canonical_dir = root / info["canonical_locale_dir"]
        canonical_dir.mkdir(parents=True, exist_ok=True)

        for legacy_rel in info["legacy_dirs_detected"]:
            legacy_path = root / legacy_rel
            if not legacy_path.exists():
                continue
            for jfile in sorted(legacy_path.glob("*.json")):
                dest_file = canonical_dir / jfile.name
                try:
                    legacy_data = flatten_dict(json.loads(jfile.read_text(encoding="utf-8")))
                except Exception:
                    continue

                if dest_file.exists():
                    try:
                        dest_data = flatten_dict(json.loads(dest_file.read_text(encoding="utf-8")))
                    except Exception:
                        dest_data = {}
                    for k, val in legacy_data.items():
                        if k not in dest_data or not dest_data[k]:
                            dest_data[k] = val
                    merged = unflatten_dict(dest_data)
                else:
                    merged = unflatten_dict(legacy_data)

                dest_file.write_text(json.dumps(merged, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
                migrated_actions.append({
                    "domain": domain,
                    "from": str(jfile.relative_to(root)),
                    "to": str(dest_file.relative_to(root)),
                    "keys_merged": len(legacy_data)
                })
                jfile.unlink()

            try:
                if not any(legacy_path.iterdir()):
                    legacy_path.rmdir()
            except Exception:
                pass

    return {
        "status": "normalized",
        "enforced_folder_name": "/locale/",
        "migrations": migrated_actions,
        "workspaces": discover_workspaces_and_locale_dirs(root)
    }


def load_blueprint_i18n_hints(root: Path) -> Dict[str, Any]:
    """Reads optional .agent/project-blueprint.json for source_locale and user custom_brand_terms."""
    bp_path = root / ".agent" / "project-blueprint.json"
    hints: Dict[str, Any] = {"source_locale": None, "custom_brand_terms": []}
    if not bp_path.is_file():
        return hints
    try:
        bp = json.loads(bp_path.read_text(encoding="utf-8"))
        integ = bp.get("integrations", {}) if isinstance(bp.get("integrations"), dict) else {}
        if integ.get("primary_language"):
            hints["source_locale"] = str(integ["primary_language"]).strip()
        brand = bp.get("brand_profile", {}) if isinstance(bp.get("brand_profile"), dict) else {}
        terms: List[str] = []
        for k in ("brand_name", "author_name"):
            val = str(brand.get(k, "")).strip()
            if val and val not in terms:
                terms.append(val)
        for item in brand.get("custom_brand_terms", []) or []:
            s = str(item).strip()
            if s and s not in terms:
                terms.append(s)
        pname = str(bp.get("project_name", "")).strip()
        if pname and pname not in terms:
            terms.append(pname)
        hints["custom_brand_terms"] = terms
    except Exception:
        pass
    return hints


def resolve_flexible_locale(raw_code: str, valid_map: Dict[str, Dict[str, Any]]) -> str:
    """
    Normalizes via the 51-language catalog when matched, or accepts any valid BCP-47 locale tag
    (e.g. 'ca', 'eu', 'gl', 'es-MX', 'en-GB') so users can choose any base locale freely.
    """
    norm = normalize_lang_code(raw_code, valid_map)
    if norm:
        return norm
    cleaned = raw_code.strip()
    if re.fullmatch(r"[A-Za-z]{2,3}(?:-[A-Za-z0-9]{2,8})*", cleaned):
        return cleaned
    return ""


def configure_project_i18n(
    root: Path,
    primary_raw: str,
    targets_raw: str,
    normalize_dirs: bool = True
) -> Dict[str, Any]:
    valid_map = get_valid_51_codes()
    bp_hints = load_blueprint_i18n_hints(root)
    primary_input = primary_raw.strip() if primary_raw and primary_raw.strip() else (bp_hints["source_locale"] or "")
    primary_code = resolve_flexible_locale(primary_input, valid_map) if primary_input else ""
    if not primary_code:
        return {
            "status": "error",
            "code": "INVALID_PRIMARY_LANGUAGE",
            "message": f"Invalid or missing source locale '{primary_raw}'."
        }

    selected_targets: List[str] = []
    if targets_raw.strip().lower() in ("all", "51", "*", "todos"):
        selected_targets = [
            item["code"] for item in load_51_catalog().get("languages", [])
            if item["code"] != primary_code
        ]
    else:
        invalid_codes: List[str] = []
        for token in re.split(r"[,;\s]+", targets_raw.strip()):
            if not token:
                continue
            norm = resolve_flexible_locale(token, valid_map)
            if not norm:
                invalid_codes.append(token)
            elif norm != primary_code and norm not in selected_targets:
                selected_targets.append(norm)
        if invalid_codes:
            return {
                "status": "error",
                "code": "INVALID_TARGET_LANGUAGES",
                "message": f"Invalid target locale code(s): {invalid_codes}"
            }

    if normalize_dirs:
        normalize_to_canonical_locale_dir(root)

    workspaces = discover_workspaces_and_locale_dirs(root)
    initialized_files: List[str] = []

    for domain, info in workspaces.items():
        locale_dir = root / info["canonical_locale_dir"]
        locale_dir.mkdir(parents=True, exist_ok=True)

        primary_file = locale_dir / f"{primary_code}.json"
        if not primary_file.exists():
            app_title = (bp_hints["custom_brand_terms"][0] if bp_hints["custom_brand_terms"] else root.name)
            starter = {
                "app": {
                    "title": app_title,
                    "description": "Bienvenido a la aplicación" if primary_code == "es" else "Welcome to the application"
                }
            }
            primary_file.write_text(json.dumps(starter, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
            initialized_files.append(str(primary_file.relative_to(root)))

        for tcode in selected_targets:
            tfile = locale_dir / f"{tcode}.json"
            if not tfile.exists():
                tfile.write_text("{}\n", encoding="utf-8")
                initialized_files.append(str(tfile.relative_to(root)))

    lang_info = valid_map.get(primary_code.lower(), {"code": primary_code, "name": primary_code, "native_name": primary_code})
    config_payload = {
        "schema_version": "2.1.0",
        "configured_at": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
        "primary_language": primary_code,
        "primary_language_info": lang_info,
        "target_languages": selected_targets,
        "total_target_languages": len(selected_targets),
        "custom_whitelist": bp_hints["custom_brand_terms"],
        "canonical_directory_rule": "/locale/",
        "zero_hardcoding_enforced": True,
        "domains": list(workspaces.keys())
    }
    config_file = save_project_config(root, config_payload)

    return {
        "status": "configured",
        "config_path": str(config_file.relative_to(root)),
        "primary_language": primary_code,
        "target_languages": selected_targets,
        "custom_brand_terms": bp_hints["custom_brand_terms"],
        "domains_configured": list(workspaces.keys()),
        "initialized_files": initialized_files
    }


def is_whitelisted_identical(text: str, custom_whitelist: Set[str]) -> bool:
    s = text.strip()
    if not s:
        return True
    low_whitelist = {w.strip().lower() for w in custom_whitelist if w.strip()}
    if s in UNIVERSAL_WHITELIST_TERMS or s in custom_whitelist or s.lower() in low_whitelist:
        return True
    if re.match(r"^[\d\s\W_]+$", s):
        return True
    if PLACEHOLDER_RE.fullmatch(s):
        return True
    if re.fullmatch(r"[A-Z0-9]{2,5}", s):
        return True
    return False


def extract_placeholders(text: str) -> List[str]:
    return sorted(PLACEHOLDER_RE.findall(text))


def inspect_domain_parity(
    root: Path,
    locale_dir: Path,
    primary_code: str,
    required_targets: List[str],
    custom_whitelist: Set[str]
) -> Dict[str, Any]:
    if not locale_dir.exists():
        return {
            "status": "missing_locale_dir",
            "message": f"Canonical directory '{locale_dir.relative_to(root)}' does not exist."
        }

    primary_file = locale_dir / f"{primary_code}.json"
    if not primary_file.exists():
        return {
            "status": "missing_primary_file",
            "message": f"Primary reference file '{primary_file.relative_to(root)}' does not exist."
        }

    try:
        primary_keys = flatten_dict(json.loads(primary_file.read_text(encoding="utf-8")))
    except Exception as e:
        return {
            "status": "invalid_primary_json",
            "message": f"Failed to parse {primary_file.name}: {e}"
        }

    existing_stems = [
        f.stem for f in sorted(locale_dir.glob("*.json"))
        if f.stem != primary_code
    ]
    all_targets: List[str] = list(required_targets)
    for stem in existing_stems:
        if stem not in all_targets:
            all_targets.append(stem)

    discrepancies: Dict[str, Dict[str, Any]] = {}
    language_progress: Dict[str, Dict[str, Any]] = {}

    for tcode in all_targets:
        tfile = locale_dir / f"{tcode}.json"
        if not tfile.exists():
            discrepancies[tcode] = {
                "file_missing": True,
                "missing_or_empty_keys": primary_keys,
                "untranslated_copied_keys": {},
                "broken_placeholder_keys": {}
            }
            language_progress[tcode] = {
                "file_exists": False,
                "translated_keys": 0,
                "total_required": len(primary_keys),
                "completion_pct": 0.0
            }
            continue

        try:
            target_keys = flatten_dict(json.loads(tfile.read_text(encoding="utf-8")))
        except Exception:
            target_keys = {}

        missing_or_empty: Dict[str, str] = {}
        untranslated_copies: Dict[str, str] = {}
        broken_placeholders: Dict[str, Dict[str, Any]] = {}
        orphan_extra_keys: List[str] = [k for k in target_keys if k not in primary_keys]

        for k, base_val in primary_keys.items():
            if k not in target_keys or not str(target_keys[k]).strip():
                missing_or_empty[k] = base_val
                continue

            t_val = str(target_keys[k])

            if (
                t_val.strip() == base_val.strip()
                and len(base_val.strip()) > 2
                and not is_whitelisted_identical(base_val, custom_whitelist)
            ):
                untranslated_copies[k] = base_val

            base_ph = extract_placeholders(base_val)
            target_ph = extract_placeholders(t_val)
            if base_ph != target_ph:
                broken_placeholders[k] = {
                    "primary_value": base_val,
                    "target_value": t_val,
                    "expected_placeholders": base_ph,
                    "found_placeholders": target_ph
                }

        valid_count = len(primary_keys) - len(missing_or_empty) - len(untranslated_copies) - len(broken_placeholders)
        valid_count = max(0, valid_count)
        pct = round((valid_count / len(primary_keys)) * 100.0, 2) if primary_keys else 100.0

        language_progress[tcode] = {
            "file_exists": True,
            "translated_keys": valid_count,
            "total_required": len(primary_keys),
            "completion_pct": pct,
            "orphan_keys_count": len(orphan_extra_keys)
        }

        if missing_or_empty or untranslated_copies or broken_placeholders:
            discrepancies[tcode] = {
                "file_missing": False,
                "missing_count": len(missing_or_empty),
                "untranslated_copy_count": len(untranslated_copies),
                "broken_placeholder_count": len(broken_placeholders),
                "missing_or_empty_keys": missing_or_empty,
                "untranslated_copied_keys": untranslated_copies,
                "broken_placeholder_keys": broken_placeholders
            }

    return {
        "status": "synced" if not discrepancies else "incomplete_translations",
        "primary_language": primary_code,
        "primary_file": primary_file.name,
        "total_primary_keys": len(primary_keys),
        "target_languages_checked": all_targets,
        "language_progress": language_progress,
        "discrepancies": discrepancies
    }


def scan_hardcoded_strings(root: Path, max_findings: int = 80) -> Dict[str, Any]:
    """
    Scans UI and backend source files (.tsx, .jsx, .vue, .svelte, .html, .py, .ts, .js)
    for hardcoded user-facing strings while honoring blueprint `custom_brand_terms`.
    """
    code_extensions = {".tsx", ".jsx", ".vue", ".svelte", ".html", ".py", ".ts", ".js"}
    bp_hints = load_blueprint_i18n_hints(root)
    cfg = load_project_config(root) or {}
    brand_whitelist: Set[str] = set(bp_hints["custom_brand_terms"]) | set(cfg.get("custom_whitelist", []))

    patterns = [
        (
            "jsx_html_text_node",
            re.compile(r">\s*([A-ZÁÉÍÓÚÑ¡¿][A-Za-zÁÉÍÓÚáéíóúñÑ0-9\s,.:;¡!¿?\-]{3,80})\s*<")
        ),
        (
            "ui_attribute_literal",
            re.compile(
                r'\b(?:placeholder|title|alt|aria-label|label|helperText|emptyText)\s*=\s*["\']([A-Za-zÁÉÍÓÚáéíóúñÑ¡¿][^"\'{}]{2,80})["\']'
            )
        ),
        (
            "notification_or_dialog_literal",
            re.compile(
                r'\b(?:alert|confirm|toast(?:\.(?:success|error|info|warning))?|notification\.(?:open|error|success)|QMessageBox\.(?:warning|information|critical))\s*\(\s*["\']([A-Za-zÁÉÍÓÚáéíóúñÑ¡¿][^"\'{}]{3,100})["\']'
            )
        ),
    ]

    findings: List[Dict[str, Any]] = []
    files_scanned = 0

    for dirpath, dirnames, filenames in os.walk(root):
        dirnames[:] = [
            d for d in sorted(dirnames)
            if d not in IGNORED_DIRS and not d.startswith(".") and d.lower() not in ALL_CANDIDATE_LOCALE_DIRS
        ]
        for fname in sorted(filenames):
            fpath = Path(dirpath) / fname
            if fpath.suffix.lower() not in code_extensions:
                continue
            if any(k in fname.lower() for k in (".test.", ".spec.", ".min.", "vite.config", "tailwind.config", "eslint")):
                continue

            files_scanned += 1
            try:
                lines = fpath.read_text(encoding="utf-8", errors="ignore").splitlines()
            except Exception:
                continue

            rel_path = fpath.relative_to(root).as_posix()
            for idx, line in enumerate(lines, start=1):
                stripped = line.strip()
                if stripped.startswith(("//", "#", "/*", "*", "<!--")):
                    continue
                if re.search(r"(\$t\s*\(|\bt\s*\(|i18n\.|useTranslations|formatMessage)", stripped):
                    continue

                for pat_name, regex in patterns:
                    for m in regex.finditer(stripped):
                        literal = m.group(1).strip()
                        if is_whitelisted_identical(literal, brand_whitelist):
                            continue
                        if "/" in literal or "http" in literal.lower() or "==" in literal:
                            continue
                        slug = re.sub(r"[^a-z0-9]+", "_", literal.lower()).strip("_")[:28]
                        findings.append({
                            "file": rel_path,
                            "line": idx,
                            "pattern": pat_name,
                            "hardcoded_text": literal,
                            "suggested_key": f"ui.{fpath.stem.lower()}.{slug}"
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
        "status": "clean" if not findings else "hardcoded_strings_detected",
        "files_scanned": files_scanned,
        "findings_count": len(findings),
        "findings": findings
    }


def run_full_audit(root: Path, check_hardcoded: bool = False) -> Tuple[int, Dict[str, Any]]:
    config = load_project_config(root)
    workspaces = discover_workspaces_and_locale_dirs(root)

    if not config:
        return 1, {
            "status": "configuration_required",
            "message": (
                "i18n-governor has not been configured for this project yet. "
                "Prompt the user to choose: (1) Primary reference language, and (2) Target languages from the 51-language catalog, "
                "then run: python3 scripts/i18n_manager.py --configure --primary <code> --targets <code1,code2,...>"
            ),
            "detected_workspaces": workspaces,
            "available_languages_count": 51
        }

    bp_hints = load_blueprint_i18n_hints(root)
    primary_code = config["primary_language"]
    target_codes = config.get("target_languages", [])
    custom_whitelist = set(config.get("custom_whitelist", [])) | set(bp_hints["custom_brand_terms"])

    has_legacy_dirs = any(len(w["legacy_dirs_detected"]) > 0 for w in workspaces.values())
    overall_workspaces: Dict[str, Any] = {}
    all_synced = True

    for domain, info in workspaces.items():
        locale_dir = root / info["canonical_locale_dir"]
        report = inspect_domain_parity(
            root=root,
            locale_dir=locale_dir,
            primary_code=primary_code,
            required_targets=target_codes,
            custom_whitelist=custom_whitelist
        )
        if report.get("status") != "synced":
            all_synced = False
        overall_workspaces[domain] = {
            "canonical_locale_dir": info["canonical_locale_dir"],
            "legacy_dirs_detected": info["legacy_dirs_detected"],
            "report": report
        }

    hardcoded_report = scan_hardcoded_strings(root) if check_hardcoded else None
    hardcoded_clean = (not hardcoded_report) or (hardcoded_report["status"] == "clean")

    final_ok = all_synced and (not has_legacy_dirs) and hardcoded_clean
    verdict = {
        "status": "synced" if final_ok else "action_required",
        "primary_language": primary_code,
        "configured_target_languages": target_codes,
        "non_standard_locale_dirs_detected": has_legacy_dirs,
        "workspaces": overall_workspaces,
    }
    if hardcoded_report is not None:
        verdict["hardcoded_scan"] = hardcoded_report

    return (0 if final_ok else 1), verdict


def get_diff_payload(root: Path, domain_target: str, lang_code: str) -> Dict[str, Any]:
    config = load_project_config(root)
    if not config:
        return {"status": "error", "message": "Project not configured. Run --configure first."}

    primary_code = config["primary_language"]
    custom_whitelist = set(config.get("custom_whitelist", []))
    workspaces = discover_workspaces_and_locale_dirs(root)

    matched_info = workspaces.get(domain_target)
    if not matched_info and len(workspaces) == 1:
        matched_info = next(iter(workspaces.values()))
    if not matched_info:
        return {"status": "error", "message": f"Workspace domain '{domain_target}' not found. Available: {list(workspaces.keys())}"}

    locale_dir = root / matched_info["canonical_locale_dir"]
    report = inspect_domain_parity(
        root=root,
        locale_dir=locale_dir,
        primary_code=primary_code,
        required_targets=config.get("target_languages", []),
        custom_whitelist=custom_whitelist
    )

    disc = report.get("discrepancies", {}).get(lang_code, {})
    to_translate: Dict[str, str] = {}
    to_translate.update(disc.get("missing_or_empty_keys", {}))
    to_translate.update(disc.get("untranslated_copied_keys", {}))
    for k, binfo in disc.get("broken_placeholder_keys", {}).items():
        to_translate[k] = binfo["primary_value"]

    valid_map = get_valid_51_codes()
    target_meta = valid_map.get(lang_code.lower(), {"code": lang_code})

    return {
        "status": "diff_ready",
        "domain": matched_info["domain"],
        "locale_dir": matched_info["canonical_locale_dir"],
        "primary_language": primary_code,
        "target_language": lang_code,
        "target_language_info": target_meta,
        "keys_requiring_translation_count": len(to_translate),
        "source_keys": to_translate
    }


def apply_patch(
    root: Path,
    domain_target: str,
    lang_code: str,
    patch_json_or_path: str,
    prune_orphans: bool = True
) -> Dict[str, Any]:
    config = load_project_config(root)
    workspaces = discover_workspaces_and_locale_dirs(root)
    matched_info = workspaces.get(domain_target)
    if not matched_info and len(workspaces) == 1:
        matched_info = next(iter(workspaces.values()))
    if not matched_info:
        return {"status": "error", "message": f"Workspace domain '{domain_target}' not found."}

    locale_dir = root / matched_info["canonical_locale_dir"]
    locale_dir.mkdir(parents=True, exist_ok=True)
    target_file = locale_dir / f"{lang_code}.json"

    candidate_path = Path(patch_json_or_path)
    if candidate_path.exists() and candidate_path.is_file():
        raw_patch = candidate_path.read_text(encoding="utf-8")
    else:
        raw_patch = patch_json_or_path

    try:
        patch_data = flatten_dict(json.loads(raw_patch))
    except Exception as e:
        return {"status": "error", "message": f"Invalid JSON patch payload: {e}"}

    existing_data: Dict[str, str] = {}
    if target_file.exists():
        try:
            existing_data = flatten_dict(json.loads(target_file.read_text(encoding="utf-8")))
        except Exception:
            existing_data = {}

    existing_data.update(patch_data)

    if prune_orphans and config:
        primary_file = locale_dir / f"{config['primary_language']}.json"
        if primary_file.exists():
            try:
                primary_keys = set(flatten_dict(json.loads(primary_file.read_text(encoding="utf-8"))).keys())
                existing_data = {k: v for k, v in existing_data.items() if k in primary_keys}
            except Exception:
                pass

    restructured = unflatten_dict(existing_data)
    target_file.write_text(json.dumps(restructured, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")

    return {
        "status": "applied",
        "domain": matched_info["domain"],
        "file": str(target_file.relative_to(root)),
        "keys_injected": len(patch_data),
        "total_keys_in_file": len(existing_data)
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Deterministic Universal i18n Governor v2.1.0")
    parser.add_argument("--root", type=str, default=".", help="Project root directory")
    parser.add_argument("--list-51", action="store_true", help="Output the official 51-language catalog JSON")
    parser.add_argument("--configure", action="store_true", help="Configure canonical source locale and target languages")
    parser.add_argument("--primary", "--source-locale", dest="primary", type=str, help="Canonical source locale code (e.g. es, en, fr; falls back to .agent/project-blueprint.json)")
    parser.add_argument("--targets", type=str, default="", help="Comma-separated target language codes, or 'all'")
    parser.add_argument("--normalize-dirs", action="store_true", help="Migrate any legacy locale folders into canonical /locale/")
    parser.add_argument("--scan-hardcoded", action="store_true", help="Scan source code for hardcoded UI/system strings")
    parser.add_argument("--audit", action="store_true", help="Audit all configured languages for 100%% parity and zero fallbacks")
    parser.add_argument("--check-hardcoded", action="store_true", help="Include hardcoded string scan inside --audit")
    parser.add_argument("--get-diff", action="store_true", help="Extract untranslated/missing keys for a domain and target language")
    parser.add_argument("--apply-patch", type=str, help="JSON string or path to JSON file with translated key-value pairs")
    parser.add_argument("--env", type=str, default="root", help="Target workspace domain (e.g. root, frontend, backend, api)")
    parser.add_argument("--target", type=str, help="Target language code (e.g. en, fr, de, ja)")

    args = parser.parse_args()
    root = Path(args.root).resolve()

    if args.list_51:
        print(json.dumps(load_51_catalog(), indent=2, ensure_ascii=False))
        return 0

    if args.normalize_dirs:
        print(json.dumps(normalize_to_canonical_locale_dir(root), indent=2, ensure_ascii=False))
        return 0

    if args.configure:
        bp_hints = load_blueprint_i18n_hints(root)
        eff_primary = args.primary or bp_hints.get("source_locale") or ""
        if not eff_primary or not args.targets:
            print(json.dumps({"status": "error", "message": "--primary/--source-locale and --targets are required with --configure (or set primary_language in .agent/project-blueprint.json)"}))
            return 1
        res = configure_project_i18n(root, primary_raw=eff_primary, targets_raw=args.targets)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0 if res.get("status") == "configured" else 1

    if args.scan_hardcoded:
        res = scan_hardcoded_strings(root)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0 if res["status"] == "clean" else 1

    if args.audit:
        code, res = run_full_audit(root, check_hardcoded=args.check_hardcoded)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return code

    if args.get_diff:
        if not args.target:
            print(json.dumps({"status": "error", "message": "--target <code> is required with --get-diff"}))
            return 1
        res = get_diff_payload(root, domain_target=args.env, lang_code=args.target)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0 if res.get("status") == "diff_ready" else 1

    if args.apply_patch:
        if not args.target:
            print(json.dumps({"status": "error", "message": "--target <code> is required with --apply-patch"}))
            return 1
        res = apply_patch(root, domain_target=args.env, lang_code=args.target, patch_json_or_path=args.apply_patch)
        print(json.dumps(res, indent=2, ensure_ascii=False))
        return 0 if res.get("status") == "applied" else 1

    parser.print_help()
    return 0


if __name__ == "__main__":
    sys.exit(main())
