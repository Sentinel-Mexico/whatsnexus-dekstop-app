const assert = require('node:assert/strict');
const { execFileSync } = require('node:child_process');
const fs = require('node:fs');
const path = require('node:path');

const ROOT = path.resolve(__dirname, '..');

function walkFiles(dir, predicate, out = []) {
  if (!fs.existsSync(dir)) return out;
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) {
      walkFiles(full, predicate, out);
    } else if (entry.isFile() && predicate(full)) {
      out.push(full);
    }
  }
  return out;
}

function checkJsSyntax() {
  const jsFiles = [
    ...walkFiles(path.join(ROOT, 'src'), (f) => /\.(js|cjs)$/.test(f) && !f.includes('assets/doom/')),
    ...walkFiles(path.join(ROOT, 'scripts'), (f) => /\.(js|cjs)$/.test(f)),
  ];
  assert.ok(jsFiles.length >= 4, `Expected >=4 JS files, got ${jsFiles.length}`);
  for (const file of jsFiles) {
    execFileSync(process.execPath, ['-c', file], { stdio: 'pipe' });
  }
  console.log(`[PASS] JS syntax OK (${jsFiles.length} files)`);
}

function checkLocales() {
  const localeDir = path.join(ROOT, 'locale');
  assert.ok(fs.existsSync(localeDir), 'Missing /locale/ directory');
  const files = fs.readdirSync(localeDir).filter((f) => f.endsWith('.json')).sort();
  assert.equal(files.length, 55, `Expected 55 locale files, found ${files.length}`);

  const en = JSON.parse(fs.readFileSync(path.join(localeDir, 'en.json'), 'utf8'));
  const enKeys = Object.keys(en);
  assert.ok(enKeys.length > 0, 'en.json is empty');

  const missingReport = [];
  for (const file of files) {
    const data = JSON.parse(fs.readFileSync(path.join(localeDir, file), 'utf8'));
    const missing = enKeys.filter((k) => !(k in data));
    if (missing.length > 0) {
      missingReport.push(`${file}: missing ${missing.length} keys (${missing.slice(0, 3).join(', ')})`);
    }
  }
  assert.equal(missingReport.length, 0, `Locale parity failures:\n${missingReport.join('\n')}`);
  console.log(`[PASS] Locale parity OK (${files.length} files, ${enKeys.length} keys each)`);
}

function checkThemesAndPalettes() {
  const palettesDir = path.join(ROOT, 'styles', 'palettes');
  assert.ok(fs.existsSync(palettesDir), 'Missing styles/palettes/ directory');
  const paletteFiles = fs.readdirSync(palettesDir).filter((f) => f.endsWith('.json')).sort();
  assert.equal(paletteFiles.length, 16, `Expected 16 palette files, found ${paletteFiles.length}`);

  const requiredTokens = ['--bg-primary', '--bg-sidebar', '--text-primary', '--border-color'];
  for (const file of paletteFiles) {
    const theme = JSON.parse(fs.readFileSync(path.join(palettesDir, file), 'utf8'));
    assert.ok(typeof theme.id === 'string' && theme.id.trim(), `${file} missing id`);
    assert.ok(typeof theme.nameKey === 'string', `${file} missing nameKey`);
    assert.ok(typeof theme.category === 'string', `${file} missing category`);
    assert.ok(theme.labels && theme.labels.light && theme.labels.dark, `${file} missing labels`);
    assert.ok(theme.modes && theme.modes.light && theme.modes.dark, `${file} missing modes`);
    for (const token of requiredTokens) {
      assert.equal(typeof theme.modes.light[token], 'string', `${file} light missing ${token}`);
      assert.equal(typeof theme.modes.dark[token], 'string', `${file} dark missing ${token}`);
    }
  }

  const dark = JSON.parse(fs.readFileSync(path.join(ROOT, 'styles', 'themes', 'dark.json'), 'utf8'));
  const light = JSON.parse(fs.readFileSync(path.join(ROOT, 'styles', 'themes', 'light.json'), 'utf8'));
  assert.equal(dark.tokens.surface.background.toLowerCase(), '#151c17', 'WhatsNexus dark bg changed');
  assert.equal(dark.tokens.accent.primary.toLowerCase(), '#4c9e5f', 'WhatsNexus dark primary changed');
  assert.equal(light.tokens.surface.background.toLowerCase(), '#f3f6f4', 'WhatsNexus light bg changed');
  assert.equal(light.tokens.accent.primary.toLowerCase(), '#3f8851', 'WhatsNexus light primary changed');

  const flattenKeys = (obj, prefix = '') =>
    Object.entries(obj).flatMap(([k, v]) =>
      v && typeof v === 'object' ? flattenKeys(v, `${prefix}${k}.`) : [`${prefix}${k}`]
    ).sort();
  assert.deepEqual(flattenKeys(dark.tokens), flattenKeys(light.tokens), 'dark.json / light.json key mismatch');

  console.log(`[PASS] Palettes (${paletteFiles.length}) and WhatsNexus theme tokens OK`);
}

function checkRequiredFiles() {
  const required = [
    'src-tauri/Cargo.toml',
    'src-tauri/build.rs',
    'src-tauri/tauri.conf.json',
    'src-tauri/capabilities/default.json',
    'src-tauri/capabilities/whatsapp-guest.json',
    'src-tauri/src/main.rs',
    'src-tauri/src/lib.rs',
    'src-tauri/src/commands.rs',
    'src-tauri/src/guest_script.rs',
    'src-tauri/src/security.rs',
    'src-tauri/src/state.rs',
    'src-tauri/src/tray.rs',
    'src-tauri/src/updater.rs',
    'src-tauri/src/webviews.rs',
    'src-tauri/linux/whatsnexus.desktop.hbs',
    'src-tauri/linux/postinst.sh',
    'src-tauri/icons/icon.png',
    'src-tauri/icons/icon.ico',
    'src-tauri/icons/icon.icns',
    'src/preload/tauri-bridge.js',
    'scripts/prepare-frontend.mjs',
    'src/windows/splash/splash.html',
    'src/windows/splash/splash.js',
    'src/renderer/index.html',
    'src/renderer/renderer.js',
    'src/renderer/dino-game.js',
    'src/img/icon.png',
    'build/icon.png',
    'src/img/tray-dark.png',
    'src/img/tray-dark-badge.png',
    'src/img/tray-green.png',
    'src/img/tray-green-badge.png',
    'src/img/tray-light.png',
    'src/img/tray-light-badge.png',
    'src/img/whatsnexus-logo.webp',
    'src/icons/whatsnexus-logo.svg',
    'src/assets/fonts/TengwarTelcontar.woff2',
    'src/assets/fonts/Klingon-pIqaD.woff2',
    'src/assets/doom/index.html',
    'styles/index.css',
    'styles/components/renderer.css',
    'styles/components/splash.css',
    'styles/base/variables.css',
    'styles/layouts/responsive.css',
    'version.txt',
    'public/version.txt',
    'GLOSSARY.md',
    '.githooks/pre-push',
    '.agent/project-blueprint.json',
    '.agent/i18n-config.json',
    '.agent/theme-style-config.json',
    '.agents/rules.md',
    '.agents/sentinel-standard.md',
  ];

  const missing = required.filter((rel) => !fs.existsSync(path.join(ROOT, rel)));
  assert.equal(missing.length, 0, `Missing required files:\n${missing.join('\n')}`);
  console.log(`[PASS] Required files present (${required.length} checked)`);
}

function checkVersionParity() {
  const pkg = JSON.parse(fs.readFileSync(path.join(ROOT, 'package.json'), 'utf8'));
  const ver = pkg.version;
  assert.equal(fs.readFileSync(path.join(ROOT, 'version.txt'), 'utf8').trim(), ver, 'version.txt mismatch');
  assert.equal(fs.readFileSync(path.join(ROOT, 'public', 'version.txt'), 'utf8').trim(), ver, 'public/version.txt mismatch');

  const cargoToml = fs.readFileSync(path.join(ROOT, 'src-tauri', 'Cargo.toml'), 'utf8');
  assert.ok(cargoToml.includes(`version = "${ver}"`), `src-tauri/Cargo.toml missing version "${ver}"`);

  const tauriConf = JSON.parse(fs.readFileSync(path.join(ROOT, 'src-tauri', 'tauri.conf.json'), 'utf8'));
  assert.equal(tauriConf.version, ver, 'src-tauri/tauri.conf.json version mismatch');

  const bridgeJs = fs.readFileSync(path.join(ROOT, 'src', 'preload', 'tauri-bridge.js'), 'utf8');
  assert.ok(bridgeJs.includes(`'${ver}'`), `tauri-bridge.js fallback does not match ${ver}`);

  for (const readme of ['README.md', 'README.es.md', 'README.fr.md', 'README.ru.md', 'README.zh.md']) {
    const content = fs.readFileSync(path.join(ROOT, readme), 'utf8');
    assert.ok(content.includes(`v${ver}`), `${readme} missing version v${ver}`);
  }

  console.log(`[PASS] Version parity OK (${ver})`);
}

function checkChangelogs() {
  const pkg = JSON.parse(fs.readFileSync(path.join(ROOT, 'package.json'), 'utf8'));
  const ver = pkg.version;

  const devLog = fs.readFileSync(path.join(ROOT, 'changelog-dev.md'), 'utf8');
  const devTopMatch = devLog.match(/^##\s+\[([^\]]+)\]/m);
  assert.ok(devTopMatch, 'changelog-dev.md missing ## [X.Y.Z] header');
  assert.equal(devTopMatch[1], ver, `changelog-dev.md top version (${devTopMatch[1]}) != package.json (${ver})`);

  const prodLog = fs.readFileSync(path.join(ROOT, 'changelog.md'), 'utf8');
  const prodTopMatch = prodLog.match(/^##\s+\[([^\]]+)\]/m);
  assert.ok(prodTopMatch, 'changelog.md missing ## [X.Y.Z] header');

  let currentBranch = '';
  try {
    currentBranch = execFileSync('git', ['branch', '--show-current'], { cwd: ROOT, stdio: ['ignore', 'pipe', 'ignore'] })
      .toString('utf8')
      .trim();
  } catch (_) {}

  const isReleaseRef =
    currentBranch === 'main' ||
    process.env.GITHUB_REF_NAME === 'main' ||
    process.env.GITHUB_REF_TYPE === 'tag';

  if (isReleaseRef) {
    assert.equal(prodTopMatch[1], ver, `changelog.md top version (${prodTopMatch[1]}) != package.json (${ver}) on release ref`);
  }

  console.log(`[PASS] Changelogs OK (dev=${devTopMatch[1]}, prod=${prodTopMatch[1]})`);
}

function checkSecurityHardening() {
  const tauriConf = JSON.parse(fs.readFileSync(path.join(ROOT, 'src-tauri', 'tauri.conf.json'), 'utf8'));
  const csp = tauriConf.app && tauriConf.app.security && tauriConf.app.security.csp;
  assert.ok(typeof csp === 'string' && csp.length > 0, 'tauri.conf.json must define a strict non-null CSP');
  const scriptSrcMatch = csp.match(/script-src\s+([^;]+)/i);
  assert.ok(scriptSrcMatch && !scriptSrcMatch[1].includes("'unsafe-inline'"), 'tauri CSP script-src must not allow unsafe-inline');

  const rendererHtml = fs.readFileSync(path.join(ROOT, 'src', 'renderer', 'index.html'), 'utf8');
  assert.ok(!/script-src[^;]*'unsafe-inline'/i.test(rendererHtml), 'index.html script-src must not allow unsafe-inline');
  assert.ok(rendererHtml.includes('integrity="sha512-'), 'index.html Font Awesome CDN must include SHA-512 SRI integrity');

  const splashHtml = fs.readFileSync(path.join(ROOT, 'src', 'windows', 'splash', 'splash.html'), 'utf8');
  assert.ok(!/script-src[^;]*'unsafe-inline'/i.test(splashHtml), 'splash.html script-src must not allow unsafe-inline');

  const commandsRs = fs.readFileSync(path.join(ROOT, 'src-tauri', 'src', 'commands.rs'), 'utf8');
  assert.ok(commandsRs.includes('require_ui_caller(&webview)?'), 'commands.rs must enforce require_ui_caller');
  assert.ok(commandsRs.includes('require_guest_account_id(&webview, &state)?'), 'commands.rs must enforce require_guest_account_id');
  assert.ok(commandsRs.includes('is_valid_locale_code('), 'commands.rs must validate locale codes');

  const stateRs = fs.readFileSync(path.join(ROOT, 'src-tauri', 'src', 'state.rs'), 'utf8');
  assert.ok(!stateRs.includes('temp_dir().join("whatsnexus")'), 'state.rs must not fall back to shared /tmp');

  const rendererJs = fs.readFileSync(path.join(ROOT, 'src', 'renderer', 'renderer.js'), 'utf8');
  assert.ok(!rendererJs.includes('onerror="'), 'renderer.js must not use inline onerror handlers');

  console.log('[PASS] Security hardening invariants OK');
}

function checkStyleIntegrity() {
  const indexCss = fs.readFileSync(path.join(ROOT, 'styles', 'index.css'), 'utf8');
  assert.ok(!indexCss.includes('splash.css'), 'styles/index.css must not import splash.css');
  const splashHtml = fs.readFileSync(path.join(ROOT, 'src', 'windows', 'splash', 'splash.html'), 'utf8');
  assert.ok(splashHtml.includes('../../../styles/components/splash.css'), 'splash.html CSS path mismatch');
  assert.ok(splashHtml.includes('../../preload/tauri-bridge.js'), 'splash.html missing tauri-bridge.js');
  const rendererHtml = fs.readFileSync(path.join(ROOT, 'src', 'renderer', 'index.html'), 'utf8');
  assert.ok(rendererHtml.includes('../../styles/index.css'), 'index.html CSS path mismatch');
  assert.ok(rendererHtml.includes('../preload/tauri-bridge.js'), 'index.html missing tauri-bridge.js');
  assert.ok(!rendererHtml.includes('<webview'), 'index.html must not contain legacy Electron <webview> tags');
  console.log('[PASS] Stylesheet and Tauri bridge wiring OK');
}

checkJsSyntax();
checkLocales();
checkThemesAndPalettes();
checkRequiredFiles();
checkVersionParity();
checkChangelogs();
checkSecurityHardening();
checkStyleIntegrity();
console.log('ALL CHECKS PASSED');
