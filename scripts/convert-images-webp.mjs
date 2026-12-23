import fs from 'node:fs';
import path from 'node:path';
import sharp from 'sharp';

const TARGET_DIRS = ['public', 'src/img', 'src/icons'];
const RASTER_EXTS = new Set(['.jpg', '.jpeg', '.png', '.gif', '.bmp', '.tiff']);
const PRESERVED_FILES = new Set([
  'favicon.ico',
  'apple-touch-icon.png',
  'icon.png',
  'icon.ico',
  'icon.icns',
  'adaptive-icon.png',
  'splash-icon.png',
  // Electron Tray icons must remain PNG for cross-platform nativeImage compatibility
  'tray-dark.png',
  'tray-dark-badge.png',
  'tray-green.png',
  'tray-green-badge.png',
  'tray-light.png',
  'tray-light-badge.png',
]);

const converted = [];

async function walkAndConvert(dir) {
  if (!fs.existsSync(dir)) return;
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) {
      await walkAndConvert(full);
    } else if (entry.isFile()) {
      const ext = path.extname(entry.name).toLowerCase();
      if (!RASTER_EXTS.has(ext) || PRESERVED_FILES.has(entry.name)) continue;
      const webpPath = full.slice(0, -ext.length) + '.webp';
      await sharp(full, { animated: ext === '.gif' }).webp({ quality: 84 }).toFile(webpPath);
      fs.unlinkSync(full);
      converted.push([entry.name, entry.name.slice(0, -ext.length) + '.webp']);
      console.log(`[WebP] Converted ${path.relative(process.cwd(), full)} -> ${path.relative(process.cwd(), webpPath)}`);
    }
  }
}

function rewriteLocalRefs(dir) {
  if (!fs.existsSync(dir) || !converted.length) return;
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) {
      rewriteLocalRefs(full);
    } else if (/\.(tsx?|jsx?|mjs|cjs|css|html)$/.test(entry.name)) {
      let src = fs.readFileSync(full, 'utf8');
      let changed = false;
      for (const [oldName, newName] of converted) {
        const escaped = oldName.replace(/[.*+?^${}()|[\]\\]/g, '\\$&');
        const next = src.replace(new RegExp(`(?<!https?:\\/\\/[^\\s'"]*)\\b${escaped}`, 'g'), newName);
        if (next !== src) {
          src = next;
          changed = true;
        }
      }
      if (changed) {
        fs.writeFileSync(full, src, 'utf8');
        console.log(`[WebP] Updated refs in ${path.relative(process.cwd(), full)}`);
      }
    }
  }
}

for (const d of TARGET_DIRS) {
  await walkAndConvert(path.resolve(d));
}
rewriteLocalRefs(path.resolve('src'));
rewriteLocalRefs(path.resolve('styles'));
if (converted.length === 0) {
  console.log('[WebP] No convertible raster images found.');
}
