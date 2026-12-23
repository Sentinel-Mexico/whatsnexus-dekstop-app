# Universal Version Synchronizer (v2.0.0) — Technical Reference

## 1. Contextual Detection Matrix

| Target Category | Example Files | Matched Pattern Examples |
| :--- | :--- | :--- |
| **Dedicated Plaintext** | `version.txt`, `VERSION`, `.version`, `release.txt` | `2.1.0` (single-line or standalone SemVer token) |
| **JSON Manifests** | `package.json`, `composer.json`, `manifest.json` | `"version": "2.1.0"` |
| **TOML / YAML Configs** | `pyproject.toml`, `Cargo.toml` | `version = "2.1.0"`, `app_version: "2.1.0"` |
| **Source Code Constants** | `src/version.ts`, `src/config.py`, `constants.js` | `export const APP_VERSION = "2.1.0"`, `VERSION = '2.1.0'` |
| **Frontend UI Components** | `Footer.tsx`, `Sidebar.vue`, `index.html`, `App.svelte` | `<span>v2.1.0</span>`, `<div>Version: 2.1.0</div>` |
| **Documentation & Badges** | `README.md`, `readme.md`, `docs/*.md` | `shields.io/badge/version-2.1.0-blue`, `# App v2.1.0` |

---

## 2. Historical & Dependency Lockfile Shield
To prevent false-positive corruption, `sync_version.py` strictly ignores:
- **Changelogs:** `changelog.md`, `changelog-dev.md`, `CHANGELOG.md`, `HISTORY.md` (governed exclusively by `git-push-governor`).
- **Dependency Lockfiles:** `package-lock.json`, `yarn.lock`, `pnpm-lock.yaml`, `Cargo.lock`, `poetry.lock`, `uv.lock`, `composer.lock`.
- **Binary & Large Artifacts:** Any file containing null bytes (`\x00` in the first 1024 bytes) or exceeding `2 MB`.

---

## 3. Integration with `semver-governor` and `git-push-governor`
1. `semver-governor` bumps the primary manifest and writes `base_version` and `new_version` into `.agent/semver-ledger.json`, then triggers `sync_version.py --sync`.
2. `sync_version.py --sync` uses `base_version` to find every file still holding the old version string and updates it to `new_version`.
3. `git-push-governor` runs a final pre-push hook verification before creating the atomic release commit.
