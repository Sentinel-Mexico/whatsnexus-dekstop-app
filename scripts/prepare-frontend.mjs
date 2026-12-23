import fs from 'node:fs';
import path from 'node:path';

const ROOT = process.cwd();
const OUT_DIR = path.join(ROOT, 'dist-web');

const COPY_ENTRIES = [
  { from: 'src/renderer', to: 'src/renderer' },
  { from: 'src/windows/splash', to: 'src/windows/splash' },
  { from: 'src/preload/tauri-bridge.js', to: 'src/preload/tauri-bridge.js' },
  { from: 'src/icons', to: 'src/icons' },
  { from: 'src/img', to: 'src/img' },
  { from: 'src/assets', to: 'src/assets', exclude: new Set(['editable']) },
  { from: 'styles', to: 'styles' },
  { from: 'locale', to: 'locale' },
  { from: 'public', to: 'public' },
];

function copyRecursive(src, dest, exclude = new Set()) {
  if (!fs.existsSync(src)) return;
  const stat = fs.statSync(src);
  if (stat.isDirectory()) {
    fs.mkdirSync(dest, { recursive: true });
    for (const entry of fs.readdirSync(src, { withFileTypes: true })) {
      if (exclude.has(entry.name)) continue;
      copyRecursive(path.join(src, entry.name), path.join(dest, entry.name), new Set());
    }
  } else if (stat.isFile()) {
    fs.mkdirSync(path.dirname(dest), { recursive: true });
    fs.copyFileSync(src, dest);
  }
}

fs.rmSync(OUT_DIR, { recursive: true, force: true });
fs.mkdirSync(OUT_DIR, { recursive: true });

for (const item of COPY_ENTRIES) {
  const srcPath = path.join(ROOT, item.from);
  const destPath = path.join(OUT_DIR, item.to);
  if (!fs.existsSync(srcPath)) {
    console.warn(`[prepare-frontend] Skipped missing path: ${item.from}`);
    continue;
  }
  copyRecursive(srcPath, destPath, item.exclude || new Set());
}

// Root redirect so navigating to '/' opens the main renderer cleanly if ever loaded
fs.writeFileSync(
  path.join(OUT_DIR, 'index.html'),
  '<!DOCTYPE html><html><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1.0"><meta http-equiv="refresh" content="0;url=src/renderer/index.html"></head><body></body></html>\n',
  'utf8'
);

console.log('[prepare-frontend] Staged frontend assets into dist-web/');
