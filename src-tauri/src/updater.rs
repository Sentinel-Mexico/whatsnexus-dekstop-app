use reqwest::redirect::Policy;
use serde_json::{json, Value};
use sha2::{Digest, Sha256};
use std::fs::{self, File, OpenOptions};
use std::io::{self, Read, Write};
use std::path::{Path, PathBuf};
use std::process::Command;
use std::sync::atomic::Ordering;
use std::time::{Duration, Instant, SystemTime, UNIX_EPOCH};
use tauri::{AppHandle, Emitter, Manager};

use crate::security::{is_safe_github_release_url, sanitize_id};
use crate::state::{app_data_dir, secure_dir_permissions, AppState, PackageKind, PendingUpdate};
use crate::webviews::UI_WEBVIEW_LABEL;

#[cfg(unix)]
use std::os::unix::fs::PermissionsExt;

const RELEASES_LATEST_URL: &str =
    "https://api.github.com/repos/Sentinel-Mexico/whatsnexus-dekstop-app/releases/latest";
const RELEASES_FALLBACK_PAGE: &str =
    "https://github.com/Sentinel-Mexico/whatsnexus-dekstop-app/releases";
const UPDATER_USER_AGENT: &str = "WhatsNexus-Desktop-Updater";

/// Parses a `major.minor.patch` version string (strips leading `v` and ignores `-pre`/`+build`).
pub fn parse_semver(raw: &str) -> Option<(u64, u64, u64)> {
    let cleaned = raw
        .trim()
        .trim_start_matches(['v', 'V'])
        .split(['-', '+'])
        .next()?;
    let mut parts = cleaned.split('.');
    let major = parts.next()?.parse::<u64>().ok()?;
    let minor = parts.next().unwrap_or("0").parse::<u64>().ok()?;
    let patch = parts.next().unwrap_or("0").parse::<u64>().ok()?;
    Some((major, minor, patch))
}

pub fn is_newer_version(latest: &str, current: &str) -> bool {
    match (parse_semver(latest), parse_semver(current)) {
        (Some(l), Some(c)) => l > c,
        _ => false,
    }
}

#[cfg(target_os = "linux")]
pub fn detect_linux_package_kind() -> PackageKind {
    if std::env::var_os("APPIMAGE").is_some() {
        return PackageKind::LinuxAppImage;
    }
    if Path::new("/var/lib/dpkg/status").exists() {
        return PackageKind::LinuxDeb;
    }
    if Path::new("/var/lib/rpm").exists() {
        return PackageKind::LinuxRpm;
    }
    PackageKind::LinuxAppImage
}

#[cfg(not(target_os = "linux"))]
pub fn detect_linux_package_kind() -> PackageKind {
    PackageKind::LinuxAppImage
}

fn arch_matches(name_lower: &str, arch: &str) -> bool {
    match arch {
        "x86_64" => {
            name_lower.contains("amd64")
                || name_lower.contains("x86_64")
                || name_lower.contains("x64")
        }
        "aarch64" => name_lower.contains("arm64") || name_lower.contains("aarch64"),
        other => name_lower.contains(&other.to_ascii_lowercase()),
    }
}

/// Extracts a lowercase 64-character SHA-256 hex digest from `"sha256:<hex>"` or bare `<hex>`.
pub fn extract_sha256_digest(raw: &str) -> Option<String> {
    let trimmed = raw.trim();
    let hex_part = trimmed
        .strip_prefix("sha256:")
        .or_else(|| trimmed.strip_prefix("SHA256:"))
        .unwrap_or(trimmed)
        .trim();
    if hex_part.len() == 64 && hex_part.bytes().all(|b| b.is_ascii_hexdigit()) {
        Some(hex_part.to_ascii_lowercase())
    } else {
        None
    }
}

/// Parses a standard `SHA256SUMS` file (`<hex>  <name>` or `<hex> *<name>`) for a target asset.
pub fn parse_sha256_for_asset(sums_content: &str, asset_name: &str) -> Option<String> {
    let target = asset_name.trim();
    for line in sums_content.lines() {
        let trimmed = line.trim();
        if trimmed.is_empty() || trimmed.starts_with('#') {
            continue;
        }
        let mut parts = trimmed.splitn(2, char::is_whitespace);
        let hash_raw = parts.next()?;
        let rest = parts.next()?.trim().trim_start_matches('*');
        let basename = Path::new(rest)
            .file_name()
            .and_then(|n| n.to_str())
            .unwrap_or(rest);
        if rest == target || basename == target {
            return extract_sha256_digest(hash_raw);
        }
    }
    None
}

/// Streams a file and verifies its SHA-256 digest matches `expected_hex`.
pub fn verify_file_sha256(path: &Path, expected_hex: &str) -> Result<(), String> {
    let expected = extract_sha256_digest(expected_hex)
        .ok_or_else(|| "Invalid expected SHA-256 digest format".to_string())?;
    let mut file = File::open(path).map_err(|e| format!("Failed to open update for hashing: {e}"))?;
    let mut hasher = Sha256::new();
    let mut buf = [0u8; 64 * 1024];
    loop {
        let n = file
            .read(&mut buf)
            .map_err(|e| format!("Failed to read update for hashing: {e}"))?;
        if n == 0 {
            break;
        }
        hasher.update(&buf[..n]);
    }
    let digest = hasher.finalize();
    let actual: String = digest.iter().map(|b| format!("{b:02x}")).collect();
    if actual == expected {
        Ok(())
    } else {
        Err("Downloaded update SHA-256 checksum mismatch".to_string())
    }
}

/// Selects the best matching native release asset for the current OS and CPU architecture.
pub fn select_release_asset(
    assets: &[Value],
    os: &str,
    arch: &str,
    preferred_linux: Option<PackageKind>,
) -> Option<(String, String, u64, PackageKind, Option<String>)> {
    let candidates: Vec<(String, String, u64, String, Option<String>)> = assets
        .iter()
        .filter_map(|asset| {
            let name = asset.get("name")?.as_str()?.to_string();
            let url = asset.get("browser_download_url")?.as_str()?.to_string();
            if !is_safe_github_release_url(&url) {
                return None;
            }
            let size = asset.get("size").and_then(|v| v.as_u64()).unwrap_or(0);
            let digest = asset
                .get("digest")
                .and_then(|v| v.as_str())
                .and_then(extract_sha256_digest);
            let lower = name.to_ascii_lowercase();
            Some((name, url, size, lower, digest))
        })
        .collect();

    let pick_by = |ext: &str, require_arch: bool, prefer_setup: bool| -> Option<(String, String, u64, Option<String>)> {
        let mut best: Option<(String, String, u64, Option<String>)> = None;
        for (name, url, size, lower, digest) in &candidates {
            if !lower.ends_with(ext) {
                continue;
            }
            if require_arch && !arch_matches(lower, arch) {
                continue;
            }
            if prefer_setup && lower.contains("setup") {
                return Some((name.clone(), url.clone(), *size, digest.clone()));
            }
            if best.is_none() {
                best = Some((name.clone(), url.clone(), *size, digest.clone()));
            }
        }
        best
    };

    match os {
        "linux" => {
            let pref = preferred_linux.unwrap_or(PackageKind::LinuxDeb);
            let order = match pref {
                PackageKind::LinuxAppImage => [
                    (".appimage", PackageKind::LinuxAppImage),
                    (".deb", PackageKind::LinuxDeb),
                    (".rpm", PackageKind::LinuxRpm),
                ],
                PackageKind::LinuxRpm => [
                    (".rpm", PackageKind::LinuxRpm),
                    (".deb", PackageKind::LinuxDeb),
                    (".appimage", PackageKind::LinuxAppImage),
                ],
                _ => [
                    (".deb", PackageKind::LinuxDeb),
                    (".appimage", PackageKind::LinuxAppImage),
                    (".rpm", PackageKind::LinuxRpm),
                ],
            };
            for (ext, kind) in &order {
                if let Some((n, u, s, d)) = pick_by(ext, true, false) {
                    return Some((n, u, s, kind.clone(), d));
                }
            }
            for (ext, kind) in &order {
                if let Some((n, u, s, d)) = pick_by(ext, false, false) {
                    return Some((n, u, s, kind.clone(), d));
                }
            }
            None
        }
        "windows" => {
            if let Some((n, u, s, d)) = pick_by(".exe", true, true) {
                return Some((n, u, s, PackageKind::WindowsExe, d));
            }
            if let Some((n, u, s, d)) = pick_by(".exe", false, true) {
                return Some((n, u, s, PackageKind::WindowsExe, d));
            }
            if let Some((n, u, s, d)) = pick_by(".msi", true, false) {
                return Some((n, u, s, PackageKind::WindowsMsi, d));
            }
            if let Some((n, u, s, d)) = pick_by(".msi", false, false) {
                return Some((n, u, s, PackageKind::WindowsMsi, d));
            }
            None
        }
        "macos" => {
            if let Some((n, u, s, d)) = pick_by(".dmg", true, false) {
                return Some((n, u, s, PackageKind::MacDmg, d));
            }
            if let Some((n, u, s, d)) = pick_by(".dmg", false, false) {
                return Some((n, u, s, PackageKind::MacDmg, d));
            }
            None
        }
        _ => None,
    }
}

fn verify_magic_bytes(path: &Path, kind: &PackageKind) -> Result<(), String> {
    let mut file = File::open(path).map_err(|e| format!("Failed to open downloaded update: {e}"))?;
    let meta = file
        .metadata()
        .map_err(|e| format!("Failed to inspect downloaded update: {e}"))?;
    if meta.len() == 0 {
        return Err("Downloaded update package is empty".to_string());
    }
    let mut header = [0u8; 8];
    let n = file
        .read(&mut header)
        .map_err(|e| format!("Failed to read update header: {e}"))?;
    let slice = &header[..n];

    let valid = match kind {
        PackageKind::LinuxDeb => slice.starts_with(b"!<arch>\n"),
        PackageKind::LinuxAppImage => slice.starts_with(b"\x7fELF"),
        PackageKind::LinuxRpm => slice.starts_with(&[0xed, 0xab, 0xee, 0xdb]),
        PackageKind::WindowsExe => slice.starts_with(b"MZ"),
        PackageKind::WindowsMsi => slice.starts_with(&[0xd0, 0xcf, 0x11, 0xe0]),
        PackageKind::MacDmg => meta.len() > 0,
    };

    if valid {
        Ok(())
    } else {
        Err("Downloaded update file failed integrity header verification".to_string())
    }
}

pub async fn check_for_updates(app: AppHandle, silent: bool) -> Result<Value, String> {
    let current = app.package_info().version.to_string();

    let client = match reqwest::Client::builder()
        .timeout(Duration::from_secs(12))
        .user_agent(UPDATER_USER_AGENT)
        .build()
    {
        Ok(c) => c,
        Err(e) => {
            if !silent {
                let _ = app.emit_to(UI_WEBVIEW_LABEL, "update-error", json!({ "message": e.to_string() }));
            }
            return Ok(json!({ "success": false, "error": e.to_string(), "currentVersion": current }));
        }
    };

    let resp = match client.get(RELEASES_LATEST_URL).send().await {
        Ok(r) => r,
        Err(e) => {
            if !silent {
                let _ = app.emit_to(UI_WEBVIEW_LABEL, "update-error", json!({ "message": e.to_string() }));
            }
            return Ok(json!({ "success": false, "error": e.to_string(), "currentVersion": current }));
        }
    };

    if !resp.status().is_success() {
        let msg = format!("GitHub API HTTP {}", resp.status());
        if !silent {
            let _ = app.emit_to(UI_WEBVIEW_LABEL, "update-error", json!({ "message": msg }));
        }
        return Ok(json!({ "success": false, "error": msg, "currentVersion": current }));
    }

    let data = match resp.json::<Value>().await {
        Ok(v) => v,
        Err(_) => {
            let msg = "Invalid release response".to_string();
            if !silent {
                let _ = app.emit_to(UI_WEBVIEW_LABEL, "update-error", json!({ "message": msg }));
            }
            return Ok(json!({ "success": false, "error": msg, "currentVersion": current }));
        }
    };

    let tag = data
        .get("tag_name")
        .and_then(|v| v.as_str())
        .unwrap_or("")
        .trim_start_matches(['v', 'V'])
        .to_string();
    let release_url = data
        .get("html_url")
        .and_then(|v| v.as_str())
        .unwrap_or(RELEASES_FALLBACK_PAGE)
        .to_string();

    let available = !tag.is_empty() && is_newer_version(&tag, &current);
    let assets = data
        .get("assets")
        .and_then(|v| v.as_array())
        .cloned()
        .unwrap_or_default();

    let preferred_linux = if cfg!(target_os = "linux") {
        Some(detect_linux_package_kind())
    } else {
        None
    };

    let selected = if available {
        select_release_asset(&assets, std::env::consts::OS, std::env::consts::ARCH, preferred_linux)
    } else {
        None
    };

    let (asset_name, asset_size, can_auto_install) = if let Some((name, url, size, kind, mut expected_sha256)) = selected {
        if expected_sha256.is_none() {
            let sums_url = assets.iter().find_map(|a| {
                let n = a.get("name")?.as_str()?.to_ascii_lowercase();
                if n == "sha256sums" || n == "sha256sums.txt" {
                    let u = a.get("browser_download_url")?.as_str()?;
                    if is_safe_github_release_url(u) {
                        return Some(u.to_string());
                    }
                }
                None
            });
            if let Some(sums_url) = sums_url {
                if let Ok(sums_resp) = client.get(&sums_url).send().await {
                    if sums_resp.status().is_success() {
                        if let Ok(body) = sums_resp.text().await {
                            expected_sha256 = parse_sha256_for_asset(&body, &name);
                        }
                    }
                }
            }
        }
        if let Some(state) = app.try_state::<AppState>() {
            if let Ok(mut pending) = state.pending_update.lock() {
                *pending = Some(PendingUpdate {
                    version: tag.clone(),
                    asset_name: name.clone(),
                    download_url: url,
                    expected_size: size,
                    expected_sha256,
                    release_url: release_url.clone(),
                    package_kind: kind,
                    downloaded_path: None,
                });
            }
        }
        (Some(name), size, true)
    } else {
        if !available {
            if let Some(state) = app.try_state::<AppState>() {
                if let Ok(mut pending) = state.pending_update.lock() {
                    *pending = None;
                }
            }
        }
        (None, 0, false)
    };

    let info = json!({
        "version": tag,
        "currentVersion": current,
        "releaseUrl": release_url,
        "assetName": asset_name,
        "assetSize": asset_size,
        "canAutoInstall": can_auto_install,
        "silent": silent,
    });

    if available {
        let _ = app.emit_to(UI_WEBVIEW_LABEL, "update-available", &info);
    } else if !silent {
        let _ = app.emit_to(UI_WEBVIEW_LABEL, "update-not-available", &info);
    }

    Ok(json!({
        "success": true,
        "updateAvailable": available,
        "version": tag,
        "currentVersion": current,
        "releaseUrl": release_url,
        "assetName": asset_name,
        "assetSize": asset_size,
        "canAutoInstall": can_auto_install,
    }))
}

pub async fn download_update(app: AppHandle) -> Result<Value, String> {
    let mut pending = app
        .try_state::<AppState>()
        .and_then(|s| s.pending_update.lock().ok().and_then(|g| g.clone()));

    if pending.is_none() {
        let _ = check_for_updates(app.clone(), true).await?;
        pending = app
            .try_state::<AppState>()
            .and_then(|s| s.pending_update.lock().ok().and_then(|g| g.clone()));
    }

    let pending = pending.ok_or_else(|| {
        let msg = "No compatible update package found for this system".to_string();
        let _ = app.emit_to(UI_WEBVIEW_LABEL, "update-error", json!({ "message": msg }));
        msg
    })?;

    if !is_safe_github_release_url(&pending.download_url) {
        let msg = "Blocked unsafe update download URL".to_string();
        let _ = app.emit_to(UI_WEBVIEW_LABEL, "update-error", json!({ "message": msg }));
        return Err(msg);
    }

    let updates_dir = app_data_dir(&app).join("updates");
    secure_dir_permissions(&updates_dir);

    // Clean stale partial downloads
    if let Ok(entries) = fs::read_dir(&updates_dir) {
        for entry in entries.flatten() {
            let p = entry.path();
            if p.extension().and_then(|e| e.to_str()) == Some("part") {
                let _ = fs::remove_file(&p);
            }
        }
    }

    let safe_name = sanitize_id(&pending.asset_name.replace('.', "_")).replace("_deb", ".deb")
        .replace("_AppImage", ".AppImage")
        .replace("_rpm", ".rpm")
        .replace("_exe", ".exe")
        .replace("_msi", ".msi")
        .replace("_dmg", ".dmg");
    let final_filename = if safe_name.contains('.') {
        safe_name
    } else {
        format!("whatsnexus_update_{}", sanitize_id(&pending.version))
    };
    let final_path = updates_dir.join(&final_filename);
    let part_path = updates_dir.join(format!("{final_filename}.part"));

    let redirect_policy = Policy::custom(|attempt| {
        if attempt.previous().len() >= 10 {
            return attempt.error("Too many redirects while downloading update");
        }
        if !is_safe_github_release_url(attempt.url().as_str()) {
            return attempt.error("Blocked redirect to non-GitHub host");
        }
        attempt.follow()
    });

    let client = reqwest::Client::builder()
        .timeout(Duration::from_secs(300))
        .user_agent(UPDATER_USER_AGENT)
        .redirect(redirect_policy)
        .build()
        .map_err(|e| {
            let msg = format!("Failed to initialize updater client: {e}");
            let _ = app.emit_to(UI_WEBVIEW_LABEL, "update-error", json!({ "message": msg }));
            msg
        })?;

    let mut resp = client
        .get(&pending.download_url)
        .send()
        .await
        .map_err(|e| {
            let msg = format!("Failed to download update: {e}");
            let _ = app.emit_to(UI_WEBVIEW_LABEL, "update-error", json!({ "message": msg }));
            msg
        })?;

    if !resp.status().is_success() {
        let msg = format!("Update download failed with HTTP {}", resp.status());
        let _ = app.emit_to(UI_WEBVIEW_LABEL, "update-error", json!({ "message": msg }));
        return Err(msg);
    }

    let content_length = resp.content_length().unwrap_or(0);
    let total = if content_length > 0 {
        content_length
    } else {
        pending.expected_size
    };

    let mut file = File::create(&part_path).map_err(|e| {
        let msg = format!("Failed to create temporary update file: {e}");
        let _ = app.emit_to(UI_WEBVIEW_LABEL, "update-error", json!({ "message": msg }));
        msg
    })?;

    let mut transferred: u64 = 0;
    let mut last_emit = Instant::now();
    let mut last_pct: i32 = -1;

    while let Some(chunk) = resp.chunk().await.map_err(|e| {
        let _ = fs::remove_file(&part_path);
        let msg = format!("Download interrupted: {e}");
        let _ = app.emit_to(UI_WEBVIEW_LABEL, "update-error", json!({ "message": msg }));
        msg
    })? {
        if let Err(e) = file.write_all(&chunk) {
            let _ = fs::remove_file(&part_path);
            let msg = format!("Failed to write update data: {e}");
            let _ = app.emit_to(UI_WEBVIEW_LABEL, "update-error", json!({ "message": msg }));
            return Err(msg);
        }
        transferred += chunk.len() as u64;
        let pct = if total > 0 {
            ((transferred as f64 / total as f64) * 100.0).min(100.0).round() as i32
        } else {
            0
        };
        if last_emit.elapsed() >= Duration::from_millis(120) || (pct - last_pct).abs() >= 2 {
            last_emit = Instant::now();
            last_pct = pct;
            let _ = app.emit_to(
                UI_WEBVIEW_LABEL,
                "download-progress",
                json!({
                    "percent": pct,
                    "transferred": transferred,
                    "total": total,
                }),
            );
        }
    }

    let _ = file.flush();
    drop(file);

    if transferred == 0 || (content_length > 0 && transferred != content_length) {
        let _ = fs::remove_file(&part_path);
        let msg = "Downloaded update file is incomplete".to_string();
        let _ = app.emit_to(UI_WEBVIEW_LABEL, "update-error", json!({ "message": msg }));
        return Err(msg);
    }

    if let Err(e) = verify_magic_bytes(&part_path, &pending.package_kind) {
        let _ = fs::remove_file(&part_path);
        let _ = app.emit_to(UI_WEBVIEW_LABEL, "update-error", json!({ "message": e }));
        return Err(e);
    }

    if let Some(ref expected_sha256) = pending.expected_sha256 {
        if let Err(e) = verify_file_sha256(&part_path, expected_sha256) {
            let _ = fs::remove_file(&part_path);
            let _ = app.emit_to(UI_WEBVIEW_LABEL, "update-error", json!({ "message": e }));
            return Err(e);
        }
    }

    if final_path.exists() {
        let _ = fs::remove_file(&final_path);
    }
    fs::rename(&part_path, &final_path).map_err(|e| {
        let _ = fs::remove_file(&part_path);
        let msg = format!("Failed to finalize downloaded update: {e}");
        let _ = app.emit_to(UI_WEBVIEW_LABEL, "update-error", json!({ "message": msg }));
        msg
    })?;

    #[cfg(unix)]
    {
        let mode = match pending.package_kind {
            PackageKind::LinuxAppImage => 0o755,
            _ => 0o600,
        };
        let _ = fs::set_permissions(&final_path, fs::Permissions::from_mode(mode));
    }

    if let Some(state) = app.try_state::<AppState>() {
        if let Ok(mut guard) = state.pending_update.lock() {
            if let Some(ref mut p) = *guard {
                p.downloaded_path = Some(final_path.clone());
            }
        }
    }

    let _ = app.emit_to(
        UI_WEBVIEW_LABEL,
        "download-progress",
        json!({ "percent": 100, "transferred": transferred, "total": transferred }),
    );
    let _ = app.emit_to(
        UI_WEBVIEW_LABEL,
        "update-downloaded",
        json!({
            "version": pending.version,
            "assetName": pending.asset_name,
            "path": final_path.to_string_lossy().to_string(),
        }),
    );

    Ok(json!({
        "success": true,
        "version": pending.version,
        "assetName": pending.asset_name,
    }))
}

#[cfg(target_os = "linux")]
fn resolve_relaunch_exe() -> PathBuf {
    let installed = Path::new("/usr/bin/whatsnexus");
    if installed.exists() {
        return installed.to_path_buf();
    }
    if let Ok(exe) = std::env::current_exe() {
        let s = exe.to_string_lossy();
        if let Some(stripped) = s.strip_suffix(" (deleted)") {
            return PathBuf::from(stripped);
        }
        return exe;
    }
    PathBuf::from("whatsnexus")
}

#[cfg(target_os = "linux")]
fn create_unique_staging_file(dir: &Path) -> Result<(PathBuf, File), String> {
    let pid = std::process::id();
    for attempt in 0..5u32 {
        let nanos = SystemTime::now()
            .duration_since(UNIX_EPOCH)
            .map(|d| d.as_nanos())
            .unwrap_or(0);
        let candidate = dir.join(format!(".whatsnexus-update-{pid}-{nanos}-{attempt}.tmp"));
        match OpenOptions::new()
            .write(true)
            .create_new(true)
            .open(&candidate)
        {
            Ok(file) => {
                let _ = fs::set_permissions(&candidate, fs::Permissions::from_mode(0o755));
                return Ok((candidate, file));
            }
            Err(e) if e.kind() == io::ErrorKind::AlreadyExists => continue,
            Err(e) => return Err(format!("Failed to create staging file: {e}")),
        }
    }
    Err("Failed to allocate unique staging file for update".to_string())
}

#[cfg(target_os = "linux")]
fn spawn_delayed_relaunch(exe: &Path) {
    let validated = match fs::canonicalize(exe) {
        Ok(p) if p.is_file() => p,
        _ => return,
    };
    let _ = Command::new("/bin/sh")
        .arg("-c")
        .arg("sleep 1; exec \"$1\"")
        .arg("--")
        .arg(validated)
        .spawn();
}

pub async fn install_and_restart_update(app: AppHandle) -> Result<Value, String> {
    let pending = app
        .try_state::<AppState>()
        .and_then(|s| s.pending_update.lock().ok().and_then(|g| g.clone()))
        .ok_or_else(|| "No downloaded update available".to_string())?;

    let downloaded = pending
        .downloaded_path
        .ok_or_else(|| "Update package has not finished downloading".to_string())?;

    let updates_dir = app_data_dir(&app).join("updates");
    let canon_dir = fs::canonicalize(&updates_dir)
        .map_err(|e| format!("Failed to resolve updates directory: {e}"))?;
    let canon_file = fs::canonicalize(&downloaded)
        .map_err(|e| format!("Downloaded update file not found: {e}"))?;
    if !canon_file.starts_with(&canon_dir) {
        return Err("Update path escapes private updates directory".to_string());
    }

    let _ = app.emit_to(
        UI_WEBVIEW_LABEL,
        "update-installing",
        json!({
            "version": pending.version,
            "packageKind": pending.package_kind,
        }),
    );

    #[cfg(target_os = "linux")]
    {
        match pending.package_kind {
            PackageKind::LinuxAppImage => {
                if let Some(appimage_env) = std::env::var_os("APPIMAGE") {
                    if let Ok(target) = fs::canonicalize(PathBuf::from(appimage_env)) {
                        if target.is_file() {
                            if let Some(parent) = target.parent() {
                                if let Ok((staged, mut dst)) = create_unique_staging_file(parent) {
                                    let copy_ok = File::open(&canon_file)
                                        .and_then(|mut src| io::copy(&mut src, &mut dst))
                                        .and_then(|_| dst.flush());
                                    drop(dst);
                                    if copy_ok.is_ok() {
                                        let rename_ok = fs::rename(&staged, &target);
                                        if rename_ok.is_err() {
                                            let _ = fs::remove_file(&staged);
                                        } else {
                                            let _ = fs::set_permissions(
                                                &target,
                                                fs::Permissions::from_mode(0o755),
                                            );
                                            let _ = fs::remove_file(&canon_file);
                                            spawn_delayed_relaunch(&target);
                                            if let Some(state) = app.try_state::<AppState>() {
                                                state.is_quitting.store(true, Ordering::SeqCst);
                                            }
                                            app.exit(0);
                                            return Ok(json!({ "success": true, "restarting": true }));
                                        }
                                    } else {
                                        let _ = fs::remove_file(&staged);
                                    }
                                }
                            }
                        }
                    }
                }
                let _ = fs::set_permissions(&canon_file, fs::Permissions::from_mode(0o755));
                spawn_delayed_relaunch(&canon_file);
                if let Some(state) = app.try_state::<AppState>() {
                    state.is_quitting.store(true, Ordering::SeqCst);
                }
                app.exit(0);
                return Ok(json!({ "success": true, "restarting": true }));
            }
            PackageKind::LinuxDeb => {
                let pkg_path = canon_file.clone();
                let output = tauri::async_runtime::spawn_blocking(move || {
                    Command::new("pkexec")
                        .args(["dpkg", "-i"])
                        .arg(&pkg_path)
                        .output()
                })
                .await
                .map_err(|e| format!("Failed to run installer task: {e}"))?
                .map_err(|e| {
                    let msg = format!("Failed to launch pkexec dpkg: {e}");
                    let _ = app.emit_to(UI_WEBVIEW_LABEL, "update-error", json!({ "message": msg }));
                    msg
                })?;

                if !output.status.success() {
                    let stderr = String::from_utf8_lossy(&output.stderr).trim().to_string();
                    let msg = if stderr.is_empty() {
                        "Installation cancelled or failed".to_string()
                    } else {
                        stderr
                    };
                    let _ = app.emit_to(UI_WEBVIEW_LABEL, "update-error", json!({ "message": msg }));
                    return Err(msg);
                }

                let _ = fs::remove_file(&canon_file);
                let exe = resolve_relaunch_exe();
                spawn_delayed_relaunch(&exe);
                if let Some(state) = app.try_state::<AppState>() {
                    state.is_quitting.store(true, Ordering::SeqCst);
                }
                app.exit(0);
                return Ok(json!({ "success": true, "restarting": true }));
            }
            PackageKind::LinuxRpm => {
                let pkg_path = canon_file.clone();
                let output = tauri::async_runtime::spawn_blocking(move || {
                    Command::new("pkexec")
                        .args(["rpm", "-Uvh", "--replacepkgs"])
                        .arg(&pkg_path)
                        .output()
                })
                .await
                .map_err(|e| format!("Failed to run installer task: {e}"))?
                .map_err(|e| {
                    let msg = format!("Failed to launch pkexec rpm: {e}");
                    let _ = app.emit_to(UI_WEBVIEW_LABEL, "update-error", json!({ "message": msg }));
                    msg
                })?;

                if !output.status.success() {
                    let stderr = String::from_utf8_lossy(&output.stderr).trim().to_string();
                    let msg = if stderr.is_empty() {
                        "Installation cancelled or failed".to_string()
                    } else {
                        stderr
                    };
                    let _ = app.emit_to(UI_WEBVIEW_LABEL, "update-error", json!({ "message": msg }));
                    return Err(msg);
                }

                let _ = fs::remove_file(&canon_file);
                let exe = resolve_relaunch_exe();
                spawn_delayed_relaunch(&exe);
                if let Some(state) = app.try_state::<AppState>() {
                    state.is_quitting.store(true, Ordering::SeqCst);
                }
                app.exit(0);
                return Ok(json!({ "success": true, "restarting": true }));
            }
            _ => Err("Unsupported package format for Linux".to_string()),
        }
    }

    #[cfg(target_os = "windows")]
    {
        let spawned = match pending.package_kind {
            PackageKind::WindowsExe => Command::new(&canon_file).arg("/S").spawn(),
            PackageKind::WindowsMsi => Command::new("msiexec")
                .args(["/i"])
                .arg(&canon_file)
                .arg("/passive")
                .spawn(),
            _ => return Err("Unsupported package format for Windows".to_string()),
        };
        if let Err(e) = spawned {
            let msg = format!("Failed to launch Windows installer: {e}");
            let _ = app.emit_to(UI_WEBVIEW_LABEL, "update-error", json!({ "message": msg }));
            return Err(msg);
        }
        if let Some(state) = app.try_state::<AppState>() {
            state.is_quitting.store(true, Ordering::SeqCst);
        }
        app.exit(0);
        return Ok(json!({ "success": true, "restarting": true }));
    }

    #[cfg(target_os = "macos")]
    {
        Command::new("open")
            .arg(&canon_file)
            .spawn()
            .map_err(|e| format!("Failed to open macOS disk image: {e}"))?;
        return Ok(json!({ "success": true, "openedInstaller": true }));
    }

    #[cfg(not(any(target_os = "linux", target_os = "windows", target_os = "macos")))]
    {
        Err("Auto-install is not supported on this platform".to_string())
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn parses_and_compares_semver() {
        assert_eq!(parse_semver("v1.3.0"), Some((1, 3, 0)));
        assert_eq!(parse_semver("1.2.4-beta.1"), Some((1, 2, 4)));
        assert!(is_newer_version("1.3.0", "1.2.4"));
        assert!(is_newer_version("v4.0.0", "1.9.9"));
        assert!(!is_newer_version("1.2.4", "1.2.4"));
        assert!(!is_newer_version("1.2.3", "1.2.4"));
    }

    #[test]
    fn selects_matching_release_assets() {
        let assets = vec![
            json!({
                "name": "WhatsNexus_1.3.0_amd64.deb",
                "browser_download_url": "https://github.com/Sentinel-Mexico/whatsnexus-dekstop-app/releases/download/v1.3.0/WhatsNexus_1.3.0_amd64.deb",
                "size": 15000000
            }),
            json!({
                "name": "WhatsNexus_1.3.0_amd64.AppImage",
                "browser_download_url": "https://github.com/Sentinel-Mexico/whatsnexus-dekstop-app/releases/download/v1.3.0/WhatsNexus_1.3.0_amd64.AppImage",
                "size": 85000000
            }),
            json!({
                "name": "WhatsNexus_1.3.0_x64-setup.exe",
                "browser_download_url": "https://github.com/Sentinel-Mexico/whatsnexus-dekstop-app/releases/download/v1.3.0/WhatsNexus_1.3.0_x64-setup.exe",
                "size": 12000000
            }),
            json!({
                "name": "WhatsNexus_1.3.0_aarch64.dmg",
                "browser_download_url": "https://github.com/Sentinel-Mexico/whatsnexus-dekstop-app/releases/download/v1.3.0/WhatsNexus_1.3.0_aarch64.dmg",
                "size": 14000000
            }),
        ];

        let deb = select_release_asset(&assets, "linux", "x86_64", Some(PackageKind::LinuxDeb)).unwrap();
        assert_eq!(deb.3, PackageKind::LinuxDeb);
        assert!(deb.0.ends_with(".deb"));

        let appimage = select_release_asset(&assets, "linux", "x86_64", Some(PackageKind::LinuxAppImage)).unwrap();
        assert_eq!(appimage.3, PackageKind::LinuxAppImage);
        assert!(appimage.0.ends_with(".AppImage"));

        let win = select_release_asset(&assets, "windows", "x86_64", None).unwrap();
        assert_eq!(win.3, PackageKind::WindowsExe);
        assert!(win.0.ends_with(".exe"));

        let mac = select_release_asset(&assets, "macos", "aarch64", None).unwrap();
        assert_eq!(mac.3, PackageKind::MacDmg);
        assert!(mac.0.ends_with(".dmg"));
        assert!(mac.4.is_none());
    }

    #[test]
    fn validates_and_parses_sha256_digests() {
        let valid_hex = "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855";
        assert_eq!(
            extract_sha256_digest(&format!("sha256:{}", valid_hex.to_ascii_uppercase())),
            Some(valid_hex.to_string())
        );
        assert_eq!(extract_sha256_digest(valid_hex), Some(valid_hex.to_string()));
        assert_eq!(extract_sha256_digest("sha256:abcd"), None);
        assert_eq!(extract_sha256_digest("not-a-hash"), None);

        let sums = format!(
            "# comment\n{valid_hex}  WhatsNexus_1.3.0_amd64.deb\n{valid_hex} *dist/WhatsNexus_1.3.0_amd64.AppImage\n"
        );
        assert_eq!(
            parse_sha256_for_asset(&sums, "WhatsNexus_1.3.0_amd64.deb"),
            Some(valid_hex.to_string())
        );
        assert_eq!(
            parse_sha256_for_asset(&sums, "WhatsNexus_1.3.0_amd64.AppImage"),
            Some(valid_hex.to_string())
        );
        assert_eq!(parse_sha256_for_asset(&sums, "missing.deb"), None);
    }

    #[test]
    fn verifies_file_sha256_streaming() {
        let tmp = std::env::temp_dir().join(format!("wn_sha_test_{}.bin", std::process::id()));
        fs::write(&tmp, b"").unwrap();
        let empty_sha = "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855";
        assert!(verify_file_sha256(&tmp, empty_sha).is_ok());
        assert!(verify_file_sha256(&tmp, "0000000000000000000000000000000000000000000000000000000000000000").is_err());
        let _ = fs::remove_file(&tmp);
    }
}
