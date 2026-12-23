use std::net::IpAddr;
use url::{Host, Url};

use crate::state::NetworkSettings;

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

/// Allows navigation inside WhatsApp Web guest views without hijacking to external browser.
pub fn is_internal_guest_url(raw: &str) -> bool {
    let trimmed = raw.trim();
    if trimmed.is_empty()
        || trimmed.starts_with("about:")
        || trimmed.starts_with("blob:")
        || trimmed.starts_with("data:")
    {
        return true;
    }

    match Url::parse(trimmed) {
        Ok(url) => match url.host_str() {
            Some(host) => {
                let h = host.to_ascii_lowercase();
                h == "web.whatsapp.com" || h.ends_with(".whatsapp.com")
            }
            None => false,
        },
        Err(_) => false,
    }
}

/// Builds a Tauri proxy URL when the user configures HTTP/HTTPS/SOCKS5 proxy settings.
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
        "manual" => match network.proxy_type.trim().to_ascii_lowercase().as_str() {
            "socks5" | "socks5h" => "socks5",
            "socks4" => "socks4",
            "https" => "https",
            _ => "http",
        },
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
        assert!(is_safe_external_url("https://github.com/Sentinel-Mexico/WhatsNexus-Dekstop"));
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
    fn checks_internal_guest_urls() {
        assert!(is_internal_guest_url("https://web.whatsapp.com/"));
        assert!(is_internal_guest_url("about:blank"));
        assert!(is_internal_guest_url("blob:https://web.whatsapp.com/uuid"));
        assert!(!is_internal_guest_url("https://evil.example.com/"));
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
}
