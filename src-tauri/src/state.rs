use serde::{Deserialize, Serialize};
use serde_json::{Map, Value};
use std::collections::{HashMap, HashSet};
use std::fs;
use std::path::PathBuf;
use std::sync::atomic::{AtomicBool, AtomicU32};
use std::sync::Mutex;
use tauri::{AppHandle, Manager};

#[cfg(unix)]
use std::os::unix::fs::PermissionsExt;

#[derive(Debug, Clone, Serialize, Deserialize, Default)]
#[serde(rename_all = "camelCase")]
pub struct Account {
    pub id: String,
    #[serde(default)]
    pub name: String,
    #[serde(default)]
    pub partition: String,
    #[serde(default)]
    pub avatar_url: Option<String>,
    #[serde(default = "default_true")]
    pub enabled: bool,
    #[serde(default)]
    pub dnd: bool,
    #[serde(default)]
    pub hibernated: bool,
    #[serde(default)]
    pub is_custom_named: bool,
    #[serde(default)]
    pub index: Option<u32>,
    #[serde(default)]
    pub last_accessed: Option<u64>,
    #[serde(flatten)]
    pub extra: Map<String, Value>,
}

fn default_true() -> bool {
    true
}

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct NotificationSettings {
    #[serde(default = "default_true")]
    pub desktop_notifications: bool,
    #[serde(default = "default_true")]
    pub contact_photo: bool,
    #[serde(default = "default_true")]
    pub contact_name: bool,
    #[serde(default = "default_true")]
    pub message_preview: bool,
    #[serde(default = "default_true")]
    pub notification_sound: bool,
}

impl Default for NotificationSettings {
    fn default() -> Self {
        Self {
            desktop_notifications: true,
            contact_photo: true,
            contact_name: true,
            message_preview: true,
            notification_sound: true,
        }
    }
}

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct PermissionSettings {
    #[serde(default = "default_true")]
    pub microphone: bool,
    #[serde(default)]
    pub camera: bool,
    #[serde(default)]
    pub location: bool,
    #[serde(default = "default_true")]
    pub screen_share: bool,
    #[serde(default)]
    pub screen_share_audio: bool,
    #[serde(default = "default_true")]
    pub notifications: bool,
}

impl Default for PermissionSettings {
    fn default() -> Self {
        Self {
            microphone: true,
            camera: false,
            location: false,
            screen_share: true,
            screen_share_audio: false,
            notifications: true,
        }
    }
}

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct NetworkSettings {
    #[serde(default = "default_proxy_mode", alias = "mode")]
    pub proxy_mode: String,
    #[serde(default = "default_proxy_type", alias = "type")]
    pub proxy_type: String,
    #[serde(default, alias = "host")]
    pub proxy_host: String,
    #[serde(default, alias = "port")]
    pub proxy_port: String,
    #[serde(default)]
    pub proxy_bypass: String,
    #[serde(default)]
    pub proxy_pac_url: String,
    #[serde(default = "default_true")]
    pub strict_isolation: bool,
    #[serde(default = "default_true")]
    pub webrtc_shield: bool,
}

fn default_proxy_mode() -> String {
    "direct".to_string()
}

fn default_proxy_type() -> String {
    "http".to_string()
}

impl Default for NetworkSettings {
    fn default() -> Self {
        Self {
            proxy_mode: "direct".to_string(),
            proxy_type: "http".to_string(),
            proxy_host: String::new(),
            proxy_port: String::new(),
            proxy_bypass: String::new(),
            proxy_pac_url: String::new(),
            strict_isolation: true,
            webrtc_shield: true,
        }
    }
}

#[derive(Debug, Clone, Serialize, Deserialize, Default)]
#[serde(rename_all = "camelCase")]
pub struct SystemSettings {
    #[serde(default)]
    pub download_path: String,
    #[serde(default)]
    pub spellcheck_languages: Vec<String>,
    #[serde(default)]
    pub network: NetworkSettings,
    #[serde(default)]
    pub notifications: NotificationSettings,
    #[serde(default = "default_theme_mode")]
    pub theme_mode: String,
}

fn default_theme_mode() -> String {
    "auto".to_string()
}

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct TraySettings {
    #[serde(default = "default_tray_style")]
    pub style: String,
    #[serde(default = "default_true")]
    pub show_badge: bool,
}

fn default_tray_style() -> String {
    "auto".to_string()
}

impl Default for TraySettings {
    fn default() -> Self {
        Self {
            style: "auto".to_string(),
            show_badge: true,
        }
    }
}

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct WebviewBounds {
    pub x: f64,
    pub y: f64,
    pub width: f64,
    pub height: f64,
}

impl Default for WebviewBounds {
    fn default() -> Self {
        Self {
            x: 76.0,
            y: 0.0,
            width: 1124.0,
            height: 800.0,
        }
    }
}

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct MemoryStats {
    pub app_rss_mb: f64,
    pub webviews_rss_mb: f64,
    pub total_rss_mb: f64,
    pub active_webviews_count: usize,
}

#[derive(Debug, Clone, PartialEq, Eq, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub enum PackageKind {
    LinuxDeb,
    LinuxAppImage,
    LinuxRpm,
    WindowsExe,
    WindowsMsi,
    MacDmg,
}

#[derive(Debug, Clone, Serialize, Deserialize)]
#[serde(rename_all = "camelCase")]
pub struct PendingUpdate {
    pub version: String,
    pub asset_name: String,
    pub download_url: String,
    pub expected_size: u64,
    pub expected_sha256: Option<String>,
    pub release_url: String,
    pub package_kind: PackageKind,
    pub downloaded_path: Option<PathBuf>,
}

pub struct AppState {
    pub is_quitting: AtomicBool,
    pub unread_count: AtomicU32,
    pub tray_settings: Mutex<TraySettings>,
    pub permissions: Mutex<PermissionSettings>,
    pub system_settings: Mutex<SystemSettings>,
    pub active_account_id: Mutex<Option<String>>,
    pub open_webviews: Mutex<HashSet<String>>,
    pub webview_label_to_account_id: Mutex<HashMap<String, String>>,
    pub account_dnd: Mutex<HashMap<String, bool>>,
    pub webview_bounds: Mutex<WebviewBounds>,
    pub webviews_visible: AtomicBool,
    pub locale_cache: Mutex<HashMap<String, Value>>,
    pub themes_cache: Mutex<Option<Vec<Value>>>,
    pub pending_update: Mutex<Option<PendingUpdate>>,
}

impl Default for AppState {
    fn default() -> Self {
        Self {
            is_quitting: AtomicBool::new(false),
            unread_count: AtomicU32::new(0),
            tray_settings: Mutex::new(TraySettings::default()),
            permissions: Mutex::new(PermissionSettings::default()),
            system_settings: Mutex::new(SystemSettings::default()),
            active_account_id: Mutex::new(None),
            open_webviews: Mutex::new(HashSet::new()),
            webview_label_to_account_id: Mutex::new(HashMap::new()),
            account_dnd: Mutex::new(HashMap::new()),
            webview_bounds: Mutex::new(WebviewBounds::default()),
            webviews_visible: AtomicBool::new(false),
            locale_cache: Mutex::new(HashMap::new()),
            themes_cache: Mutex::new(None),
            pending_update: Mutex::new(None),
        }
    }
}

/// Restricts directory permissions to owner-only (`0700`) on Unix systems.
pub fn secure_dir_permissions(dir: &PathBuf) {
    let _ = fs::create_dir_all(dir);
    #[cfg(unix)]
    {
        let _ = fs::set_permissions(dir, fs::Permissions::from_mode(0o700));
    }
}

/// Resolves the private application data directory without falling back to shared `/tmp`.
pub fn app_data_dir(app: &AppHandle) -> PathBuf {
    let dir = app.path().app_data_dir().unwrap_or_else(|_| {
        let home = std::env::var_os("HOME")
            .or_else(|| std::env::var_os("USERPROFILE"))
            .map(PathBuf::from)
            .expect("Unable to determine user home directory for WhatsNexus data");
        home.join(".local").join("share").join("whatsnexus")
    });
    secure_dir_permissions(&dir);
    dir
}

pub fn default_downloads_dir(app: &AppHandle) -> PathBuf {
    app.path().download_dir().unwrap_or_else(|_| {
        std::env::var_os("HOME")
            .or_else(|| std::env::var_os("USERPROFILE"))
            .map(PathBuf::from)
            .unwrap_or_else(|| PathBuf::from("."))
    })
}

pub fn load_json_file<T: for<'de> Deserialize<'de>>(path: &PathBuf) -> Option<T> {
    let raw = fs::read_to_string(path).ok()?;
    serde_json::from_str(&raw).ok()
}

/// Atomically writes JSON configuration with owner-only (`0600`) permissions on Unix.
pub fn save_json_file<T: Serialize>(path: &PathBuf, value: &T) -> Result<(), String> {
    if let Some(parent) = path.parent() {
        secure_dir_permissions(&parent.to_path_buf());
    }
    let json = serde_json::to_string_pretty(value).map_err(|e| e.to_string())?;
    let tmp_path = path.with_extension("tmp");
    fs::write(&tmp_path, json).map_err(|e| e.to_string())?;
    #[cfg(unix)]
    {
        let _ = fs::set_permissions(&tmp_path, fs::Permissions::from_mode(0o600));
    }
    fs::rename(&tmp_path, path).map_err(|e| e.to_string())?;
    #[cfg(unix)]
    {
        let _ = fs::set_permissions(path, fs::Permissions::from_mode(0o600));
    }
    Ok(())
}

pub fn accounts_file(app: &AppHandle) -> PathBuf {
    app_data_dir(app).join("accounts.json")
}

pub fn permissions_file(app: &AppHandle) -> PathBuf {
    app_data_dir(app).join("permissions.json")
}

pub fn system_settings_file(app: &AppHandle) -> PathBuf {
    app_data_dir(app).join("system_settings.json")
}

/// Resolves asset directories cleanly across `tauri dev`, workspace root, and packaged releases.
pub fn resolve_asset_dir(app: &AppHandle, relative: &str) -> Option<PathBuf> {
    let mut candidates: Vec<PathBuf> = Vec::new();
    if let Ok(res_dir) = app.path().resource_dir() {
        candidates.push(res_dir.join(relative));
    }
    if let Ok(cwd) = std::env::current_dir() {
        candidates.push(cwd.join(relative));
        candidates.push(cwd.join("..").join(relative));
    }
    let manifest_dir = PathBuf::from(env!("CARGO_MANIFEST_DIR"));
    candidates.push(manifest_dir.join("..").join(relative));

    candidates.into_iter().find(|p| p.exists())
}
