use std::sync::atomic::Ordering;
use tauri::image::Image;
use tauri::menu::{Menu, MenuItem};
use tauri::tray::{MouseButton, MouseButtonState, TrayIconBuilder, TrayIconEvent};
use tauri::{AppHandle, Manager};

use crate::state::{resolve_asset_dir, AppState};

pub const TRAY_ID: &str = "main-tray";

fn tray_icon_filename(unread_count: u32, style: &str, show_badge: bool) -> &'static str {
    let has_badge = show_badge && unread_count > 0;
    match (style, has_badge) {
        ("light", true) => "tray-light-badge.png",
        ("light", false) => "tray-light.png",
        ("dark", true) => "tray-dark-badge.png",
        ("dark", false) => "tray-dark.png",
        (_, true) => "tray-green-badge.png",
        (_, false) => "tray-green.png",
    }
}

pub fn load_tray_image(app: &AppHandle, unread_count: u32, style: &str, show_badge: bool) -> Option<Image<'static>> {
    let filename = tray_icon_filename(unread_count, style, show_badge);
    if let Some(img_dir) = resolve_asset_dir(app, "src/img") {
        let icon_path = img_dir.join(filename);
        if icon_path.exists() {
            if let Ok(img) = Image::from_path(icon_path) {
                return Some(img);
            }
        }
        let fallback = img_dir.join("icon.png");
        if let Ok(img) = Image::from_path(fallback) {
            return Some(img);
        }
    }
    Image::from_bytes(include_bytes!("../icons/icon.png")).ok()
}

pub fn create_tray(app: &AppHandle) -> tauri::Result<()> {
    let show_item = MenuItem::with_id(app, "show", "Mostrar WhatsNexus", true, None::<&str>)?;
    let quit_item = MenuItem::with_id(app, "quit", "Salir", true, None::<&str>)?;
    let menu = Menu::with_items(app, &[&show_item, &quit_item])?;

    let mut builder = TrayIconBuilder::with_id(TRAY_ID)
        .menu(&menu)
        .tooltip("WhatsNexus")
        .show_menu_on_left_click(false)
        .on_menu_event(|app, event| match event.id.as_ref() {
            "show" => {
                if let Some(win) = app.get_window("main") {
                    let _ = win.show();
                    let _ = win.unminimize();
                    let _ = win.set_focus();
                }
            }
            "quit" => {
                if let Some(state) = app.try_state::<AppState>() {
                    state.is_quitting.store(true, Ordering::SeqCst);
                }
                app.exit(0);
            }
            _ => {}
        })
        .on_tray_icon_event(|tray, event| {
            if let TrayIconEvent::Click {
                button: MouseButton::Left,
                button_state: MouseButtonState::Up,
                ..
            } = event
            {
                let app = tray.app_handle();
                if let Some(win) = app.get_window("main") {
                    if win.is_visible().unwrap_or(false) {
                        let _ = win.hide();
                    } else {
                        let _ = win.show();
                        let _ = win.unminimize();
                        let _ = win.set_focus();
                    }
                }
            }
        });

    if let Some(img) = load_tray_image(app, 0, "auto", true) {
        builder = builder.icon(img);
    }

    let _tray = builder.build(app)?;
    Ok(())
}

pub fn refresh_tray(app: &AppHandle) {
    let state = match app.try_state::<AppState>() {
        Some(s) => s,
        None => return,
    };
    let unread = state.unread_count.load(Ordering::SeqCst);
    let tray_cfg = state.tray_settings.lock().ok().map(|g| g.clone()).unwrap_or_default();

    if let Some(tray) = app.tray_by_id(TRAY_ID) {
        if let Some(img) = load_tray_image(app, unread, &tray_cfg.style, tray_cfg.show_badge) {
            let _ = tray.set_icon(Some(img));
        }
        let tip = if unread > 0 {
            format!("WhatsNexus ({unread} unread)")
        } else {
            "WhatsNexus".to_string()
        };
        let _ = tray.set_tooltip(Some(&tip));
    }
}
