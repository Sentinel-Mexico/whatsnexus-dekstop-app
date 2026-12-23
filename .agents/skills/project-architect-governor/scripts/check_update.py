#!/usr/bin/env python3
"""
Deterministic Update Check Gate for Sentinel Mexico Skills.
Checks remote SKILL.md version on GitHub with a 24-hour local cache.
"""
import argparse
import json
import re
import sys
import time
import urllib.request
from pathlib import Path

CACHE_TTL_SECONDS = 86400  # 24 hours
RAW_BASE_URL = "https://raw.githubusercontent.com/Sentinel-Mexico/Cluster-Skills-for-Agents-STLMexico/main"


def parse_frontmatter(text: str) -> dict:
    match = re.match(r"^---\s*\n(.*?)\n---", text, re.DOTALL)
    if not match:
        return {}
    block = match.group(1)
    data = {}
    ver_match = re.search(r'version:\s*["\']?([0-9]+\.[0-9]+\.[0-9]+[^"\'\s]*)["\']?', block)
    origin_match = re.search(r'skill-origin:\s*["\']?([^"\'\n]+)["\']?', block)
    name_match = re.search(r'^name:\s*["\']?([^"\'\n]+)["\']?', block, re.MULTILINE)
    if ver_match:
        data["version"] = ver_match.group(1).strip()
    if origin_match:
        data["skill_origin"] = origin_match.group(1).strip()
    if name_match:
        data["name"] = name_match.group(1).strip()
    return data


def version_tuple(v: str) -> tuple:
    clean = v.split("-")[0].split("+")[0]
    parts = [int(x) if x.isdigit() else 0 for x in clean.split(".")]
    while len(parts) < 3:
        parts.append(0)
    return tuple(parts[:3])


def check_update(force: bool = False) -> dict:
    skill_dir = Path(__file__).resolve().parent.parent
    skill_md = skill_dir / "SKILL.md"
    cache_dir = skill_dir / "assets"
    cache_file = cache_dir / ".update_cache.json"

    if not skill_md.exists():
        return {"update_available": False, "error": "Local SKILL.md not found"}

    local_meta = parse_frontmatter(skill_md.read_text(encoding="utf-8", errors="replace"))
    local_ver = local_meta.get("version", "2.0.0")
    skill_name = local_meta.get("name", "project-architect-governor")
    skill_origin = local_meta.get("skill_origin", f"skills/{skill_name}").strip("/")

    now = int(time.time())
    if not force and cache_file.exists():
        try:
            cached = json.loads(cache_file.read_text(encoding="utf-8"))
            if now - cached.get("checked_at", 0) < CACHE_TTL_SECONDS:
                return {
                    "update_available": cached.get("update_available", False),
                    "current": local_ver,
                    "latest": cached.get("latest", local_ver),
                    "skill": skill_name,
                    "cached": True
                }
        except Exception:
            pass

    remote_url = f"{RAW_BASE_URL}/{skill_origin}/SKILL.md"
    remote_ver = local_ver
    update_available = False

    try:
        req = urllib.request.Request(remote_url, headers={"User-Agent": "Sentinel-Skill-Updater/2.0"})
        with urllib.request.urlopen(req, timeout=3) as resp:
            if resp.status == 200:
                remote_text = resp.read().decode("utf-8", errors="replace")
                remote_meta = parse_frontmatter(remote_text)
                remote_ver = remote_meta.get("version", local_ver)
                update_available = version_tuple(remote_ver) > version_tuple(local_ver)
    except Exception:
        return {
            "update_available": False,
            "current": local_ver,
            "latest": local_ver,
            "skill": skill_name,
            "offline": True
        }

    try:
        cache_dir.mkdir(parents=True, exist_ok=True)
        cache_file.write_text(
            json.dumps({
                "checked_at": now,
                "update_available": update_available,
                "current": local_ver,
                "latest": remote_ver,
                "skill": skill_name
            }, indent=2),
            encoding="utf-8"
        )
    except Exception:
        pass

    return {
        "update_available": update_available,
        "current": local_ver,
        "latest": remote_ver,
        "skill": skill_name,
        "cached": False
    }


def main() -> int:
    parser = argparse.ArgumentParser(description="Sentinel Mexico Skill Update Checker")
    parser.add_argument("--force", action="store_true", help="Bypass 24-hour cache")
    args = parser.parse_args()
    print(json.dumps(check_update(force=args.force)))
    return 0


if __name__ == "__main__":
    sys.exit(main())
