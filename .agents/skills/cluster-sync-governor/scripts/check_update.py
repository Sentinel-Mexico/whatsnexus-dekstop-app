#!/usr/bin/env python3
"""
24-Hour Update Check Gate for cluster-sync-governor
Zero external dependencies (Python 3.10+ standard library).
"""

import argparse
import json
import sys
import time
import urllib.request
from pathlib import Path
from typing import Any, Dict, Optional

SKILL_NAME = "cluster-sync-governor"
LOCAL_VERSION = "1.1.0"
REMOTE_CATALOG_URL = (
    "https://raw.githubusercontent.com/Sentinel-Mexico/"
    "Cluster-Skills-for-Agents-STLMexico/main/catalog.json"
)
CACHE_TTL_SECONDS = 86400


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


def check_update(force: bool = False) -> Dict[str, Any]:
    cache_file = _prepare_cache_file()
    now = int(time.time())
    if not force and cache_file.exists():
        try:
            cached = json.loads(cache_file.read_text(encoding="utf-8"))
            if isinstance(cached, dict) and (now - int(cached.get("checked_at", 0))) < CACHE_TTL_SECONDS:
                return {**cached, "from_cache": True}
        except Exception:
            pass

    remote_version = LOCAL_VERSION
    status = "offline_fallback"
    try:
        req = urllib.request.Request(
            REMOTE_CATALOG_URL,
            headers={"User-Agent": f"SentinelMexico-SkillUpdater/{SKILL_NAME}"},
        )
        with urllib.request.urlopen(req, timeout=3.5) as resp:
            catalog = json.loads(resp.read().decode("utf-8"))
        remote_version = next(
            (i.get("version", LOCAL_VERSION) for i in catalog.get("skills", []) if SKILL_NAME in (i.get("id"), i.get("name"))),
            LOCAL_VERSION,
        )
        status = "update_available" if parse_semver(remote_version) > parse_semver(LOCAL_VERSION) else "up_to_date"
    except Exception:
        pass

    result: Dict[str, Any] = {
        "skill": SKILL_NAME,
        "local_version": LOCAL_VERSION,
        "remote_version": remote_version,
        "status": status,
        "checked_at": now,
        "from_cache": False,
    }
    try:
        cache_file.write_text(json.dumps(result, indent=2), encoding="utf-8")
    except Exception:
        pass
    return result


def main() -> int:
    parser = argparse.ArgumentParser(description="24h Update Check Gate")
    parser.add_argument("--force", action="store_true", help="Bypass 24h cache")
    parser.add_argument("--soft", action="store_true", help="Always return exit code 0")
    args = parser.parse_args()
    print(json.dumps(check_update(force=args.force), indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
