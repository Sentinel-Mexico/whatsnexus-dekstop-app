/* WhatsNexus Tauri v2 Frontend Bridge (replaces Electron preload scripts) */
(function () {
  function getTauri() {
    return window.__TAURI__ || null;
  }

  function invoke(cmd, args) {
    const t = getTauri();
    if (t && t.core && typeof t.core.invoke === 'function') {
      return t.core.invoke(cmd, args);
    }
    return Promise.resolve(null);
  }

  function listen(eventName, handler) {
    const t = getTauri();
    if (t && t.event && typeof t.event.listen === 'function') {
      let unlistenFn = null;
      t.event.listen(eventName, (event) => {
        if (typeof handler === 'function') {
          handler(event.payload, event);
        }
      }).then((fn) => {
        unlistenFn = fn;
      }).catch(() => {});
      return () => {
        if (typeof unlistenFn === 'function') unlistenFn();
      };
    }
    return () => {};
  }

  const appInfo = {
    version: '3.1.2',
    appVersion: '3.1.2',
    platform: navigator.platform || 'linux',
    arch: 'x64',
    runtime: 'Tauri v2 (Rust)',
    electronVersion: 'Tauri v2',
    chromeVersion: 'Native WebView'
  };

  const api = {
    isTauri: true,
    appInfo,
    webviewPreloadPath: '',
    systemIsDark: window.matchMedia ? window.matchMedia('(prefers-color-scheme: dark)').matches : true,

    // Hydrate runtime info from Rust backend
    init() {
      return invoke('get_init_info').then((info) => {
        if (info && typeof info === 'object') {
          Object.assign(appInfo, info);
          if (typeof info.systemIsDark === 'boolean') {
            api.systemIsDark = info.systemIsDark;
          }
        }
        return appInfo;
      }).catch(() => appInfo);
    },

    // System & theme
    getSystemTheme: () => invoke('get_system_theme'),
    onSystemThemeUpdated: (cb) => listen('system-theme-updated', cb),
    setThemeMode: (mode) => invoke('set_theme_mode', { mode: String(mode || 'auto') }),

    // Tray & notifications
    updateTrayBadge: (count) => invoke('update_tray_badge', { count: Math.max(0, Number(count) || 0) }),
    updateTraySettings: (settings) => invoke('update_tray_settings', { settings }),
    showNativeNotification: (data) => invoke('show_native_notification', {
      title: (data && data.title) || 'WhatsApp',
      body: (data && data.body) || '',
      silent: !!(data && data.silent)
    }),

    // Permissions & notification preferences
    updatePermissionSettings: (permissions) => invoke('update_permission_settings', { permissions }),
    updateNotificationSettings: (notifications) => invoke('update_notification_settings', { notifications }),

    // External URLs & connectivity
    openExternal: (url) => invoke('open_external_url', { url }),
    openExternalUrl: (url) => invoke('open_external_url', { url }),
    checkInternet: (customUrl) => invoke('check_internet', { customUrl: customUrl || null }),

    // Downloads
    selectFolder: () => invoke('select_download_directory'),
    selectDownloadDirectory: () => invoke('select_download_directory'),
    getDefaultDownloadsPath: () => invoke('get_default_downloads_path'),
    resetFolder: () => invoke('reset_download_directory'),
    resetDownloadDirectory: () => invoke('reset_download_directory'),
    setDownloadPath: (newPath) => invoke('set_download_path', { newPath }),
    onDefaultDownloadsPath: (cb) => listen('default-downloads-path', cb),

    // System, network & spellcheck
    getSystemSettings: () => invoke('get_system_settings'),
    setNetworkSettings: (network) => invoke('set_network_settings', { network }),
    setSpellcheckerLanguage: (lang) => invoke('set_spellchecker_languages', { languages: [lang] }),
    setSpellcheckerLanguages: (langs) => invoke('set_spellchecker_languages', { languages: Array.isArray(langs) ? langs : [langs] }),
    getSystemInfo: () => invoke('get_system_info'),

    // Locales & themes
    loadLocale: (langCode) => invoke('load_locale', { langCode }),
    loadThemes: () => invoke('load_themes'),

    // Accounts persistence
    getAccounts: () => invoke('get_accounts'),
    saveAccounts: (accounts) => invoke('save_accounts', { accounts }),
    deleteAccountData: (accountId) => invoke('delete_account_data', { accountId }),
    clearAccountCache: (accountId) => invoke('clear_account_cache', { accountId }),

    // Native Tauri multi-webview lifecycle (aggressive RAM savings)
    ensureAccountWebview: (accountId, partition, dnd, darkMode) =>
      invoke('ensure_account_webview', {
        accountId,
        partition: partition || accountId,
        dnd: !!dnd,
        darkMode: darkMode !== false
      }),
    showAccountWebview: (accountId) => invoke('show_account_webview', { accountId }),
    hideAllAccountWebviews: () => invoke('hide_all_account_webviews'),
    hibernateAccountWebview: (accountId) => invoke('hibernate_account_webview', { accountId }),
    reloadAccountWebview: (accountId) => invoke('reload_account_webview', { accountId }),
    resizeWebviewArea: (bounds) => invoke('resize_webview_area', { bounds }),
    updateAccountDnd: (accountId, dnd) => invoke('update_account_dnd', { accountId, dnd: !!dnd }),
    getMemoryStats: () => invoke('get_memory_stats'),

    // Backward-compatible shim
    destroyWebviewContents: (partition) => {
      if (typeof partition === 'string') {
        const cleanId = partition.replace(/^persist:/, '');
        return invoke('hibernate_account_webview', { accountId: cleanId });
      }
      return Promise.resolve();
    },

    // Guest events emitted from Rust
    onGuestProfilePicture: (cb) => listen('guest-profile-picture', cb),
    onGuestProfileName: (cb) => listen('guest-profile-name', cb),
    onGuestNotification: (cb) => listen('guest-notification', cb),
    onGuestUnreadCount: (cb) => listen('guest-unread-count', cb),
    onSelectAccount: (cb) => listen('select-account', cb),

    // Updater (Native in-app download, verification, install & restart)
    updater: {
      checkForUpdates: (silent = false) => invoke('check_for_updates', { silent: !!silent }),
      downloadUpdate: () => invoke('download_update'),
      installUpdate: () => invoke('install_and_restart_update'),
      check: (silent = false) => invoke('check_for_updates', { silent: !!silent }),
      startDownload: () => invoke('download_update'),
      installAndRestart: () => invoke('install_and_restart_update'),
      onUpdateAvailable: (cb) => listen('update-available', cb),
      onUpdateNotAvailable: (cb) => listen('update-not-available', cb),
      onDownloadProgress: (cb) => listen('download-progress', cb),
      onUpdateDownloaded: (cb) => listen('update-downloaded', cb),
      onUpdateInstalling: (cb) => listen('update-installing', cb),
      onError: (cb) => listen('update-error', cb)
    }
  };

  window.whatsnexusAPI = api;
  window.electronAPI = api;

  // Splash API bridge
  window.splashAPI = {
    getAppVersion: () => appInfo.version,
    getAppVersionAsync: () => invoke('get_app_version').then((v) => {
      if (v) {
        appInfo.version = String(v);
        appInfo.appVersion = String(v);
      }
      return appInfo.version;
    }).catch(() => appInfo.version),
    finishSplash: () => invoke('splash_finished')
  };

  // Pre-warm init info ASAP
  api.init();
})();
