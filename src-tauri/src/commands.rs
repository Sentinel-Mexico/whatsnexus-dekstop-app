use serde_json::{json, Value};
use std::fs;
use std::sync::atomic::Ordering;
use std::time::Duration;
use tauri::{AppHandle, Emitter, Manager, State};
use tauri_plugin_dialog::DialogExt;
use tauri_plugin_notification::NotificationExt;
use tauri_plugin_opener::OpenerExt;

use crate::security::{is_safe_external_url, sanitize_id};
use crate::state::{
    accounts_file, default_downloads_dir, load_json_file, permissions_file, resolve_asset_dir,
    save_json_file, system_settings_file, Account, AppState, MemoryStats, NetworkSettings,
    NotificationSettings, PermissionSettings, SystemSettings, TraySettings, WebviewBounds,
};
use crate::tray::refresh_tray;
use crate::webviews::{
    self, account_label, broadcast_to_account_webviews, collect_memory_stats, partition_dir,
    send_to_guest, UI_WEBVIEW_LABEL,
};

const OFFICIAL_THEME_IDS: &[&str] = &[
    "whatsnexus", "highcontrast", "forest", "cybernexus",
    "dracula", "nord", "retro", "steampunk",
    "messenger", "signal", "telegram", "whatsapp",
    "doom", "startrek", "starwars", "voxel",
];

fn fallback_base_theme() -> Value {
    json!({
        "id": "whatsnexus",
        "nameKey": "palette_whatsnexus",
        "category": "own",
        "builtin": true,
        "labels": {
            "light": "theme_light",
            "dark": "theme_dark"
        },
        "modes": {
            "dark": {
                "--bg-primary": "#151c17",
                "--bg-sidebar": "#1e2922",
                "--bg-hover": "#2b3b31",
                "--bg-active": "#4c9e5f",
                "--bg-modal": "#1e2922",
                "--bg-modal-overlay": "rgba(18, 26, 20, 0.85)",
                "--text-primary": "#edf4ef",
                "--text-secondary": "#9cb0a2",
                "--text-color": "var(--text-primary)",
                "--border-color": "#2d3d33",
                "--whatsapp-bg": "#111813",
                "--whatsapp-green": "#4c9e5f",
                "--whatsapp-green-hover": "#3d834e",
                "--bg-surface": "var(--bg-sidebar)",
                "--accent-color": "var(--bg-active)",
                "--accent-hover": "var(--whatsapp-green-hover)",
                "--text-on-accent": "#ffffff",
                "--accent-secondary": "#6e9e4c",
                "--accent-terracotta": "#9e624c",
                "--accent-crimson": "#9e4c53"
            },
            "light": {
                "--bg-primary": "#f3f6f4",
                "--bg-sidebar": "#ffffff",
                "--bg-hover": "#e8eee9",
                "--bg-active": "#3f8851",
                "--bg-modal": "#ffffff",
                "--bg-modal-overlay": "rgba(243, 246, 244, 0.85)",
                "--text-primary": "#152219",
                "--text-secondary": "#506456",
                "--text-color": "var(--text-primary)",
                "--border-color": "#d6e0d8",
                "--whatsapp-bg": "#ebf0ec",
                "--whatsapp-green": "#3f8851",
                "--whatsapp-green-hover": "#347243",
                "--bg-surface": "var(--bg-sidebar)",
                "--accent-color": "var(--bg-active)",
                "--accent-hover": "var(--whatsapp-green-hover)",
                "--text-on-accent": "#ffffff",
                "--accent-secondary": "#5c8c3e",
                "--accent-terracotta": "#9e624c",
                "--accent-crimson": "#9e4c53"
            }
        }
    })
}

#[tauri::command]
pub fn get_app_version(app: AppHandle) -> String {
    app.package_info().version.to_string()
}

#[tauri::command]
pub fn get_init_info(app: AppHandle) -> Value {
    let ver = app.package_info().version.to_string();
    json!({
        "version": ver,
        "platform": std::env::consts::OS,
        "arch": std::env::consts::ARCH,
        "runtime": "Tauri v2 (Rust)",
        "electronVersion": "Tauri v2",
        "chromeVersion": "Native WebView",
        "rustVersion": env!("CARGO_PKG_VERSION"),
        "systemIsDark": true,
    })
}

#[tauri::command]
pub fn splash_finished(app: AppHandle) {
    // Master 7500ms timer governs splash dismissal; this gracefully acknowledges completion.
    let _ = app;
}

#[tauri::command]
pub fn get_system_theme(app: AppHandle) -> bool {
    app.get_window("main")
        .and_then(|w| w.theme().ok())
        .map(|t| matches!(t, tauri::Theme::Dark))
        .unwrap_or(true)
}

#[tauri::command]
pub fn set_theme_mode(app: AppHandle, state: State<'_, AppState>, mode: String) {
    let is_dark = match mode.as_str() {
        "light" => false,
        "dark" => true,
        _ => get_system_theme(app.clone()),
    };
    if let Ok(mut sys) = state.system_settings.lock() {
        sys.theme_mode = mode;
        let _ = save_json_file(&system_settings_file(&app), &*sys);
    }
    broadcast_to_account_webviews(&app, "set-dark-mode", &json!(is_dark));
}

#[tauri::command]
pub fn update_tray_badge(app: AppHandle, state: State<'_, AppState>, count: u32) {
    state.unread_count.store(count, Ordering::SeqCst);
    refresh_tray(&app);
}

#[tauri::command]
pub fn update_tray_settings(app: AppHandle, state: State<'_, AppState>, settings: TraySettings) {
    if let Ok(mut guard) = state.tray_settings.lock() {
        *guard = settings;
    }
    refresh_tray(&app);
}

#[tauri::command]
pub fn show_native_notification(
    app: AppHandle,
    title: String,
    body: String,
    silent: Option<bool>,
) -> Result<(), String> {
    let _ = silent;
    app.notification()
        .builder()
        .title(title)
        .body(body)
        .show()
        .map_err(|e| e.to_string())
}

#[tauri::command]
pub fn get_accounts(app: AppHandle) -> Vec<Account> {
    load_json_file(&accounts_file(&app)).unwrap_or_default()
}

#[tauri::command]
pub fn save_accounts(
    app: AppHandle,
    state: State<'_, AppState>,
    accounts: Vec<Account>,
) -> Result<bool, String> {
    if let Ok(mut dnd_map) = state.account_dnd.lock() {
        for acc in &accounts {
            dnd_map.insert(acc.id.clone(), acc.dnd);
            if let Some(wv) = app.get_webview(&account_label(&acc.id)) {
                send_to_guest(&wv, "update-account-settings", &json!({ "dnd": acc.dnd }));
            }
        }
    }
    save_json_file(&accounts_file(&app), &accounts)?;
    Ok(true)
}

#[tauri::command]
pub fn delete_account_data(app: AppHandle, account_id: String) -> Result<bool, String> {
    let _ = webviews::hibernate_account_webview(&app, &account_id);
    let dir = partition_dir(&app, &account_id);
    if dir.exists() {
        let _ = fs::remove_dir_all(&dir);
    }
    let alt_dir = partition_dir(&app, &format!("persist:{account_id}"));
    if alt_dir.exists() {
        let _ = fs::remove_dir_all(&alt_dir);
    }
    Ok(true)
}

#[tauri::command]
pub fn clear_account_cache(app: AppHandle, account_id: String) -> Result<bool, String> {
    let was_open = app.get_webview(&account_label(&account_id)).is_some();
    let _ = webviews::hibernate_account_webview(&app, &account_id);

    // Clear only cache subdirectories, preserving login session cookies/IndexedDB
    for candidate in [account_id.clone(), format!("persist:{account_id}")] {
        let base = partition_dir(&app, &candidate);
        for sub in ["Cache", "Code Cache", "GPUCache", "Service Worker/CacheStorage", "cache"] {
            let target = base.join(sub);
            if target.exists() {
                let _ = fs::remove_dir_all(&target);
            }
        }
    }

    if was_open {
        let _ = webviews::ensure_account_webview(&app, &account_id, &account_id, false, true);
    }
    Ok(true)
}

#[tauri::command]
pub fn ensure_account_webview(
    app: AppHandle,
    account_id: String,
    partition: Option<String>,
    dnd: Option<bool>,
    dark_mode: Option<bool>,
) -> Result<String, String> {
    let part = partition.unwrap_or_else(|| account_id.clone());
    webviews::ensure_account_webview(
        &app,
        &account_id,
        &part,
        dnd.unwrap_or(false),
        dark_mode.unwrap_or(true),
    )
}

#[tauri::command]
pub fn show_account_webview(app: AppHandle, account_id: String) -> Result<(), String> {
    webviews::show_account_webview(&app, &account_id)
}

#[tauri::command]
pub fn hide_all_account_webviews(app: AppHandle) -> Result<(), String> {
    webviews::hide_all_account_webviews(&app)
}

#[tauri::command]
pub fn hibernate_account_webview(app: AppHandle, account_id: String) -> Result<(), String> {
    webviews::hibernate_account_webview(&app, &account_id)
}

#[tauri::command]
pub fn reload_account_webview(app: AppHandle, account_id: String) -> Result<(), String> {
    webviews::reload_account_webview(&app, &account_id)
}

#[tauri::command]
pub fn resize_webview_area(app: AppHandle, bounds: WebviewBounds) -> Result<(), String> {
    webviews::set_webview_bounds(&app, bounds)
}

#[tauri::command]
pub fn update_account_dnd(
    app: AppHandle,
    state: State<'_, AppState>,
    account_id: String,
    dnd: bool,
) {
    if let Ok(mut map) = state.account_dnd.lock() {
        map.insert(account_id.clone(), dnd);
    }
    if let Some(wv) = app.get_webview(&account_label(&account_id)) {
        send_to_guest(&wv, "update-account-settings", &json!({ "dnd": dnd }));
    }
}

#[tauri::command]
pub fn get_memory_stats(app: AppHandle) -> MemoryStats {
    collect_memory_stats(&app)
}

#[tauri::command]
pub fn update_permission_settings(
    app: AppHandle,
    state: State<'_, AppState>,
    permissions: PermissionSettings,
) -> Result<bool, String> {
    let payload = serde_json::to_value(&permissions).unwrap_or_else(|_| json!({}));
    {
        let mut p = state.permissions.lock().map_err(|e| e.to_string())?;
        *p = permissions.clone();
    }
    let _ = save_json_file(&permissions_file(&app), &permissions);
    broadcast_to_account_webviews(&app, "permissions:updated", &payload);
    Ok(true)
}

#[tauri::command]
pub fn update_notification_settings(
    app: AppHandle,
    state: State<'_, AppState>,
    notifications: NotificationSettings,
) -> Result<bool, String> {
    let payload = serde_json::to_value(&notifications).unwrap_or_else(|_| json!({}));
    {
        let mut sys = state.system_settings.lock().map_err(|e| e.to_string())?;
        sys.notifications = notifications.clone();
        let _ = save_json_file(&system_settings_file(&app), &*sys);
    }
    {
        let mut p = state.permissions.lock().map_err(|e| e.to_string())?;
        p.notifications = notifications.desktop_notifications;
        let _ = save_json_file(&permissions_file(&app), &*p);
    }
    broadcast_to_account_webviews(&app, "notifications:updated", &payload);
    Ok(true)
}

#[tauri::command]
pub async fn check_internet(custom_url: Option<String>) -> bool {
    let target = custom_url
        .filter(|u| is_safe_external_url(u))
        .unwrap_or_else(|| "https://web.whatsapp.com/".to_string());

    let client = match reqwest::Client::builder()
        .timeout(Duration::from_secs(6))
        .build()
    {
        Ok(c) => c,
        Err(_) => return false,
    };

    match client.head(&target).send().await {
        Ok(resp) => resp.status().as_u16() < 500,
        Err(_) => match client.get(&target).send().await {
            Ok(resp) => resp.status().as_u16() < 500,
            Err(_) => false,
        },
    }
}

#[tauri::command]
pub fn open_external_url(app: AppHandle, url: String) -> Result<bool, String> {
    if !is_safe_external_url(&url) {
        return Ok(false);
    }
    app.opener()
        .open_url(&url, None::<&str>)
        .map_err(|e| e.to_string())?;
    Ok(true)
}

#[tauri::command]
pub fn get_default_downloads_path(app: AppHandle) -> String {
    default_downloads_dir(&app).to_string_lossy().to_string()
}

#[tauri::command]
pub fn select_download_directory(app: AppHandle) -> Option<String> {
    let folder = app.dialog().file().blocking_pick_folder()?;
    let path_str = folder.to_string();
    if let Some(state) = app.try_state::<AppState>() {
        if let Ok(mut sys) = state.system_settings.lock() {
            sys.download_path = path_str.clone();
            let _ = save_json_file(&system_settings_file(&app), &*sys);
        }
    }
    let _ = app.emit_to(UI_WEBVIEW_LABEL, "default-downloads-path", &path_str);
    Some(path_str)
}

#[tauri::command]
pub fn reset_download_directory(app: AppHandle) -> String {
    let def = default_downloads_dir(&app).to_string_lossy().to_string();
    if let Some(state) = app.try_state::<AppState>() {
        if let Ok(mut sys) = state.system_settings.lock() {
            sys.download_path = def.clone();
            let _ = save_json_file(&system_settings_file(&app), &*sys);
        }
    }
    let _ = app.emit_to(UI_WEBVIEW_LABEL, "default-downloads-path", &def);
    def
}

#[tauri::command]
pub fn set_download_path(
    app: AppHandle,
    state: State<'_, AppState>,
    new_path: String,
) -> Result<bool, String> {
    if let Ok(mut sys) = state.system_settings.lock() {
        sys.download_path = new_path;
        let _ = save_json_file(&system_settings_file(&app), &*sys);
    }
    Ok(true)
}

#[tauri::command]
pub fn get_system_settings(app: AppHandle, state: State<'_, AppState>) -> SystemSettings {
    if let Ok(mut sys) = state.system_settings.lock() {
        if sys.download_path.is_empty() {
            sys.download_path = default_downloads_dir(&app).to_string_lossy().to_string();
        }
        return sys.clone();
    }
    SystemSettings::default()
}

#[tauri::command]
pub fn set_network_settings(
    app: AppHandle,
    state: State<'_, AppState>,
    network: NetworkSettings,
) -> Result<bool, String> {
    let webrtc_shield = network.webrtc_shield;
    if let Ok(mut sys) = state.system_settings.lock() {
        sys.network = network;
        let _ = save_json_file(&system_settings_file(&app), &*sys);
    }
    broadcast_to_account_webviews(&app, "set-webrtc-shield", &json!(webrtc_shield));
    Ok(true)
}

#[tauri::command]
pub fn set_spellchecker_languages(
    app: AppHandle,
    state: State<'_, AppState>,
    languages: Vec<String>,
) -> Result<bool, String> {
    if let Ok(mut sys) = state.system_settings.lock() {
        sys.spellcheck_languages = languages;
        let _ = save_json_file(&system_settings_file(&app), &*sys);
    }
    Ok(true)
}

#[tauri::command]
pub fn get_system_info(app: AppHandle) -> Value {
    let version = app.package_info().version.to_string();
    json!({
        "version": version,
        "appVersion": version,
        "os": std::env::consts::OS,
        "osType": std::env::consts::OS,
        "osRelease": "",
        "platform": std::env::consts::OS,
        "arch": std::env::consts::ARCH,
        "runtime": "Tauri v2 (Rust)",
        "electron": "Tauri v2",
        "chromium": "Native WebView",
        "node": format!("Rust ({})", env!("CARGO_PKG_VERSION")),
        "v8": "WebKit / WebView2",
    })
}

#[tauri::command]
pub fn load_locale(app: AppHandle, state: State<'_, AppState>, lang_code: String) -> Option<Value> {
    let clean = lang_code.trim();
    let safe = sanitize_id(clean).to_ascii_lowercase();

    if let Ok(cache) = state.locale_cache.lock() {
        if let Some(hit) = cache.get(&safe) {
            return Some(hit.clone());
        }
    }

    let locale_dir = resolve_asset_dir(&app, "locale")?;
    let base = safe.split('-').next().unwrap_or(&safe);
    let candidates = [
        format!("{clean}.json"),
        format!("{safe}.json"),
        format!("{base}.json"),
    ];

    for filename in candidates {
        let p = locale_dir.join(filename);
        if p.exists() {
            if let Ok(raw) = fs::read_to_string(&p) {
                if let Ok(parsed) = serde_json::from_str::<Value>(&raw) {
                    if let Ok(mut cache) = state.locale_cache.lock() {
                        cache.insert(safe, parsed.clone());
                    }
                    return Some(parsed);
                }
            }
        }
    }
    None
}

#[tauri::command]
pub fn load_themes(app: AppHandle, state: State<'_, AppState>) -> Vec<Value> {
    if let Ok(cache) = state.themes_cache.lock() {
        if let Some(themes) = cache.as_ref() {
            if !themes.is_empty() {
                return themes.clone();
            }
        }
    }

    let mut validated: Vec<Value> = Vec::new();
    let required = ["--bg-primary", "--bg-sidebar", "--text-primary", "--border-color"];

    if let Some(palettes_dir) = resolve_asset_dir(&app, "styles/palettes") {
        if let Ok(entries) = fs::read_dir(palettes_dir) {
            for entry in entries.flatten() {
                let path = entry.path();
                if path.extension().and_then(|e| e.to_str()) != Some("json") {
                    continue;
                }
                let raw = match fs::read_to_string(&path) {
                    Ok(r) => r,
                    Err(_) => continue,
                };
                let mut theme: Value = match serde_json::from_str(&raw) {
                    Ok(v) => v,
                    Err(_) => continue,
                };

                let id = theme.get("id").and_then(|v| v.as_str()).unwrap_or("");
                let name_key = theme.get("nameKey").and_then(|v| v.as_str()).unwrap_or("");
                let category = theme.get("category").and_then(|v| v.as_str()).unwrap_or("");
                let has_labels = theme.get("labels").and_then(|l| l.get("light")).is_some()
                    && theme.get("labels").and_then(|l| l.get("dark")).is_some();
                let light_ok = required.iter().all(|k| {
                    theme.pointer(&format!("/modes/light/{k}")).and_then(|v| v.as_str()).is_some()
                });
                let dark_ok = required.iter().all(|k| {
                    theme.pointer(&format!("/modes/dark/{k}")).and_then(|v| v.as_str()).is_some()
                });

                if id.is_empty() || name_key.is_empty() || category.is_empty() || !has_labels || !light_ok || !dark_ok {
                    continue;
                }

                // Tier 1 & Tier 2 protection matching original WhatsNexus main process
                if category == "own" || category == "custom" {
                    let is_official = OFFICIAL_THEME_IDS.contains(&id);
                    let is_builtin = theme.get("builtin").and_then(|v| v.as_bool()).unwrap_or(false);
                    if !is_official || !is_builtin {
                        theme["category"] = json!("community");
                    }
                }

                validated.push(theme);
            }
        }
    }

    if validated.is_empty() {
        validated.push(fallback_base_theme());
    }

    if let Ok(mut cache) = state.themes_cache.lock() {
        *cache = Some(validated.clone());
    }
    validated
}

#[tauri::command]
pub async fn check_for_updates(app: AppHandle) -> Value {
    let current = app.package_info().version.to_string();
    let api_url = "https://api.github.com/repos/Sentinel-Mexico/whatsnexus-dekstop-app/releases/latest";

    let client = match reqwest::Client::builder()
        .timeout(Duration::from_secs(10))
        .user_agent("WhatsNexus-Desktop-Updater")
        .build()
    {
        Ok(c) => c,
        Err(e) => {
            return json!({ "success": false, "error": e.to_string(), "currentVersion": current });
        }
    };

    match client.get(api_url).send().await {
        Ok(resp) if resp.status().is_success() => {
            if let Ok(data) = resp.json::<Value>().await {
                let tag = data
                    .get("tag_name")
                    .and_then(|v| v.as_str())
                    .unwrap_or("")
                    .trim_start_matches('v')
                    .to_string();
                let html_url = data
                    .get("html_url")
                    .and_then(|v| v.as_str())
                    .unwrap_or("https://github.com/Sentinel-Mexico/whatsnexus-dekstop-app/releases")
                    .to_string();

                let available = !tag.is_empty() && tag != current;
                let info = json!({
                    "version": tag,
                    "releaseUrl": html_url,
                    "currentVersion": current,
                });

                if available {
                    let _ = app.emit_to(UI_WEBVIEW_LABEL, "update-available", &info);
                } else {
                    let _ = app.emit_to(UI_WEBVIEW_LABEL, "update-not-available", &info);
                }

                return json!({
                    "success": true,
                    "updateAvailable": available,
                    "version": tag,
                    "releaseUrl": html_url,
                    "currentVersion": current,
                });
            }
            json!({ "success": false, "error": "Invalid release response", "currentVersion": current })
        }
        Ok(resp) => json!({
            "success": false,
            "error": format!("GitHub API HTTP {}", resp.status()),
            "currentVersion": current
        }),
        Err(e) => json!({
            "success": false,
            "error": e.to_string(),
            "currentVersion": current
        }),
    }
}

// --- Guest WebView IPC bridge commands ---

#[tauri::command]
pub fn guest_report_profile(
    app: AppHandle,
    account_id: String,
    avatar_url: Option<String>,
    name: Option<String>,
) {
    if let Some(url) = avatar_url {
        let _ = app.emit_to(
            UI_WEBVIEW_LABEL,
            "guest-profile-picture",
            json!({ "accountId": account_id, "avatarUrl": url }),
        );
    }
    if let Some(n) = name {
        let _ = app.emit_to(
            UI_WEBVIEW_LABEL,
            "guest-profile-name",
            json!({ "accountId": account_id, "name": n }),
        );
    }
}

#[tauri::command]
pub fn guest_dispatch_notification(
    app: AppHandle,
    account_id: String,
    title: String,
    body: String,
    icon_data_url: Option<String>,
) {
    let _ = app.emit_to(
        UI_WEBVIEW_LABEL,
        "guest-notification",
        json!({
            "accountId": account_id,
            "title": title,
            "body": body,
            "iconDataUrl": icon_data_url,
        }),
    );
}

#[tauri::command]
pub fn guest_open_external(app: AppHandle, url: String) {
    if is_safe_external_url(&url) {
        let _ = app.opener().open_url(&url, None::<&str>);
    }
}
