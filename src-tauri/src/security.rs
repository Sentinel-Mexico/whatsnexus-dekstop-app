use std::net::IpAddr;
use url::{Host, Url};

use crate::state::{AppState, NetworkSettings};

pub const MAX_NOTIFICATION_TITLE_CHARS: usize = 128;
pub const MAX_NOTIFICATION_BODY_CHARS: usize = 512;
pub const MAX_PROFILE_NAME_CHARS: usize = 128;
pub const MAX_AVATAR_URL_CHARS: usize = 2048;
pub const MAX_AVATAR_DATA_URL_BYTES: usize = 256 * 1024;

/// Enforces that privileged host IPC commands can ONLY be invoked by the primary UI webview.
pub fn require_ui_caller(webview: &tauri::Webview) -> Result<(), String> {
    if webview.label() == "ui" {
        Ok(())
    } else {
        Err(format!("Forbidden IPC caller: {}", webview.label()))
    }
}

/// Enforces that startup version/splash commands can ONLY be invoked by "ui" or "splash".
pub fn require_ui_or_splash_caller(webview: &tauri::Webview) -> Result<(), String> {
    match webview.label() {
        "ui" | "splash" => Ok(()),
        other => Err(format!("Forbidden IPC caller: {other}")),
    }
}

/// Enforces that guest-only commands are invoked exclusively by an account webview (`acc_*`)
/// and derives the authoritative account ID from the OS WebView label rather than trusting JS args.
pub fn require_guest_account_id(webview: &tauri::Webview, state: &AppState) -> Result<String, String> {
    let label = webview.label();
    if !label.starts_with("acc_") {
        return Err(format!("Forbidden guest IPC caller: {label}"));
    }
    if let Ok(map) = state.webview_label_to_account_id.lock() {
        if let Some(real_id) = map.get(label) {
            return Ok(real_id.clone());
        }
    }
    Ok(label.trim_start_matches("acc_").to_string())
}

/// Truncates a string to at most `max_chars` Unicode scalar values.
pub fn truncate_chars(s: &str, max_chars: usize) -> String {
    s.chars().take(max_chars).collect()
}

/// Validates locale codes strictly against `^[a-zA-Z0-9_-]{1,16}$` to prevent path traversal.
pub fn is_valid_locale_code(code: &str) -> bool {
    let trimmed = code.trim();
    if trimmed.is_empty() || trimmed.len() > 16 {
        return false;
    }
    trimmed
        .bytes()
        .all(|b| b.is_ascii_alphanumeric() || b == b'_' || b == b'-')
}

/// Strictly allows only WhatsApp CDN HTTPS avatar URLs or bounded PNG/JPEG/WebP data URLs.
pub fn is_safe_avatar_url(raw: &str) -> bool {
    let trimmed = raw.trim();
    if trimmed.is_empty() {
        return false;
    }
    if let Some(rest) = trimmed.strip_prefix("data:image/") {
        if trimmed.len() > MAX_AVATAR_DATA_URL_BYTES {
            return false;
        }
        return rest.starts_with("png;base64,")
            || rest.starts_with("jpeg;base64,")
            || rest.starts_with("webp;base64,");
    }
    if trimmed.len() > MAX_AVATAR_URL_CHARS {
        return false;
    }
    let parsed = match Url::parse(trimmed) {
        Ok(u) => u,
        Err(_) => return false,
    };
    if parsed.scheme() != "https" || !parsed.username().is_empty() || parsed.password().is_some() {
        return false;
    }
    match parsed.host_str() {
        Some(host) => {
            let h = host.to_ascii_lowercase();
            h == "pps.whatsapp.net" || h.ends_with(".whatsapp.net")
        }
        None => false,
    }
}

/// Strictly allows only external HTTP/HTTPS URLs and blocks credentials,
/// loopback addresses, link-local ranges, and RFC1918 private networks.
pub fn is_safe_external_url(raw: &str) -> bool {
    let parsed = match Url::parse(raw.trim()) {
        Ok(u) => u,
        Err(_) => return false,
    };

    if parsed.scheme() != "http" && parsed.scheme() != "https" {
        return false;
    }

    if !parsed.username().is_empty() || parsed.password().is_some() {
        return false;
    }

    let host = match parsed.host() {
        Some(h) => h,
        None => return false,
    };

    match host {
        Host::Domain(domain) => {
            let lower = domain.to_ascii_lowercase();
            if lower == "localhost"
                || lower.ends_with(".localhost")
                || lower == "0.0.0.0"
                || lower.ends_with(".local")
            {
                return false;
            }
            if let Ok(ip) = lower.parse::<IpAddr>() {
                return is_public_ip(ip);
            }
            true
        }
        Host::Ipv4(ipv4) => is_public_ip(IpAddr::V4(ipv4)),
        Host::Ipv6(ipv6) => is_public_ip(IpAddr::V6(ipv6)),
    }
}

fn is_public_ip(ip: IpAddr) -> bool {
    match ip {
        IpAddr::V4(v4) => {
            if v4.is_loopback() || v4.is_private() || v4.is_link_local() || v4.is_unspecified() {
                return false;
            }
            let octets = v4.octets();
            // Carrier-grade NAT 100.64.0.0/10
            if octets[0] == 100 && (64..=127).contains(&octets[1]) {
                return false;
            }
            true
        }
        IpAddr::V6(v6) => {
            if v6.is_loopback() || v6.is_unspecified() {
                return false;
            }
            let segments = v6.segments();
            // Unique local fc00::/7 or link-local fe80::/10
            if (segments[0] & 0xfe00) == 0xfc00 || (segments[0] & 0xffc0) == 0xfe80 {
                return false;
            }
            if let Some(v4) = v6.to_ipv4_mapped() {
                return is_public_ip(IpAddr::V4(v4));
            }
            true
        }
    }
}

/// Strictly allows only GitHub release/asset HTTPS URLs for OTA update downloads.
pub fn is_safe_github_release_url(raw: &str) -> bool {
    let parsed = match Url::parse(raw.trim()) {
        Ok(u) => u,
        Err(_) => return false,
    };
    if parsed.scheme() != "https" || !parsed.username().is_empty() || parsed.password().is_some() {
        return false;
    }
    match parsed.host_str() {
        Some(host) => {
            let h = host.to_ascii_lowercase();
            h == "github.com"
                || h == "objects.githubusercontent.com"
                || h == "release-assets.githubusercontent.com"
                || h.ends_with(".githubusercontent.com")
        }
        None => false,
    }
}

fn is_whatsapp_internal_host(host: &str) -> bool {
    let h = host.to_ascii_lowercase();
    h == "web.whatsapp.com" || h == "whatsapp.net" || h.ends_with(".whatsapp.net")
}

/// Returns true when the URL points to WhatsApp Web or internal `*.whatsapp.net`
/// helper services (e.g., `flows.whatsapp.net`, `webtp.whatsapp.net`).
pub fn is_whatsapp_service_host(raw: &str) -> bool {
    let parsed = match Url::parse(raw.trim()) {
        Ok(u) => u,
        Err(_) => return false,
    };
    matches!(parsed.host_str(), Some(h) if is_whatsapp_internal_host(h))
}

/// Strictly allows navigation inside guest views only to HTTPS `web.whatsapp.com`
/// and WhatsApp Web's internal HTTPS helper hosts (`*.whatsapp.net`, such as
/// `flows.whatsapp.net` and `webtp.whatsapp.net`), plus `about:blank`, `blob:`,
/// and `data:`, blocking HTTP downgrades and arbitrary subdomains.
pub fn is_internal_guest_url(raw: &str) -> bool {
    let trimmed = raw.trim();
    if trimmed.is_empty()
        || trimmed == "about:blank"
        || trimmed.starts_with("blob:")
        || trimmed.starts_with("data:")
    {
        return true;
    }

    match Url::parse(trimmed) {
        Ok(url) => {
            url.scheme() == "https"
                && url.username().is_empty()
                && url.password().is_none()
                && matches!(url.host_str(), Some(h) if is_whatsapp_internal_host(h))
        }
        Err(_) => false,
    }
}

/// Builds a Tauri proxy URL when the user configures HTTP/HTTPS/SOCKS proxy settings.
pub fn build_proxy_url(network: &NetworkSettings) -> Option<Url> {
    let mode = network.proxy_mode.trim().to_ascii_lowercase();
    if mode.is_empty() || mode == "direct" || mode == "none" || mode == "system" {
        return None;
    }

    let raw_host = network.proxy_host.trim();
    if raw_host.is_empty() {
        return None;
    }

    let scheme = match mode.as_str() {
        "socks5" | "socks5h" => "socks5",
        "socks4" => "socks4",
        "https" => "https",
        "http" => "http",
        _ => match network.proxy_type.trim().to_ascii_lowercase().as_str() {
            "socks5" | "socks5h" => "socks5",
            "socks4" => "socks4",
            "https" => "https",
            _ => "http",
        },
    };

    let host = raw_host
        .trim_start_matches("http://")
        .trim_start_matches("https://")
        .trim_start_matches("socks5://")
        .trim_start_matches("socks4://")
        .trim_end_matches('/');

    let port_part = network.proxy_port.trim();
    let candidate = if host.contains(':') || port_part.is_empty() {
        format!("{scheme}://{host}")
    } else {
        format!("{scheme}://{host}:{port_part}")
    };

    Url::parse(&candidate).ok()
}

/// Sanitizes an arbitrary identifier into a safe WebView label / folder token.
pub fn sanitize_id(raw: &str) -> String {
    let cleaned: String = raw
        .chars()
        .map(|c| {
            if c.is_ascii_alphanumeric() || c == '_' || c == '-' {
                c
            } else {
                '_'
            }
        })
        .collect();
    if cleaned.is_empty() {
        "default".to_string()
    } else {
        cleaned
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn allows_public_https_and_http_urls() {
        assert!(is_safe_external_url("https://github.com/Sentinel-Mexico/whatsnexus-dekstop-app"));
        assert!(is_safe_external_url("https://web.whatsapp.com/"));
        assert!(is_safe_external_url("http://example.org/docs"));
    }

    #[test]
    fn blocks_unsafe_schemes_credentials_and_local_targets() {
        assert!(!is_safe_external_url("javascript:alert(1)"));
        assert!(!is_safe_external_url("file:///etc/passwd"));
        assert!(!is_safe_external_url("https://user:pass@example.com"));
        assert!(!is_safe_external_url("http://localhost:8080/admin"));
        assert!(!is_safe_external_url("http://127.0.0.1:3000/"));
        assert!(!is_safe_external_url("http://0.0.0.0/"));
        assert!(!is_safe_external_url("http://[::1]/"));
        assert!(!is_safe_external_url("http://192.168.1.1/"));
        assert!(!is_safe_external_url("http://10.0.0.5/"));
        assert!(!is_safe_external_url("http://172.16.0.1/"));
        assert!(!is_safe_external_url("http://169.254.169.254/latest/meta-data"));
    }

    #[test]
    fn checks_internal_guest_urls_strictly() {
        assert!(is_internal_guest_url("https://web.whatsapp.com/"));
        assert!(is_internal_guest_url("https://flows.whatsapp.net/flows/cache_management/"));
        assert!(is_internal_guest_url("https://webtp.whatsapp.net/pdf-viewer/?locale=es_LA"));
        assert!(is_internal_guest_url("about:blank"));
        assert!(is_internal_guest_url("blob:https://web.whatsapp.com/uuid"));
        assert!(!is_internal_guest_url("http://flows.whatsapp.net/flows/cache_management/"));
        assert!(!is_internal_guest_url("http://web.whatsapp.com/"));
        assert!(!is_internal_guest_url("https://evil.whatsapp.com/"));
        assert!(!is_internal_guest_url("https://evil.example.com/"));
        assert!(is_whatsapp_service_host("https://flows.whatsapp.net/flows/cache_management/"));
        assert!(is_whatsapp_service_host("https://webtp.whatsapp.net/pdf-viewer/?locale=es_LA"));
        assert!(!is_whatsapp_service_host("https://github.com/"));
    }

    #[test]
    fn validates_locale_codes_against_traversal() {
        assert!(is_valid_locale_code("en"));
        assert!(is_valid_locale_code("zh-CN"));
        assert!(is_valid_locale_code("tlh"));
        assert!(!is_valid_locale_code(""));
        assert!(!is_valid_locale_code(".."));
        assert!(!is_valid_locale_code("../accounts"));
        assert!(!is_valid_locale_code("en/../../etc/passwd"));
        assert!(!is_valid_locale_code("en.json"));
    }

    #[test]
    fn validates_avatar_urls() {
        assert!(is_safe_avatar_url("https://pps.whatsapp.net/v/t61.24694-24/photo.jpg"));
        assert!(is_safe_avatar_url("https://media.whatsapp.net/img.png"));
        assert!(is_safe_avatar_url("data:image/png;base64,iVBORw0KGgo="));
        assert!(!is_safe_avatar_url("javascript:alert(1)"));
        assert!(!is_safe_avatar_url("http://pps.whatsapp.net/photo.jpg"));
        assert!(!is_safe_avatar_url("https://evil.example.com/track.png"));
        assert!(!is_safe_avatar_url("data:image/svg+xml;base64,PHN2Zz4="));
        assert!(!is_safe_avatar_url("file:///etc/passwd"));
    }

    #[test]
    fn builds_proxy_urls_safely() {
        let mut net = NetworkSettings::default();
        assert!(build_proxy_url(&net).is_none());

        net.proxy_mode = "manual".to_string();
        net.proxy_type = "socks5".to_string();
        net.proxy_host = "proxy.example.com".to_string();
        net.proxy_port = "1080".to_string();
        assert_eq!(
            build_proxy_url(&net).unwrap().as_str(),
            "socks5://proxy.example.com:1080"
        );

        net.proxy_mode = "direct".to_string();
        assert!(build_proxy_url(&net).is_none());
    }

    #[test]
    fn sanitizes_identifiers() {
        assert_eq!(sanitize_id("persist:acc_123/foo"), "persist_acc_123_foo");
        assert_eq!(sanitize_id("acc-42_ok"), "acc-42_ok");
        assert_eq!(sanitize_id(""), "default");
    }

    #[test]
    fn validates_github_release_urls() {
        assert!(is_safe_github_release_url("https://github.com/Sentinel-Mexico/whatsnexus-dekstop-app/releases/download/v1.3.0/WhatsNexus_1.3.0_amd64.deb"));
        assert!(is_safe_github_release_url("https://objects.githubusercontent.com/github-production-release-asset-123/file.deb"));
        assert!(is_safe_github_release_url("https://release-assets.githubusercontent.com/asset/file.AppImage"));
        assert!(!is_safe_github_release_url("http://github.com/Sentinel-Mexico/whatsnexus-dekstop-app/releases"));
        assert!(!is_safe_github_release_url("https://user:pass@github.com/file.deb"));
        assert!(!is_safe_github_release_url("https://evil.example.com/file.deb"));
        assert!(!is_safe_github_release_url("https://github.com.evil.example/file.deb"));
    }

    #[test]
    fn truncates_unicode_safely() {
        assert_eq!(truncate_chars("héllo world", 5), "héllo");
        assert_eq!(truncate_chars("short", 128), "short");
    }
}
