use crate::state::{NotificationSettings, PermissionSettings};

/// Generates the guest initialization script injected into every isolated
/// WhatsApp Web child WebView (`acc_<id>`). Preserves all preload behavior
/// from the original Electron client while routing IPC through Tauri commands.
pub fn build_guest_init_script(
    account_id: &str,
    dnd: bool,
    dark_mode: bool,
    webrtc_shield: bool,
    notifications: &NotificationSettings,
    permissions: &PermissionSettings,
) -> String {
    let account_id_json = serde_json::to_string(account_id).unwrap_or_else(|_| "\"\"".to_string());
    let notif_json = serde_json::to_string(notifications).unwrap_or_else(|_| "{}".to_string());
    let perms_json = serde_json::to_string(permissions).unwrap_or_else(|_| "{}".to_string());

    format!(
        r#"(function() {{
  if (window.__WN_GUEST_INSTALLED__) return;
  window.__WN_GUEST_INSTALLED__ = true;

  const ACCOUNT_ID = {account_id_json};
  let isDnd = {dnd};
  let isDarkMode = {dark_mode};
  let webrtcShield = {webrtc_shield};
  let isTabActive = true;
  let lastProfileSrc = null;
  let lastReportedAvatar = null;
  let lastProfileName = null;
  let observer = null;
  let intervalId = null;
  let captureInFlight = false;
  let postLoginAttempts = 0;
  const MAX_POST_LOGIN_ATTEMPTS = 60;
  const MAX_AVATAR_DATA_BYTES = 240 * 1024;
  const activePermissionStatuses = [];

  let notificationSettings = {notif_json};
  let appPermissions = {perms_json};

  function invokeTauri(cmd, args) {{
    try {{
      const t = window.__TAURI__;
      if (t && t.core && typeof t.core.invoke === 'function') {{
        return t.core.invoke(cmd, args).catch(() => {{}});
      }}
      const ti = window.__TAURI_INTERNALS__;
      if (ti && typeof ti.invoke === 'function') {{
        return ti.invoke(cmd, args).catch(() => {{}});
      }}
    }} catch (_) {{}}
    return Promise.resolve();
  }}

  function updatePreloadPermissions(perms) {{
    if (!perms) return;
    const oldMic = appPermissions.microphone !== false;
    const oldCam = !!appPermissions.camera;
    const oldLoc = !!appPermissions.location;
    appPermissions = Object.assign({{}}, appPermissions, perms);
    const newMic = appPermissions.microphone !== false;
    const newCam = !!appPermissions.camera;
    const newLoc = !!appPermissions.location;
    activePermissionStatuses.forEach((s) => {{
      try {{
        let changed = false;
        let next = s.state;
        if (s.name === 'microphone' && oldMic !== newMic) {{ next = newMic ? 'granted' : 'denied'; changed = true; }}
        else if (s.name === 'camera' && oldCam !== newCam) {{ next = newCam ? 'granted' : 'denied'; changed = true; }}
        else if (s.name === 'geolocation' && oldLoc !== newLoc) {{ next = newLoc ? 'granted' : 'denied'; changed = true; }}
        if (changed) {{
          s.state = next;
          s.status = next;
          if (typeof s.onchange === 'function') s.onchange(new Event('change'));
          s.dispatchEvent(new Event('change'));
        }}
      }} catch (_) {{}}
    }});
  }}

  function updatePreloadNotifications(data) {{
    if (!data) return;
    const oldDesktop = notificationSettings.desktopNotifications !== false;
    notificationSettings = Object.assign({{}}, notificationSettings, data);
    const newDesktop = notificationSettings.desktopNotifications !== false;
    if (oldDesktop !== newDesktop) {{
      const next = newDesktop ? 'granted' : 'denied';
      activePermissionStatuses.forEach((s) => {{
        if (s.name === 'notifications') {{
          try {{
            s.state = next;
            s.status = next;
            if (typeof s.onchange === 'function') s.onchange(new Event('change'));
            s.dispatchEvent(new Event('change'));
          }} catch (_) {{}}
        }}
      }});
    }}
  }}

  function applyThemeToGuest(dark) {{
    isDarkMode = !!dark;
    if (document.documentElement) {{
      document.documentElement.classList.toggle('dark', isDarkMode);
      document.documentElement.classList.toggle('light', !isDarkMode);
    }}
    if (document.body) {{
      document.body.classList.toggle('dark', isDarkMode);
      document.body.classList.toggle('light', !isDarkMode);
    }}
  }}

  // Immutable host-to-guest bridge invoked by Rust via webview.eval(...)
  const bridge = Object.freeze({{
    receive(channel, payload) {{
      if (channel === 'update-account-settings' && payload && typeof payload.dnd === 'boolean') isDnd = payload.dnd;
      else if (channel === 'update-notification-settings' || channel === 'notifications:updated') updatePreloadNotifications(payload);
      else if (channel === 'update-permission-settings' || channel === 'permissions:updated') updatePreloadPermissions(payload);
      else if (channel === 'set-dark-mode') applyThemeToGuest(!!payload);
      else if (channel === 'set-tab-active') {{
        isTabActive = !!payload;
        if (isTabActive) setTimeout(extractProfile, 600);
      }}
      else if (channel === 'set-webrtc-shield') webrtcShield = !!payload;
    }}
  }});
  try {{
    Object.defineProperty(window, '__WN_BRIDGE__', {{
      value: bridge,
      writable: false,
      configurable: false,
      enumerable: false
    }});
  }} catch (_) {{}}

  // Selective notification chime mute (preserves user-initiated voice notes/videos)
  try {{
    const origAudioPlay = HTMLAudioElement.prototype.play;
    HTMLAudioElement.prototype.play = function() {{
      const shouldMuteAlert = isDnd || (notificationSettings && notificationSettings.notificationSound === false);
      if (shouldMuteAlert) {{
        const isUserGesture = (navigator.userActivation && navigator.userActivation.isActive) ||
          (window.event && (window.event.type === 'click' || window.event.type === 'pointerdown' || window.event.type === 'pointerup'));
        const isMedia = isUserGesture || (this.duration && this.duration > 2.5);
        if (!isMedia) {{
          this.muted = true;
          this.volume = 0;
          return Promise.resolve();
        }}
      }}
      return origAudioPlay.apply(this, arguments);
    }};
  }} catch (_) {{}}

  // WebRTC JS API Shield
  function applyWebrtcShield() {{
    if (!webrtcShield) return;
    const blocked = function() {{
      throw new DOMException('WebRTC disabled by WhatsNexus Privacy Shield', 'NotAllowedError');
    }};
    try {{
      ['RTCPeerConnection', 'webkitRTCPeerConnection', 'RTCSessionDescription', 'RTCIceCandidate'].forEach((api) => {{
        Object.defineProperty(window, api, {{ value: blocked, configurable: true, writable: true }});
      }});
    }} catch (_) {{}}
  }}
  applyWebrtcShield();

  function makeCircularAvatar(src, cb) {{
    if (!src) return cb(null);
    try {{
      const img = new Image();
      if (src.startsWith('http://') || src.startsWith('https://')) img.crossOrigin = 'anonymous';
      img.onload = () => {{
        try {{
          const size = Math.min(img.width, img.height) || 128;
          const canvas = document.createElement('canvas');
          canvas.width = size;
          canvas.height = size;
          const ctx = canvas.getContext('2d');
          ctx.beginPath();
          ctx.arc(size / 2, size / 2, size / 2, 0, Math.PI * 2);
          ctx.closePath();
          ctx.clip();
          ctx.drawImage(img, 0, 0, size, size);
          cb(canvas.toDataURL('image/png'));
        }} catch (_) {{ cb(null); }}
      }};
      img.onerror = () => cb(null);
      img.src = src;
    }} catch (_) {{ cb(null); }}
  }}

  function dispatchNotification(title, options = {{}}) {{
    if (isDnd || notificationSettings.desktopNotifications === false) return;
    const send = (iconDataUrl) => invokeTauri('guest_dispatch_notification', {{
      accountId: ACCOUNT_ID,
      title: title || 'WhatsApp',
      body: options.body || '',
      iconDataUrl: iconDataUrl || null
    }});
    if (options.icon) makeCircularAvatar(options.icon, send);
    else send(null);
  }}

  function CustomNotification(title, options = {{}}) {{
    const self = (this instanceof CustomNotification) ? this : Object.create(CustomNotification.prototype);
    self.title = title || 'WhatsApp';
    self.body = options.body || '';
    self.icon = options.icon || '';
    self.tag = options.tag || '';
    self.data = options.data || null;
    self.timestamp = Date.now();
    self.onclick = null;
    self.onclose = null;
    self.onerror = null;
    self.onshow = null;
    if (!isDnd && notificationSettings.desktopNotifications !== false) dispatchNotification(title, options);
    return self;
  }}
  CustomNotification.prototype = Object.create(EventTarget.prototype);
  CustomNotification.prototype.constructor = CustomNotification;
  CustomNotification.prototype.close = function() {{}};
  CustomNotification.maxActions = 2;
  Object.defineProperty(CustomNotification, 'permission', {{
    get: () => (notificationSettings.desktopNotifications === false ? 'denied' : 'granted'),
    configurable: true
  }});
  Object.defineProperty(CustomNotification.prototype, 'permission', {{
    get: () => (notificationSettings.desktopNotifications === false ? 'denied' : 'granted'),
    configurable: true
  }});
  CustomNotification.requestPermission = function(cb) {{
    const perm = notificationSettings.desktopNotifications === false ? 'denied' : 'granted';
    if (typeof cb === 'function') try {{ cb(perm); }} catch (_) {{}}
    return Promise.resolve(perm);
  }};
  try {{
    window.Notification = CustomNotification;
    Object.defineProperty(window, 'Notification', {{ value: CustomNotification, writable: true, configurable: true }});
  }} catch (_) {{}}

  if (navigator.permissions && typeof navigator.permissions.query === 'function') {{
    const origQuery = navigator.permissions.query.bind(navigator.permissions);
    navigator.permissions.query = function(params) {{
      const name = params && params.name;
      if (name === 'notifications' || name === 'microphone' || name === 'camera' || name === 'geolocation') {{
        const isGranted = name === 'notifications'
          ? notificationSettings.desktopNotifications !== false
          : name === 'microphone'
            ? appPermissions.microphone !== false
            : name === 'camera'
              ? !!appPermissions.camera
              : !!appPermissions.location;
        const state = isGranted ? 'granted' : 'denied';
        const et = new EventTarget();
        const statusObj = {{
          name, state, status: state, onchange: null,
          addEventListener: et.addEventListener.bind(et),
          removeEventListener: et.removeEventListener.bind(et),
          dispatchEvent: et.dispatchEvent.bind(et)
        }};
        activePermissionStatuses.push(statusObj);
        return Promise.resolve(statusObj);
      }}
      return origQuery(params);
    }};
  }}

  if (navigator.mediaDevices && typeof navigator.mediaDevices.getUserMedia === 'function') {{
    const origGUM = navigator.mediaDevices.getUserMedia.bind(navigator.mediaDevices);
    navigator.mediaDevices.getUserMedia = function(constraints) {{
      if (constraints) {{
        if (constraints.audio && appPermissions.microphone === false) return Promise.reject(new DOMException('Permission denied', 'NotAllowedError'));
        if (constraints.video && !appPermissions.camera) return Promise.reject(new DOMException('Permission denied', 'NotAllowedError'));
      }}
      return origGUM(constraints);
    }};
  }}

  if (window.ServiceWorkerRegistration && window.ServiceWorkerRegistration.prototype.showNotification) {{
    window.ServiceWorkerRegistration.prototype.showNotification = function(title, options) {{
      if (!isDnd && notificationSettings.desktopNotifications !== false) dispatchNotification(title, options);
      return Promise.resolve();
    }};
  }}

  const originalMatchMedia = window.matchMedia;
  window.matchMedia = function(query) {{
    if (typeof query === 'string' && query.includes('prefers-color-scheme')) {{
      return {{
        matches: query.includes('dark') ? isDarkMode : !isDarkMode,
        media: query, onchange: null,
        addListener() {{}}, removeListener() {{}},
        addEventListener() {{}}, removeEventListener() {{}},
        dispatchEvent() {{ return false; }}
      }};
    }}
    return originalMatchMedia ? originalMatchMedia.call(window, query) : {{ matches: false }};
  }};

  function isMetaAiElement(el) {{
    if (!el) return false;
    const blob = ((el.alt || '') + ' ' + (el.title || '') + ' ' + (el.src || '') + ' ' + (el.getAttribute('aria-label') || '') + ' ' + (el.getAttribute('data-testid') || '')).toLowerCase();
    if (blob.includes('meta ai') || blob.includes('meta-ai') || blob.includes('meta_ai')) return true;
    return !!el.closest('[aria-label*="Meta AI" i], [data-testid*="meta-ai" i], [title*="Meta AI" i]');
  }}

  function isWhatsAppInternalUrl(raw) {{
    try {{
      const parsed = new URL(raw, window.location.href);
      const h = (parsed.hostname || '').toLowerCase();
      return h === 'web.whatsapp.com' || h === 'whatsapp.net' || h.endsWith('.whatsapp.net');
    }} catch (_) {{
      return false;
    }}
  }}

  function isCandidateProfileImg(img) {{
    if (!img || !img.src) return false;
    if (img.src.startsWith('data:image/svg+xml')) return false;
    if (isMetaAiElement(img)) return false;
    if (img.closest('#pane-side, #main')) return false;
    if (img.naturalWidth > 0 && img.naturalWidth < 20) return false;
    return true;
  }}

  function findOwnProfileImage() {{
    const selectors = [
      '[data-testid="menu-bar-user-avatar"] img',
      '[data-testid="chatlist-header"] button img',
      'button[aria-label*="Profile" i] img',
      'button[aria-label*="Perfil" i] img',
      'button[aria-label*="Profil" i] img',
      'button[aria-label*="Профиль" i] img',
      'header button img',
      'nav button img'
    ];
    for (const sel of selectors) {{
      for (const img of document.querySelectorAll(sel)) {{
        if (isCandidateProfileImg(img)) return img;
      }}
    }}
    // Language-agnostic structural fallback: left navigation rail / header outside chat list
    const railCandidates = document.querySelectorAll('header img, nav img, [role="navigation"] img');
    for (const img of railCandidates) {{
      if (!isCandidateProfileImg(img)) continue;
      const rect = img.getBoundingClientRect();
      if (rect.width >= 20 && rect.width <= 72 && rect.left < 120) {{
        return img;
      }}
    }}
    return null;
  }}

  function drawToDataUrl(imageEl) {{
    const size = 96;
    const nw = imageEl.naturalWidth || imageEl.width || size;
    const nh = imageEl.naturalHeight || imageEl.height || size;
    const side = Math.min(nw, nh);
    const sx = Math.max(0, (nw - side) / 2);
    const sy = Math.max(0, (nh - side) / 2);
    const canvas = document.createElement('canvas');
    canvas.width = size;
    canvas.height = size;
    const ctx = canvas.getContext('2d');
    ctx.drawImage(imageEl, sx, sy, side, side, 0, 0, size, size);
    const webp = canvas.toDataURL('image/webp', 0.85);
    if (webp && webp.startsWith('data:image/webp;base64,') && webp.length <= MAX_AVATAR_DATA_BYTES) {{
      return webp;
    }}
    const png = canvas.toDataURL('image/png');
    if (png && png.startsWith('data:image/png;base64,') && png.length <= MAX_AVATAR_DATA_BYTES) {{
      return png;
    }}
    return null;
  }}

  function captureAvatarDataUrl(img, cb) {{
    const src = img.src;
    if (!src) return cb(null);

    try {{
      const direct = drawToDataUrl(img);
      if (direct) return cb(direct);
    }} catch (_) {{}}

    if (src.startsWith('blob:')) {{
      fetch(src)
        .then((r) => r.blob())
        .then((blob) => new Promise((resolve, reject) => {{
          const reader = new FileReader();
          reader.onload = () => resolve(typeof reader.result === 'string' ? reader.result : null);
          reader.onerror = reject;
          reader.readAsDataURL(blob);
        }}))
        .then((dataUrl) => {{
          if (!dataUrl) return cb(null);
          const fresh = new Image();
          fresh.onload = () => {{
            try {{
              const compressed = drawToDataUrl(fresh);
              if (compressed) return cb(compressed);
            }} catch (_) {{}}
            if (/^data:image\/(png|jpeg|webp);base64,/i.test(dataUrl) && dataUrl.length <= MAX_AVATAR_DATA_BYTES) {{
              return cb(dataUrl);
            }}
            cb(null);
          }};
          fresh.onerror = () => cb(null);
          fresh.src = dataUrl;
        }})
        .catch(() => cb(null));
      return;
    }}

    if (src.startsWith('https://')) {{
      const corsImg = new Image();
      corsImg.crossOrigin = 'anonymous';
      corsImg.onload = () => {{
        try {{
          const compressed = drawToDataUrl(corsImg);
          if (compressed) return cb(compressed);
        }} catch (_) {{}}
        cb(isWhatsAppInternalUrl(src) ? src : null);
      }};
      corsImg.onerror = () => cb(isWhatsAppInternalUrl(src) ? src : null);
      corsImg.src = src;
      return;
    }}

    if (/^data:image\/(png|jpeg|webp);base64,/i.test(src) && src.length <= MAX_AVATAR_DATA_BYTES) {{
      return cb(src);
    }}
    cb(null);
  }}

  function extractProfile() {{
    try {{
      const img = findOwnProfileImage();
      if (img && img.src && img.src !== lastProfileSrc && !captureInFlight) {{
        if (!img.complete || img.naturalWidth === 0) {{
          if (!img.dataset.wnAvatarHooked) {{
            img.dataset.wnAvatarHooked = '1';
            img.addEventListener('load', () => extractProfile(), {{ once: true }});
          }}
        }} else {{
          const srcSnapshot = img.src;
          captureInFlight = true;
          captureAvatarDataUrl(img, (finalAvatar) => {{
            captureInFlight = false;
            if (finalAvatar) {{
              lastProfileSrc = srcSnapshot;
              if (finalAvatar !== lastReportedAvatar) {{
                lastReportedAvatar = finalAvatar;
                invokeTauri('guest_report_profile', {{ accountId: ACCOUNT_ID, avatarUrl: finalAvatar, name: null }});
              }}
              if (lastReportedAvatar && lastProfileName) cleanupObservers();
            }}
          }});
        }}
      }}
      const pushname = window.localStorage.getItem('pushname');
      let name = (pushname && pushname.trim() && !pushname.toLowerCase().includes('meta ai')) ? pushname.trim() : null;
      if (!name) {{
        const wid = window.localStorage.getItem('last-wid-md');
        const m = wid && wid.match(/^(\d+)@/);
        if (m) name = '+' + m[1];
      }}
      if (name && name !== lastProfileName) {{
        lastProfileName = name;
        invokeTauri('guest_report_profile', {{ accountId: ACCOUNT_ID, avatarUrl: null, name }});
      }}
    }} catch (_) {{}}
    if (lastReportedAvatar && lastProfileName) cleanupObservers();
  }}

  function cleanupObservers() {{
    if (observer) {{ observer.disconnect(); observer = null; }}
    if (intervalId) {{ clearInterval(intervalId); intervalId = null; }}
  }}

  function startProfileWatchers() {{
    if (observer || intervalId) return;
    extractProfile();
    let timer = null;
    observer = new MutationObserver(() => {{
      if (!isTabActive) return;
      if (timer) return;
      timer = setTimeout(() => {{ timer = null; extractProfile(); }}, 1500);
    }});
    const target = document.querySelector('#app') || document.body || document.documentElement;
    if (target) observer.observe(target, {{ childList: true, subtree: true, attributes: true, attributeFilter: ['src'] }});
    intervalId = setInterval(() => {{
      if (!isTabActive) return;
      extractProfile();
      // Only count attempts after the logged-in chat list mounts so QR screen never times out.
      if (document.querySelector('#pane-side')) {{
        postLoginAttempts++;
        if (postLoginAttempts >= MAX_POST_LOGIN_ATTEMPTS) cleanupObservers();
      }}
    }}, 5000);
  }}

  window.addEventListener('DOMContentLoaded', () => {{
    applyThemeToGuest(isDarkMode);
    startProfileWatchers();
  }});
  window.addEventListener('load', () => {{
    startProfileWatchers();
    extractProfile();
  }});

  function handleExternalLink(event) {{
    const anchor = event.target && event.target.closest ? event.target.closest('a') : null;
    if (!anchor) return;
    const rawHref = anchor.getAttribute('href') || anchor.href;
    if (!rawHref || rawHref.startsWith('javascript:') || rawHref.startsWith('#')) return;
    try {{
      const parsed = new URL(anchor.href);
      const isWa = parsed.hostname === 'web.whatsapp.com'
        || parsed.hostname.endsWith('.whatsapp.com')
        || parsed.hostname === 'whatsapp.net'
        || parsed.hostname.endsWith('.whatsapp.net');
      const isBlob = parsed.protocol === 'blob:' || parsed.protocol === 'data:';
      if (isWa) {{
        // Never send internal WhatsApp Web / *.whatsapp.net helpers to the external browser.
        return;
      }}
      if (!isBlob || anchor.target === '_blank') {{
        event.preventDefault();
        event.stopPropagation();
        invokeTauri('guest_open_external', {{ url: anchor.href }});
      }}
    }} catch (_) {{}}
  }}
  document.addEventListener('click', handleExternalLink, true);
  document.addEventListener('auxclick', (e) => {{ if (e.button === 1) handleExternalLink(e); }}, true);
  try {{
    const origOpen = window.open;
    window.open = function(url, target, features) {{
      if (typeof url === 'string' && url && !url.startsWith('about:blank') && !url.startsWith('javascript:')) {{
        if (isWhatsAppInternalUrl(url)) return null;
        invokeTauri('guest_open_external', {{ url }});
        return null;
      }}
      return origOpen ? origOpen.call(window, url, target, features) : null;
    }};
  }} catch (_) {{}}
}})();"#
    )
}
