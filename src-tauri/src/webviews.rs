use serde_json::json;
use std::fs;
use std::sync::atomic::Ordering;
use tauri::webview::NewWindowResponse;
use tauri::{AppHandle, Emitter, LogicalPosition, LogicalSize, Manager, Rect, WebviewBuilder, WebviewUrl};
use tauri_plugin_opener::OpenerExt;
use url::Url;

use crate::guest_script::build_guest_init_script;
use crate::security::{
    build_proxy_url, is_internal_guest_url, is_safe_external_url, is_whatsapp_service_host,
    sanitize_id,
};
use crate::state::{app_data_dir, secure_dir_permissions, AppState, MemoryStats, WebviewBounds};

pub const UI_WEBVIEW_LABEL: &str = "ui";
pub const WHATSAPP_WEB_URL: &str = "https://web.whatsapp.com/";
pub const GUEST_USER_AGENT: &str =
    "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/131.0.0.0 Safari/537.36";

pub fn account_label(account_id: &str) -> String {
    format!("acc_{}", sanitize_id(account_id))
}

pub fn partition_dir(app: &AppHandle, partition: &str) -> std::path::PathBuf {
    let base = app_data_dir(app).join("partitions");
    secure_dir_permissions(&base);
    let safe = sanitize_id(partition);
    let dir = base.join(safe);
    secure_dir_permissions(&dir);
    if let (Ok(canon_base), Ok(canon_dir)) = (fs::canonicalize(&base), fs::canonicalize(&dir)) {
        if canon_dir.starts_with(&canon_base) {
            return canon_dir;
        }
    }
    base.join("default")
}

pub fn rect_from_bounds(bounds: &WebviewBounds) -> (LogicalPosition<f64>, LogicalSize<f64>) {
    (
        LogicalPosition::new(bounds.x.max(0.0), bounds.y.max(0.0)),
        LogicalSize::new(bounds.width.max(100.0), bounds.height.max(100.0)),
    )
}

pub fn ensure_account_webview(
    app: &AppHandle,
    account_id: &str,
    partition: &str,
    dnd: bool,
    dark_mode: bool,
) -> Result<String, String> {
    let label = account_label(account_id);
    if app.get_webview(&label).is_some() {
        return Ok(label);
    }

    let main_window = app
        .get_window("main")
        .ok_or_else(|| "Main window not initialized".to_string())?;

    let state = app.state::<AppState>();
    let (bounds, notifications, permissions, network) = {
        let b = state.webview_bounds.lock().map_err(|e| e.to_string())?.clone();
        let sys = state.system_settings.lock().map_err(|e| e.to_string())?;
        let p = state.permissions.lock().map_err(|e| e.to_string())?.clone();
        (b, sys.notifications.clone(), p, sys.network.clone())
    };

    if let Ok(mut dnd_map) = state.account_dnd.lock() {
        dnd_map.insert(account_id.to_string(), dnd);
    }

    let script = build_guest_init_script(
        account_id,
        dnd,
        dark_mode,
        network.webrtc_shield,
        &notifications,
        &permissions,
    );

    let data_dir = partition_dir(app, if partition.is_empty() { account_id } else { partition });
    let target_url = Url::parse(WHATSAPP_WEB_URL).map_err(|e| e.to_string())?;

    let new_win_app = app.clone();
    let title_app = app.clone();
    let title_account_id = account_id.to_string();

    let mut builder = WebviewBuilder::new(&label, WebviewUrl::External(target_url))
        .user_agent(GUEST_USER_AGENT)
        .data_directory(data_dir)
        .initialization_script(&script)
        .on_navigation(move |url| is_internal_guest_url(url.as_str()))
        .on_new_window(move |url, _features| {
            let raw = url.as_str();
            if is_safe_external_url(raw) && !is_whatsapp_service_host(raw) {
                let _ = new_win_app.opener().open_url(raw, None::<&str>);
            }
            NewWindowResponse::Deny
        })
        .on_document_title_changed(move |_wv, title| {
            let unread = parse_unread_from_title(&title);
            let _ = title_app.emit_to(
                UI_WEBVIEW_LABEL,
                "guest-unread-count",
                json!({
                    "accountId": title_account_id,
                    "count": unread,
                    "title": title,
                }),
            );
        });

    if let Some(proxy_url) = build_proxy_url(&network) {
        builder = builder.proxy_url(proxy_url);
    }

    let (pos, size) = rect_from_bounds(&bounds);
    let wv = main_window
        .add_child(builder, pos, size)
        .map_err(|e| format!("Failed to create guest webview: {e}"))?;

    // Start hidden until explicitly shown so overlays/settings are never occluded
    if !state.webviews_visible.load(Ordering::SeqCst) {
        let _ = wv.hide();
    }

    if let Ok(mut open) = state.open_webviews.lock() {
        open.insert(account_id.to_string());
    }
    if let Ok(mut rev) = state.webview_label_to_account_id.lock() {
        rev.insert(label.clone(), account_id.to_string());
    }

    Ok(label)
}

pub fn show_account_webview(app: &AppHandle, account_id: &str) -> Result<(), String> {
    let state = app.state::<AppState>();
    let target_label = account_label(account_id);
    let bounds = state.webview_bounds.lock().map_err(|e| e.to_string())?.clone();
    let (pos, size) = rect_from_bounds(&bounds);

    let open_ids: Vec<String> = state
        .open_webviews
        .lock()
        .map(|g| g.iter().cloned().collect())
        .unwrap_or_default();

    for id in open_ids {
        let lbl = account_label(&id);
        if let Some(wv) = app.get_webview(&lbl) {
            if lbl == target_label {
                let _ = wv.set_bounds(Rect {
                    position: pos.into(),
                    size: size.into(),
                });
                let _ = wv.show();
                send_to_guest(&wv, "set-tab-active", &json!(true));
            } else {
                let _ = wv.hide();
                send_to_guest(&wv, "set-tab-active", &json!(false));
            }
        }
    }

    if let Ok(mut active) = state.active_account_id.lock() {
        *active = Some(account_id.to_string());
    }
    state.webviews_visible.store(true, Ordering::SeqCst);
    Ok(())
}

pub fn hide_all_account_webviews(app: &AppHandle) -> Result<(), String> {
    let state = app.state::<AppState>();
    state.webviews_visible.store(false, Ordering::SeqCst);

    let open_ids: Vec<String> = state
        .open_webviews
        .lock()
        .map(|g| g.iter().cloned().collect())
        .unwrap_or_default();

    for id in open_ids {
        if let Some(wv) = app.get_webview(&account_label(&id)) {
            let _ = wv.hide();
            send_to_guest(&wv, "set-tab-active", &json!(false));
        }
    }
    Ok(())
}

/// Truly closes and destroys the OS WebView instance to reclaim all RAM.
pub fn hibernate_account_webview(app: &AppHandle, account_id: &str) -> Result<(), String> {
    let state = app.state::<AppState>();
    let lbl = account_label(account_id);
    if let Some(wv) = app.get_webview(&lbl) {
        let _ = wv.close();
    }
    if let Ok(mut open) = state.open_webviews.lock() {
        open.remove(account_id);
    }
    if let Ok(mut rev) = state.webview_label_to_account_id.lock() {
        rev.remove(&lbl);
    }
    if let Ok(mut active) = state.active_account_id.lock() {
        if active.as_deref() == Some(account_id) {
            *active = None;
        }
    }
    Ok(())
}

pub fn reload_account_webview(app: &AppHandle, account_id: &str) -> Result<(), String> {
    let lbl = account_label(account_id);
    if let Some(wv) = app.get_webview(&lbl) {
        wv.eval("window.location.reload();")
            .map_err(|e| e.to_string())?;
    }
    Ok(())
}

pub fn resize_layout(app: &AppHandle) {
    let main_window = match app.get_window("main") {
        Some(w) => w,
        None => return,
    };
    let scale = main_window.scale_factor().unwrap_or(1.0);
    let phys_size = match main_window.inner_size() {
        Ok(s) => s,
        Err(_) => return,
    };
    let win_w = (phys_size.width as f64 / scale).max(100.0);
    let win_h = (phys_size.height as f64 / scale).max(100.0);

    if let Some(ui) = app.get_webview(UI_WEBVIEW_LABEL) {
        let _ = ui.set_bounds(Rect {
            position: LogicalPosition::new(0.0, 0.0).into(),
            size: LogicalSize::new(win_w, win_h).into(),
        });
    }

    if let Some(state) = app.try_state::<AppState>() {
        let mut bounds = match state.webview_bounds.lock() {
            Ok(g) => g,
            Err(_) => return,
        };
        let sidebar_x = bounds.x.max(0.0).min(win_w - 100.0);
        bounds.width = (win_w - sidebar_x).max(100.0);
        bounds.height = (win_h - bounds.y.max(0.0)).max(100.0);
        let (pos, size) = rect_from_bounds(&bounds);
        drop(bounds);

        let open_ids: Vec<String> = state
            .open_webviews
            .lock()
            .map(|g| g.iter().cloned().collect())
            .unwrap_or_default();

        for id in open_ids {
            if let Some(wv) = app.get_webview(&account_label(&id)) {
                let _ = wv.set_bounds(Rect {
                    position: pos.into(),
                    size: size.into(),
                });
            }
        }
    }
}

pub fn set_webview_bounds(app: &AppHandle, bounds: WebviewBounds) -> Result<(), String> {
    let state = app.state::<AppState>();
    let (pos, size) = rect_from_bounds(&bounds);
    {
        let mut b = state.webview_bounds.lock().map_err(|e| e.to_string())?;
        *b = bounds;
    }

    let open_ids: Vec<String> = state
        .open_webviews
        .lock()
        .map(|g| g.iter().cloned().collect())
        .unwrap_or_default();

    for id in open_ids {
        if let Some(wv) = app.get_webview(&account_label(&id)) {
            let _ = wv.set_bounds(Rect {
                position: pos.into(),
                size: size.into(),
            });
        }
    }
    Ok(())
}

pub fn send_to_guest(wv: &tauri::Webview, channel: &str, payload: &serde_json::Value) {
    let ch = serde_json::to_string(channel).unwrap_or_else(|_| "\"\"".to_string());
    let pl = serde_json::to_string(payload).unwrap_or_else(|_| "null".to_string());
    let script = format!("window.__WN_BRIDGE__ && window.__WN_BRIDGE__.receive({ch}, {pl});");
    let _ = wv.eval(&script);
}

pub fn broadcast_to_account_webviews(app: &AppHandle, channel: &str, payload: &serde_json::Value) {
    let state = match app.try_state::<AppState>() {
        Some(s) => s,
        None => return,
    };
    let open_ids: Vec<String> = state
        .open_webviews
        .lock()
        .map(|g| g.iter().cloned().collect())
        .unwrap_or_default();
    for id in open_ids {
        if let Some(wv) = app.get_webview(&account_label(&id)) {
            send_to_guest(&wv, channel, payload);
        }
    }
}

pub fn parse_unread_from_title(title: &str) -> u32 {
    if let Some(start) = title.find('(') {
        if let Some(end) = title[start + 1..].find(')') {
            let inner = &title[start + 1..start + 1 + end];
            if let Ok(n) = inner.trim().parse::<u32>() {
                return n;
            }
        }
    }
    0
}

#[cfg(target_os = "linux")]
pub fn collect_memory_stats(app: &AppHandle) -> MemoryStats {
    let page_size_kb = 4.0_f64;
    let self_pid = std::process::id();

    let read_mem_mb = |pid: u32| -> f64 {
        let smaps_path = format!("/proc/{pid}/smaps_rollup");
        if let Ok(content) = fs::read_to_string(smaps_path) {
            for line in content.lines() {
                if let Some(rest) = line.strip_prefix("Pss:") {
                    if let Some(kb_str) = rest.split_whitespace().next() {
                        if let Ok(kb) = kb_str.parse::<f64>() {
                            return kb / 1024.0;
                        }
                    }
                }
            }
        }
        let statm_path = format!("/proc/{pid}/statm");
        if let Ok(content) = fs::read_to_string(statm_path) {
            if let Some(resident_pages) = content.split_whitespace().nth(1) {
                if let Ok(pages) = resident_pages.parse::<f64>() {
                    return (pages * page_size_kb) / 1024.0;
                }
            }
        }
        0.0
    };

    let app_rss = read_mem_mb(self_pid);
    let mut children_rss = 0.0_f64;

    if let Ok(entries) = fs::read_dir("/proc") {
        let mut descendants = std::collections::HashSet::new();
        let mut parents: Vec<(u32, u32)> = Vec::new();
        for entry in entries.flatten() {
            let name = entry.file_name();
            if let Ok(pid) = name.to_string_lossy().parse::<u32>() {
                let stat_path = format!("/proc/{pid}/stat");
                if let Ok(stat) = fs::read_to_string(stat_path) {
                    if let Some(rparen) = stat.rfind(')') {
                        let rest = &stat[rparen + 1..];
                        if let Some(ppid_str) = rest.split_whitespace().nth(1) {
                            if let Ok(ppid) = ppid_str.parse::<u32>() {
                                parents.push((pid, ppid));
                            }
                        }
                    }
                }
            }
        }

        // Collect all descendant PIDs of the WhatsNexus host process (WebKitWebProcess / WebKitNetworkProcess)
        let mut frontier = vec![self_pid];
        while let Some(current) = frontier.pop() {
            for &(pid, ppid) in &parents {
                if ppid == current && descendants.insert(pid) {
                    frontier.push(pid);
                }
            }
        }

        for pid in descendants {
            children_rss += read_mem_mb(pid);
        }
    }

    let active_count = app
        .try_state::<AppState>()
        .and_then(|s| s.open_webviews.lock().ok().map(|g| g.len()))
        .unwrap_or(0);

    let round1 = |v: f64| (v * 10.0).round() / 10.0;
    MemoryStats {
        app_rss_mb: round1(app_rss),
        webviews_rss_mb: round1(children_rss),
        total_rss_mb: round1(app_rss + children_rss),
        active_webviews_count: active_count,
    }
}

#[cfg(not(target_os = "linux"))]
pub fn collect_memory_stats(app: &AppHandle) -> MemoryStats {
    let active_count = app
        .try_state::<AppState>()
        .and_then(|s| s.open_webviews.lock().ok().map(|g| g.len()))
        .unwrap_or(0);
    MemoryStats {
        app_rss_mb: 0.0,
        webviews_rss_mb: 0.0,
        total_rss_mb: 0.0,
        active_webviews_count: active_count,
    }
}

#[cfg(test)]
mod tests {
    use super::parse_unread_from_title;

    #[test]
    fn parses_whatsapp_unread_badge_titles() {
        assert_eq!(parse_unread_from_title("(12) WhatsApp"), 12);
        assert_eq!(parse_unread_from_title("(1) WhatsApp Web"), 1);
        assert_eq!(parse_unread_from_title("WhatsApp"), 0);
        assert_eq!(parse_unread_from_title("(abc) WhatsApp"), 0);
    }
}
