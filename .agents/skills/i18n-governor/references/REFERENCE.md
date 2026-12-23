# Universal i18n & Localization Governor (v2.0.0) — Technical Reference

## 1. Official 51-Language Catalog (`assets/languages-51.json`)

| Code | Language (ES / EN) | Native Name | Code | Language (ES / EN) | Native Name |
| :--- | :--- | :--- | :--- | :--- | :--- |
| `es` | Español / Spanish | Español | `he` | Hebreo / Hebrew | עברית |
| `en` | Inglés / English | English | `hu` | Húngaro / Hungarian | Magyar |
| `pt` | Portugués / Portuguese | Português | `ro` | Rumano / Romanian | Română |
| `fr` | Francés / French | Français | `uk` | Ucraniano / Ukrainian | Українська |
| `de` | Alemán / German | Deutsch | `bg` | Búlgaro / Bulgarian | Български |
| `it` | Italiano / Italian | Italiano | `hr` | Croata / Croatian | Hrvatski |
| `zh-CN` | Chino Simplificado / Chinese (S) | 简体中文 | `sk` | Eslovaco / Slovak | Slovenčina |
| `zh-TW` | Chino Tradicional / Chinese (T) | 繁體中文 | `sl` | Esloveno / Slovenian | Slovenščina |
| `ja` | Japonés / Japanese | 日本語 | `sr` | Serbio / Serbian | Српски |
| `ko` | Coreano / Korean | 한국어 | `ca` | Catalán / Catalan | Català |
| `ru` | Ruso / Russian | Русский | `eu` | Euskera / Basque | Euskara |
| `ar` | Árabe / Arabic | العربية | `gl` | Gallego / Galician | Galego |
| `hi` | Hindi / Hindi | हिन्दी | `et` | Estonio / Estonian | Eesti |
| `nl` | Neerlandés / Dutch | Nederlands | `lv` | Letón / Latvian | Latviešu |
| `pl` | Polaco / Polish | Polski | `lt` | Lituano / Lithuanian | Lietuvių |
| `tr` | Turco / Turkish | Türkçe | `tl` | Filipino / Filipino | Filipino |
| `vi` | Vietnamita / Vietnamese | Tiếng Việt | `sw` | Suajili / Swahili | Kiswahili |
| `th` | Tailandés / Thai | ไทย | `bn` | Bengalí / Bengali | বাংলা |
| `id` | Indonesio / Indonesian | Bahasa Indonesia | `ta` | Tamil / Tamil | தமிழ் |
| `ms` | Malayo / Malay | Bahasa Melayu | `te` | Telugu / Telugu | తెలుగు |
| `sv` | Sueco / Swedish | Svenska | `mr` | Maratí / Marathi | मराठी |
| `no` | Noruego / Norwegian | Norsk bokmål | `gu` | Guyaratí / Gujarati | ગુજરાતી |
| `da` | Danés / Danish | Dansk | `pa` | Panyabí / Punjabi | ਪੰਜਾਬੀ |
| `fi` | Finés / Finnish | Suomi | `ur` | Urdu / Urdu | اردو |
| `cs` | Checo / Czech | Čeština | `fa` | Persa / Persian | فارسی |
| `el` | Griego / Greek | Ελληνικά | | | |

---

## 2. Canonical `/locale/` Architecture & Workspace Isolation
- **Single-Environment Repository:** All translation dictionaries reside in `/locale/<lang>.json` at the root of the repository.
- **Monorepo / Multi-Workspace Repository:** Each environment (`frontend/locale/`, `backend/locale/`, `api/locale/`, `mobile/locale/`) maintains its own isolated `/locale/` directory.
- **Automatic Consolidation (`--normalize-dirs`):** Any legacy folders (`locales/`, `i18n/`, `messages/`, `lang/`, `translations/`) are automatically merged into the corresponding canonical `/locale/` directory and cleaned up.

---

## 3. Anti-Fallback & Universal Exception Whitelist
`i18n_manager.py --audit` flags any key where the target translation is identical to the primary reference language string, except for universal tokens in the whitelist:
- **Protocols & Formats:** `HTTP`, `HTTPS`, `API`, `REST`, `GraphQL`, `WebRTC`, `JSON`, `YAML`, `TOML`, `XML`, `CSV`, `PDF`, `HTML`, `CSS`, `SQL`, `JWT`, `OAuth`, `OAuth2`, `SSH`, `SSL`, `TLS`, `TCP`, `UDP`, `IP`, `URL`, `URI`, `DNS`, `UUID`, `ID`.
- **Registered Brands:** `GitHub`, `GitLab`, `Docker`, `Kubernetes`, `Linux`, `Windows`, `macOS`, `Android`, `iOS`, `Electron`, `React`, `Next.js`, `Vue`, `Python`, `TypeScript`, `JavaScript`, `Rust`, `Go`, `Sentinel Mexico`, `MIT`.
