mod commands;
mod guest_script;
mod security;
mod state;
mod tray;
mod updater;
mod webviews;

use std::sync::atomic::Ordering;
use std::time::Duration;
use tauri::image::Image;
use tauri::window::{Color, WindowBuilder};
use tauri::{LogicalPosition, LogicalSize, Manager, WebviewBuilder, WebviewUrl, WebviewWindowBuilder, WindowEvent};

use state::{load_json_file, permissions_file, system_settings_file, AppState};
use webviews::UI_WEBVIEW_LABEL;

pub fn run() {
    tauri::Builder::default()
        .plugin(tauri_plugin_single_instance::init(|app, _args, _cwd| {
            if let Some(win) = app.get_window("main") {
                let _ = win.show();
                let _ = win.unminimize();
                let _ = win.set_focus();
            }
        }))
        .plugin(tauri_plugin_opener::init())
        .plugin(tauri_plugin_dialog::init())
        .plugin(tauri_plugin_notification::init())
        .manage(AppState::default())
        .invoke_handler(tauri::generate_handler![
            commands::get_app_version,
            commands::get_init_info,
            commands::splash_finished,
            commands::get_system_theme,
            commands::set_theme_mode,
            commands::update_tray_badge,
            commands::update_tray_settings,
            commands::show_native_notification,
            commands::get_accounts,
            commands::save_accounts,
            commands::delete_account_data,
            commands::clear_account_cache,
            commands::ensure_account_webview,
            commands::show_account_webview,
            commands::hide_all_account_webviews,
            commands::hibernate_account_webview,
            commands::reload_account_webview,
            commands::resize_webview_area,
            commands::update_account_dnd,
            commands::get_memory_stats,
            commands::update_permission_settings,
            commands::update_notification_settings,
            commands::check_internet,
            commands::open_external_url,
            commands::get_default_downloads_path,
            commands::select_download_directory,
            commands::reset_download_directory,
            commands::set_download_path,
            commands::get_system_settings,
            commands::set_network_settings,
            commands::set_spellchecker_languages,
            commands::get_system_info,
            commands::load_locale,
            commands::load_themes,
            commands::check_for_updates,
            commands::download_update,
            commands::install_and_restart_update,
            commands::guest_report_profile,
            commands::guest_dispatch_notification,
            commands::guest_open_external,
        ])
        .setup(|app| {
            let handle = app.handle().clone();

            // Hydrate persisted permissions & system settings
            if let Some(state) = handle.try_state::<AppState>() {
                if let Some(perms) = load_json_file(&permissions_file(&handle)) {
                    if let Ok(mut guard) = state.permissions.lock() {
                        *guard = perms;
                    }
                }
                if let Some(sys) = load_json_file(&system_settings_file(&handle)) {
                    if let Ok(mut guard) = state.system_settings.lock() {
                        *guard = sys;
                    }
                }
            }

            let app_icon = Image::from_bytes(include_bytes!("../icons/icon.png")).ok();

            // 1. Create branded frameless transparent splash window
            let mut splash_builder = WebviewWindowBuilder::new(
                &handle,
                "splash",
                WebviewUrl::App("src/windows/splash/splash.html".into()),
            )
            .title("WhatsNexus - Loading")
            .inner_size(480.0, 300.0)
            .resizable(false)
            .decorations(false)
            .shadow(false)
            .skip_taskbar(true)
            .transparent(true)
            .background_color(Color(0, 0, 0, 0))
            .always_on_top(true)
            .center()
            .visible(true);

            if let Some(ref icon) = app_icon {
                splash_builder = splash_builder.icon(icon.clone())?;
            }
            let _splash = splash_builder.build()?;

            // 2. Create main native window (initially hidden while splash runs)
            let mut main_builder = WindowBuilder::new(&handle, "main")
                .title("WhatsNexus")
                .inner_size(1200.0, 800.0)
                .min_inner_size(760.0, 520.0)
                .background_color(Color(21, 28, 23, 255))
                .visible(false)
                .center();

            if let Some(ref icon) = app_icon {
                main_builder = main_builder.icon(icon.clone())?;
            }
            let main_window = main_builder.build()?;

            // 3. Attach primary UI child WebView (sidebar, settings, offline overlay, Doom iframe)
            let ui_builder = WebviewBuilder::new(
                UI_WEBVIEW_LABEL,
                WebviewUrl::App("src/renderer/index.html".into()),
            )
            .background_color(Color(21, 28, 23, 255));
            let _ui_wv = main_window.add_child(
                ui_builder,
                LogicalPosition::new(0.0, 0.0),
                LogicalSize::new(1200.0, 800.0),
            )?;

            // Wire window resize & close-to-tray behavior
            let evt_handle = handle.clone();
            main_window.on_window_event(move |event| match event {
                WindowEvent::Resized(_) | WindowEvent::ScaleFactorChanged { .. } => {
                    webviews::resize_layout(&evt_handle);
                }
                WindowEvent::CloseRequested { api, .. } => {
                    let quitting = evt_handle
                        .try_state::<AppState>()
                        .map(|s| s.is_quitting.load(Ordering::SeqCst))
                        .unwrap_or(false);
                    if !quitting {
                        api.prevent_close();
                        if let Some(w) = evt_handle.get_window("main") {
                            let _ = w.hide();
                        }
                    }
                }
                _ => {}
            });

            // 4. Persistent system tray
            let _ = tray::create_tray(&handle);

            // 5. Fallback 7500ms splash screen transition per Sentinel specification
            let timer_handle = handle.clone();
            tauri::async_runtime::spawn(async move {
                std::thread::sleep(Duration::from_millis(7500));
                if let Some(splash) = timer_handle.get_webview_window("splash") {
                    let _ = splash.destroy();
                    if let Some(main_win) = timer_handle.get_window("main") {
                        let _ = main_win.show();
                        let _ = main_win.set_focus();
                        webviews::resize_layout(&timer_handle);
                    }
                }
            });

            Ok(())
        })
        .run(tauri::generate_context!())
        .expect("error while running WhatsNexus Tauri application");
}
