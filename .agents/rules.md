# Directivas de Diseño, Código y Gobernanza de Agentes (.agents/rules.md)

Este documento contiene las reglas de observancia estricta e inmutable para cualquier agente autónomo o ingeniero que opere en este repositorio del ecosistema **Sentinel México**.

> **Precedencia (Capa 1 → Capa 2):** La **Capa 1** proviene del Cluster oficial (`v2.20.0`, universal y agnóstico: `/locale/`, `/styles/` en 7 subcarpetas, fluidez 60fps, `.agent/`). La **Capa 2** aplica las reglas corporativas de Sentinel México descritas abajo cuando el proyecto pertenece al ecosistema Sentinel.

---

## 1. Directivas de Diseño y Tokens Institucionales

1. **Tokens Multimarca Obligatorios:**
   - Prohibido el uso de colores hexadecimales arbitrarios o paletas genéricas de Tailwind (como `slate`, `zinc` o `coolGray` fríos).
   - Utilizar exclusivamente las variables CSS de marca inyectadas por el sistema multimarca (`var(--brand-primary)`, `var(--brand-secondary)`, `var(--brand-surface)`).
   - En Sentinel México Core: Light Canvas es `#F8F7EE` / `#FAF8F5`, acento diurno `#2E2014` (Burnt Coffee). En Dark/Noir Canvas: `#0C0C0D` / `#120D08` con acento dorado `#AE9744`.

2. **Geometría y Superficies:**
   - Radios de curvatura estandarizados: `rounded-2xl` a `rounded-3xl` para tarjetas y modales.
   - Botones principales y badges con microinteracciones de escala (`active:scale-95` o `hover:scale-105`).
   - Badges de estado con texto en una sola línea mediante `whitespace-nowrap shrink-0`.

3. **Estándar Material Design 3 y Animaciones Fluidas:**
   - Todo **Dashboard**, **Aplicación Móvil (Expo)** y **Aplicación de Escritorio** debe seguir la estética de **Material Design 3** (`https://m3.material.io/`): superficies tonales, state layers (`8%` hover / `12%` pressed), touch targets `>= 44px` (`48dp` en móvil) y formas M3.
   - Todas las transiciones deben usar las curvas de **Animaciones & Microinteracciones** (propiedades GPU `transform`/`opacity` únicamente, sin parpadeos, glitches ni apariciones espontáneas).

4. **Invarianza Estructural de Layouts:**
   - Header siempre fijo o pegajoso (`fixed top-0` o `sticky top-0`) sin saltos de scroll.
   - Prohibido introducir `overflow-x: hidden` en ancestros (`html`, `body` o wrappers) que atrapen o rompan posicionamiento `sticky`/`fixed`.

5. **Página 404 Obligatoria y Resiliencia:**
   - Todo proyecto Web o Dashboard debe incluir una página `404` dedicada configurada como captura/redirección global (`path="*"` en router y `ErrorDocument 404` en hosting) ante cualquier ruta inexistente en el dominio o subdominio.
   - Envolver vistas y widgets críticos en React Error Boundaries para evitar pantallas en blanco ante excepciones.

6. **Conversión Obligatoria de Imágenes a WebP (`.webp`), Videos a WebM (`.webm`) y Estructura `/uploads`:**
   - **Imágenes a WebP:** Convertir automáticamente a `.webp` todas las imágenes rasterizadas locales (`.jpg`, `.jpeg`, `.png`, `.gif`, `.bmp`, `.tiff`) alojadas físicamente en el servidor del proyecto, tanto las existentes en el repositorio/build como las que se suban posteriormente en runtime.
   - **Videos a WebM (`ffmpeg`):** Convertir automáticamente a `.webm` (códec `libvpx-vp9` CRF 34 + audio `libopus` 64k para máximo ahorro de espacio) todos los videos locales (`.mp4`, `.mov`, `.avi`, `.mkv`, `.m4v`, `.flv`, `.wmv`) alojados físicamente en el servidor o subidos en runtime.
   - **Estructura `/uploads` en Servidor:** Todo archivo subido por usuarios al servidor propio del proyecto debe guardarse en `/uploads/` (en la raíz desplegada, excluido de Git) y enrutarse por formato en 4 subcarpetas obligatorias: `/uploads/img/` (imágenes ya convertidas a `.webp`), `/uploads/video/` (videos ya convertidos a `.webm`), `/uploads/audio/` (audios) y `/uploads/files/` (documentos y otros archivos).
   - **Alcance estricto:** Aplica **únicamente** a archivos almacenados físicamente en el servidor/dominio del proyecto. **Nunca** debe afectar, interceptar ni re-procesar imágenes o videos servidos desde CDN (`cdn.bysentinel.dev`), URLs externas o terceros.
   - **Excepciones técnicas:** Vectores `.svg` e íconos obligatorios de navegador/OS (`favicon.ico`, `apple-touch-icon.png`, `icon.png`, `icon.ico`, `icon.icns`, `adaptive-icon.png`, `splash-icon.png`).

7. **Prohibición de Dropdowns (`<select>`) y Scrollbars Nativos del Sistema:**
   - **Dropdowns Estilizados Obligatorios:** Queda **estrictamente prohibido** utilizar el elemento nativo `<select>` del navegador o del sistema operativo. Todo selector desplegable (incluyendo el selector de 51 idiomas con bandera dinámica por geolocalización IP) debe implementar el componente estilizado oficial (`SelectCombobox` / `SentinelDropdown`) con superficies tonales, bordes `var(--brand-border)`, radios `rounded-xl`/`rounded-2xl`, soporte Light/Noir y estado activo con `var(--brand-primary)`.
   - **Scrollbars Personalizados Obligatorios:** Queda prohibido dejar los scrollbars gruesos por defecto del sistema operativo/navegador. Todos los proyectos Web, Dashboard y Escritorio deben incluir las reglas globales de `/styles/base/variables.css` (`theme-style-governor`) y/o `src/styles/theme.css` (`scrollbar-width: thin`, `scrollbar-color` y `::-webkit-scrollbar` de `6px` con track transparente y thumb redondeado adaptado a modo Claro y Noir).

---

## 2. Reglas de Dependencias y Runners de Producción

1. **Prohibición de `devDependencies` en Producción:**
   - En runners de producción, Docker containers y Cloudflare Pages/Workers, queda estrictamente prohibida la ejecución de utilidades que residan exclusivamente en `devDependencies`.
   - Todas las librerías necesarias para el runtime o la renderización estática en cliente deben estar correctamente clasificadas en `dependencies` o resueltas durante el bundling de Vite/Astro.

2. **Gestión de Paquetes:**
   - Usar `npm` como gestor estándar.
   - Bloquear siempre versiones críticas para evitar desfasajes en CI/CD.

---

## 3. Tipado y Calidad de Código en TypeScript

1. **Tipado Estricto (No `any` arbitrarios):**
   - Todos los componentes, hooks y utilidades deben contar con interfaces explícitas para props y retornos.
   - Prohibido el uso de `any` para silenciar errores de compilación; utilizar `unknown`, discriminación de tipos o interfaces genéricas.

2. **Imports Absolutos y Rutas Canónicas:**
   - Respetar los alias configurados (`@/components`, `@/data`, `@/styles`, `@/lib`).
   - Verificar siempre que los archivos importados existan en el árbol antes de invocar builds.

---

## 4. Gobernanza Lingüística y Soporte i18n

1. **Ground Truth Canónico:**
   - La verdad única de textos reside en los esquemas canónicos (`/locale/es.json` gobernado por `i18n-governor` o constantes equivalentes).
   - Prohibido introducir cadenas de texto hardcodeadas huérfanas en componentes que requieran internacionalización.
2. **Soporte Bidireccional LTR $\leftrightarrow$ RTL:**
   - Al incorporar componentes con soporte multilingüe, soportar las 4 lenguas RTL del ecosistema (`ar`, `he`, `fa`, `ur`) con inversión de alineación tipográfica y espejado de iconos.
