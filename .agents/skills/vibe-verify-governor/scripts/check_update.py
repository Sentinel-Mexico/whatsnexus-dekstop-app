#!/usr/bin/env python3
"""
24-Hour Update Check Gate for vibe-verify-governor
Zero external dependencies (Python 3.10+ standard library).
"""

import argparse
import json
import sys
import time
import urllib.request
from pathlib import Path
from typing import Any, Dict, Optional

SKILL_NAME = "vibe-verify-governor"
LOCAL_VERSION = "1.4.0"
REMOTE_CATALOG_URL = (
    "https://raw.githubusercontent.com/Sentinel-Mexico/"
    "Cluster-Skills-for-Agents-STLMexico/main/catalog.json"
)
CACHE_TTL_SECONDS = 86400  # 24 hours


def _to_int(part: str) -> int:
    return int(part) if part.isdigit() else 0


def parse_semver(ver: str) -> tuple:
    clean_parts = ver.split("-")[0].split("+")[0].split(".")
    padded = (clean_parts + ["0", "0", "0"])[:3]
    return tuple(map(_to_int, padded))


def _prepare_cache_file() -> Path:
    cache_dir = Path(__file__).resolve().parent.parent / "assets"
    cache_dir.mkdir(parents=True, exist_ok=True)
    return cache_dir / ".update_cache.json"


def _dict_or_none(data: Any) -> Optional[Dict[str, Any]]:
    return data if isinstance(data, dict) else None


def _load_json_file(path: Path) -> Optional[Dict[str, Any]]:
    try:
        return _dict_or_none(json.loads(path.read_text(encoding="utf-8")))
    except Exception:
        return None


def _is_fresh_cache(cached: Optional[Dict[str, Any]], now: int) -> bool:
    if not isinstance(cached, dict):
        return False
    return (now - int(cached.get("checked_at", 0))) < CACHE_TTL_SECONDS


def _format_if_fresh(cached: Optional[Dict[str, Any]], now: int) -> Optional[Dict[str, Any]]:
    if not _is_fresh_cache(cached, now):
        return None
    return {**cached, "from_cache": True}


def _read_valid_cache(cache_file: Path, now: int) -> Optional[Dict[str, Any]]:
    if not cache_file.exists():
        return None
    return _format_if_fresh(_load_json_file(cache_file), now)


def _get_cached_or_none(cache_file: Path, force: bool, now: int) -> Optional[Dict[str, Any]]:
    if force:
        return None
    return _read_valid_cache(cache_file, now)


def _matches_skill(item: Dict[str, Any]) -> bool:
    return SKILL_NAME in (item.get("id"), item.get("name"))


def _extract_remote_version(catalog: Dict[str, Any]) -> str:
    return next(
        (i.get("version", LOCAL_VERSION) for i in catalog.get("skills", []) if _matches_skill(i)),
        LOCAL_VERSION
    )


def _compare_status(remote_ver: str) -> str:
    if parse_semver(remote_ver) > parse_semver(LOCAL_VERSION):
        return "update_available"
    return "up_to_date"


def _urlopen_read(req: urllib.request.Request) -> str:
    with urllib.request.urlopen(req, timeout=3.5) as resp:
        return resp.read().decode("utf-8")


def _fetch_remote_version() -> tuple:
    req = urllib.request.Request(
        REMOTE_CATALOG_URL,
        headers={"User-Agent": f"SentinelMexico-SkillUpdater/{SKILL_NAME}"}
    )
    try:
        remote_ver = _extract_remote_version(json.loads(_urlopen_read(req)))
        return remote_ver, _compare_status(remote_ver)
    except Exception:
        return LOCAL_VERSION, "offline_fallback"


def _write_cache_safe(cache_file: Path, result: Dict[str, Any]) -> None:
    try:
        cache_file.write_text(json.dumps(result, indent=2), encoding="utf-8")
    except Exception:
        pass


def check_update(force: bool = False) -> Dict[str, Any]:
    cache_file = _prepare_cache_file()
    now = int(time.time())
    cached = _get_cached_or_none(cache_file, force, now)
    if cached is not None:
        return cached
    remote_version, status = _fetch_remote_version()
    result: Dict[str, Any] = {
        "skill": SKILL_NAME,
        "local_version": LOCAL_VERSION,
        "remote_version": remote_version,
        "status": status,
        "checked_at": now,
        "from_cache": False
    }
    _write_cache_safe(cache_file, result)
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description="24h Update Check Gate")
    parser.add_argument("--force", action="store_true", help="Bypass 24h cache")
    parser.add_argument("--soft", action="store_true", help="Always return exit code 0")
    args = parser.parse_args()

    res = check_update(force=args.force)
    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
