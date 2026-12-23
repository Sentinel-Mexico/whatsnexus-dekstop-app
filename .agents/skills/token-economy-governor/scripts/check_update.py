#!/usr/bin/env python3
"""
24-Hour Update Check Gate for token-economy-governor
Zero external dependencies (Python 3.10+ standard library).
"""

import argparse
import json
import sys
import time
import urllib.request
from pathlib import Path

SKILL_NAME = "token-economy-governor"
LOCAL_VERSION = "1.4.0"
REMOTE_CATALOG_URL = (
    "https://raw.githubusercontent.com/Sentinel-Mexico/"
    "Cluster-Skills-for-Agents-STLMexico/main/catalog.json"
)
CACHE_TTL_SECONDS = 86400  # 24 hours


def parse_semver(ver: str) -> tuple:
    parts = (ver.split("-")[0].split("+")[0]).split(".")
    return tuple(int(p) if p.isdigit() else 0 for p in (parts + ["0", "0", "0"])[:3])


def check_update(force: bool = False) -> dict:
    skill_root = Path(__file__).resolve().parent.parent
    cache_dir = skill_root / "assets"
    cache_dir.mkdir(parents=True, exist_ok=True)
    cache_file = cache_dir / ".update_cache.json"

    now = int(time.time())
    if not force and cache_file.exists():
        try:
            cached = json.loads(cache_file.read_text(encoding="utf-8"))
            if now - int(cached.get("checked_at", 0)) < CACHE_TTL_SECONDS:
                cached["from_cache"] = True
                return cached
        except Exception:
            pass

    remote_version = LOCAL_VERSION
    status = "up_to_date"
    try:
        req = urllib.request.Request(
            REMOTE_CATALOG_URL,
            headers={"User-Agent": f"SentinelMexico-SkillUpdater/{SKILL_NAME}"}
        )
        with urllib.request.urlopen(req, timeout=3.5) as resp:
            catalog = json.loads(resp.read().decode("utf-8"))
            for item in catalog.get("skills", []):
                if item.get("id") == SKILL_NAME or item.get("name") == SKILL_NAME:
                    remote_version = item.get("version", LOCAL_VERSION)
                    break
        if parse_semver(remote_version) > parse_semver(LOCAL_VERSION):
            status = "update_available"
    except Exception:
        status = "offline_fallback"

    result = {
        "skill": SKILL_NAME,
        "local_version": LOCAL_VERSION,
        "remote_version": remote_version,
        "status": status,
        "checked_at": now,
        "from_cache": False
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

    res = check_update(force=args.force)
    print(json.dumps(res, indent=2))
    return 0


if __name__ == "__main__":
    sys.exit(main())
