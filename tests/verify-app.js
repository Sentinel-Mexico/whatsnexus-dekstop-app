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
  assert.ok(jsFiles.length >= 6, `Expected >=6 JS files, got ${jsFiles.length}`);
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
    'src/main-process/main.js',
    'src/preload/preload.js',
    'src/preload/preload-main.js',
    'src/preload/splash-preload.js',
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
    'src/img/whatsnexus-logo-badge.webp',
    'src/img/whatsnexus-logo-monocrome-black.webp',
    'src/img/whatsnexus-logo-monocrome-black-badge.webp',
    'src/img/whatsnexus-logo-monocrome-white.webp',
    'src/img/whatsnexus-logo-monocrome-white-badge.webp',
    'src/icons/whatsnexus-logo.svg',
    'src/icons/whatsnexus-logo-badge.svg',
    'src/icons/whatsnexus-logo-monocrome-black.svg',
    'src/icons/whatsnexus-logo-monocrome-black-badge.svg',
    'src/icons/whatsnexus-logo-monocrome-white.svg',
    'src/icons/whatsnexus-logo-monocrome-white-badge.svg',
    'src/assets/fonts/TengwarTelcontar.woff2',
    'src/assets/fonts/TengwarTelcontar.ttf',
    'src/assets/fonts/Klingon-pIqaD.woff2',
    'src/assets/fonts/Klingon-pIqaD.ttf',
    'src/assets/doom/index.html',
    'styles/index.css',
    'styles/components/renderer.css',
    'styles/components/splash.css',
    'styles/base/variables.css',
    'styles/layouts/responsive.css',
    'version.txt',
    'public/version.txt',
    'GLOSSARY.md',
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

  const preloadMain = fs.readFileSync(path.join(ROOT, 'src', 'preload', 'preload-main.js'), 'utf8');
  assert.ok(preloadMain.includes(`'${ver}'`), `preload-main.js fallback does not match ${ver}`);

  for (const readme of ['README.md', 'README.es.md', 'README.fr.md', 'README.ru.md', 'README.zh.md']) {
    const content = fs.readFileSync(path.join(ROOT, readme), 'utf8');
    assert.ok(content.includes(`v${ver}`), `${readme} missing version v${ver}`);
  }

  console.log(`[PASS] Version parity OK (${ver})`);
}

function checkStyleIntegrity() {
  const indexCss = fs.readFileSync(path.join(ROOT, 'styles', 'index.css'), 'utf8');
  assert.ok(!indexCss.includes('splash.css'), 'styles/index.css must not import splash.css');
  const splashHtml = fs.readFileSync(path.join(ROOT, 'src', 'windows', 'splash', 'splash.html'), 'utf8');
  assert.ok(splashHtml.includes('../../../styles/components/splash.css'), 'splash.html CSS path mismatch');
  const rendererHtml = fs.readFileSync(path.join(ROOT, 'src', 'renderer', 'index.html'), 'utf8');
  assert.ok(rendererHtml.includes('../../styles/index.css'), 'index.html CSS path mismatch');
  console.log('[PASS] Stylesheet wiring OK');
}

checkJsSyntax();
checkLocales();
checkThemesAndPalettes();
checkRequiredFiles();
checkVersionParity();
checkStyleIntegrity();
console.log('ALL CHECKS PASSED');
