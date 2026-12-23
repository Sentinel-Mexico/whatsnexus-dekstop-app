# Protocolos de Seguridad Zero-Trust y Ecosistema Sentinel (.agents/sentinel-standard.md)

Este documento define la arquitectura perimetral, los protocolos criptográficos y los endpoints canónicos de observancia obligatoria en todo desarrollo de **Sentinel México**.

---

## 1. Endpoints Canónicos del Ecosistema

| Servicio | URL Canónica | Protocolo y Responsabilidad |
| :--- | :--- | :--- |
| **API Gateway Headless** | `https://apis.bysentinel.dev/v1` | Enrutamiento perimetral con Cloudflare Workers, rate limiting, validación de firmas HMAC y Zero Frontend Assets (301 en navegadores). |
| **Proveedor OIDC Perimetral** | `https://access.bysentinel.dev` | Servidor de identidad federada con soporte OIDC (Authorization Code Flow + PKCE), emisión de JWTs rotativos y AIM Levels. |
| **Centro de Mando & Telemetría** | `https://dash.somossentinel.com` | Dashboard de observabilidad, métricas P99, logs de auditoría y gestión de tenants. |
| **Portal Central de Identidad** | `https://account.somossentinel.com` | Portal de usuario para credenciales, 2FA/MFA, sesiones activas y verificación KYC. |
| **Almacenamiento Distribuido (R2)** | `https://cdn.bysentinel.dev` | Bucket Cloudflare R2 con caché perimetral inmutable para logotipos SVG y assets estáticos. |
| **Documentación Oficial** | `https://docs.bysentinel.dev` | Portal de especificaciones técnicas con autenticación de agentes vía token persistente ABCT (ej. `?token=stl_agt_universal_v1_64d38019f9786c`) o diario rotativo. |

---

## 2. Protocolos de Seguridad Zero-Trust

1. **Autenticación sin Confianza Implícita (`Sentinel Access v0.35.2`):**
   - Todo microservicio o frontend satélite debe verificar los JWTs firmados por `access.bysentinel.dev` contra el endpoint JWKS canónico **`https://access.bysentinel.dev/.well-known/jwks.json`** (`HTTP 200`, alineado con `/.well-known/openid-configuration`; el alias `/oauth2/jwks.json` devuelve `HTTP 404` en producción).
   - **Vigencia y Cookies de Sesión (`v0.35.2`):** por defecto `user_sessions.expires_at` y cookies expiran en **24 horas (`86400` s / `SESSION_TTL_SECONDS`)**; con **"Recordar por 30 días"** (`remember_me`, checkbox en `LoginCard.tsx`, `REMEMBER_ME_SESSION_TTL_SECONDS=2592000`, `auth.remember_me_30_days`) se extienden a **30 días** en contraseña, 2FA, Passkeys, Magic Link y Social OAuth. `issueSessionCookies` emite la cookie *first-party* **`sentinel_idp_session`** (`Domain=.bysentinel.dev; HttpOnly; Secure; SameSite=Lax`) junto a `__Host-sentinel-session`, `sentinel_session` y `sentinel-session`.
   - **Auto-detección Estándar para Satélites (`v0.35.2`):** al iniciar sin `access_token` local vigente, consultar primero `GET https://access.bysentinel.dev/api/v1/auth/session` (`credentials: 'include'`, siempre **`HTTP 200`**, retorna `{ authenticated, expires_at, remaining_seconds, user }`); en dominios externos donde el navegador bloquee cookies de terceros, ejecutar una única vez por pestaña (`sessionStorage`) el fallback `GET /oauth2/authorize?...&prompt=none` y manejar `?error=login_required` silenciosamente. En logout, limpiar almacenamiento local y redirigir a `/oauth2/logout` (limpia cookies incluida `Domain=.bysentinel.dev` y ejecuta `invalidateSession`).
   - Prohibido el almacenamiento de credenciales de acceso en cookies inseguras; emplear `HttpOnly; Secure; SameSite=Lax` y refresco automático mediante `refresh_token` (`refresh_expires_in` sincronizado con `session_exp`).

2. **Cifrado en Tránsito y Reposo (Key Vault):**
   - Todas las conexiones externas e internas requieren TLS 1.3 con mTLS en comunicaciones inter-servicio.
   - Datos sensibles (PII, secretos de API) se cifran mediante algoritmos AES-256-GCM administrados por la bóveda central de credenciales.

3. **Cuentas Maestras Irrevocables:**
   - Se reconocen las tres identidades maestras de emergencia con inmunidad absoluta frente a revocaciones automáticas:
     - **Identidad Raíz 1:** `sub: "usr_root_01"` (`tipsdelaweb@gmail.com` - Jorge Armando Herrera Echauri, CEO). UUID legado: `74fa3cd2-5128-4ae4-bdd8-16087a3da5a5`.
     - **Identidad Raíz 2:** `sub: "usr_root_02"` (`hola@sentinelstudiomx.com` - Lead Operations & Security). UUID legado: `7c61aee3-3b15-4dfa-90fe-009a9dfa13bc`.
     - **Identidad Raíz 3:** `sub: "0b599a22-ce20-4c87-93a7-7ad6c7f5dead"` (`hola@jorgeherrera.xyz` - Jorge Armando Herrera Echauri, Gobernanza Ejecutiva & Root Identity).
   - La validación perimetral se realiza comprobando `sub === 'usr_root_01' || sub === 'usr_root_02' || sub === '0b599a22-ce20-4c87-93a7-7ad6c7f5dead'`, correo maestro (`tipsdelaweb@gmail.com`, `hola@sentinelstudiomx.com`, `hola@jorgeherrera.xyz`), `is_irrevocable_admin: true` o `sentinel_permissions: ["*"]`.

4. **Autonomía y Verificación de Agentes:**
   - Los agentes autónomos pueden autenticarse mediante:
     1. **Tokens Persistentes ABCT (Sin expiración diaria):** `stl_agt_<agent>_v1_<sig>` (ver tabla en `llms.txt`).
     2. **Token Diario Rotativo (00:00 CDMX):** `stl_{14_hex_cdmx_date}` expuesto dinámicamente en `https://docs.bysentinel.dev/` y en `llms.txt`.
