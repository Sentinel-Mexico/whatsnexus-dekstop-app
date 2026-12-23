#!/usr/bin/env python3
"""
Sentinel Mexico · Deterministic Skill Update Check Gate
Skill: seo-aeo-geo-content-architect
Standard: agentskills.io
Zero external dependencies (Python 3 standard library only).
"""

import json
import os
import re
import sys
import time
import urllib.error
import urllib.request

CACHE_TTL_SECONDS = 86400  # 24 horas
DEFAULT_REPO = "Sentinel-Mexico/Cluster-Skills-for-Agents-STLMexico"
DEFAULT_SKILL = "seo-aeo-geo-content-architect"
HTTP_TIMEOUT_SECONDS = 3.0


def parse_semver(version_str: str) -> tuple[int, ...]:
    """Convierte una cadena SemVer en tupla de enteros para comparación."""
    if not version_str:
        return (0, 0, 0)
    nums = re.findall(r"\d+", version_str)
    return tuple(int(x) for x in nums) if nums else (0, 0, 0)


def extract_skill_metadata(skill_md_path: str) -> dict[str, str]:
    """Extrae name, version, skill-origin y repository del frontmatter de SKILL.md."""
    metadata = {
        "name": DEFAULT_SKILL,
        "version": "1.0.0",
        "origin": f"skills/{DEFAULT_SKILL}",
        "repository": DEFAULT_REPO,
    }
    if not os.path.isfile(skill_md_path):
        return metadata

    try:
        with open(skill_md_path, "r", encoding="utf-8", errors="ignore") as fh:
            content = fh.read(4096)

        name_match = re.search(r"^name:\s*([^\s\n\r]+)", content, re.MULTILINE)
        if name_match:
            metadata["name"] = name_match.group(1).strip("'\"")

        ver_match = re.search(
            r"^\s*version:\s*[\"']?([0-9A-Za-z.\-+]+)[\"']?",
            content,
            re.MULTILINE,
        )
        if ver_match:
            metadata["version"] = ver_match.group(1).strip()

        origin_match = re.search(
            r"^\s*skill-origin:\s*[\"']?([^\"'\n\r]+)[\"']?",
            content,
            re.MULTILINE,
        )
        if origin_match:
            metadata["origin"] = origin_match.group(1).strip().strip("/")

        repo_match = re.search(
            r"^\s*repository:\s*[\"']?([^\"'\n\r]+)[\"']?",
            content,
            re.MULTILINE,
        )
        if repo_match:
            raw_repo = repo_match.group(1).strip()
            gh_match = re.search(r"github\.com/([A-Za-z0-9_.-]+/[A-Za-z0-9_.-]+)", raw_repo)
            if gh_match:
                metadata["repository"] = gh_match.group(1).removesuffix(".git")
            elif "/" in raw_repo and not raw_repo.startswith("http"):
                metadata["repository"] = raw_repo
    except OSError:
        pass

    return metadata


def save_cache(cache_path: str, assets_dir: str) -> None:
    """Persiste el timestamp de la última verificación en assets/.update_cache.json."""
    try:
        os.makedirs(assets_dir, exist_ok=True)
        with open(cache_path, "w", encoding="utf-8") as fh:
            json.dump({"last_check_timestamp": time.time()}, fh, indent=2)
    except OSError:
        pass


def main() -> None:
    force_check = "--force" in sys.argv

    script_dir = os.path.dirname(os.path.abspath(__file__))
    skill_dir = os.path.dirname(script_dir)
    skill_md_path = os.path.join(skill_dir, "SKILL.md")
    assets_dir = os.path.join(skill_dir, "assets")
    cache_path = os.path.join(assets_dir, ".update_cache.json")

    local_meta = extract_skill_metadata(skill_md_path)
    skill_name = local_meta["name"]
    local_version = local_meta["version"]
    skill_origin = local_meta["origin"] or f"skills/{skill_name}"
    repo_slug = local_meta["repository"] or DEFAULT_REPO

    if not force_check and os.path.isfile(cache_path):
        try:
            with open(cache_path, "r", encoding="utf-8") as fh:
                cache_data = json.load(fh)
            last_ts = float(cache_data.get("last_check_timestamp", 0))
            if (time.time() - last_ts) < CACHE_TTL_SECONDS:
                print(json.dumps({"update_available": False, "cached": True}))
                sys.exit(0)
        except (OSError, ValueError, TypeError, json.JSONDecodeError):
            pass

    remote_url = f"https://raw.githubusercontent.com/{repo_slug}/main/{skill_origin}/SKILL.md"

    try:
        req = urllib.request.Request(
            remote_url,
            headers={
                "User-Agent": "Sentinel-Mexico-SEO-AEO-GEO-Updater/1.0",
                "Accept": "text/plain",
            },
        )
        with urllib.request.urlopen(req, timeout=HTTP_TIMEOUT_SECONDS) as response:
            if response.status != 200:
                save_cache(cache_path, assets_dir)
                print(json.dumps({"update_available": False}))
                sys.exit(0)
            remote_raw = response.read(4096).decode("utf-8", errors="replace")

        save_cache(cache_path, assets_dir)

        ver_match = re.search(
            r"^\s*version:\s*[\"']?([0-9A-Za-z.\-+]+)[\"']?",
            remote_raw,
            re.MULTILINE,
        )
        if not ver_match:
            print(json.dumps({"update_available": False}))
            sys.exit(0)

        remote_version = ver_match.group(1).strip()
        if parse_semver(remote_version) > parse_semver(local_version):
            output = {
                "update_available": True,
                "current_version": local_version,
                "latest_version": remote_version,
                "skill_name": skill_name,
                "repo": repo_slug,
            }
            print(json.dumps(output))
        else:
            print(json.dumps({"update_available": False}))
        sys.exit(0)

    except (urllib.error.URLError, urllib.error.HTTPError, TimeoutError, OSError, ValueError):
        save_cache(cache_path, assets_dir)
        print(json.dumps({"update_available": False}))
        sys.exit(0)


if __name__ == "__main__":
    main()
