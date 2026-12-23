import fs from 'node:fs';
import path from 'node:path';
import { execFileSync } from 'node:child_process';

const TARGET_DIRS = ['public', 'src/video'];
const VIDEO_EXTS = new Set(['.mp4', '.mov', '.avi', '.mkv', '.m4v', '.flv', '.wmv']);
const converted = [];

function resolveFfmpeg() {
  try {
    execFileSync('ffmpeg', ['-version'], { stdio: 'ignore' });
    return 'ffmpeg';
  } catch (_) {
    return null;
  }
}

function collectVideos(dir, out = []) {
  if (!fs.existsSync(dir)) return out;
  for (const entry of fs.readdirSync(dir, { withFileTypes: true })) {
    const full = path.join(dir, entry.name);
    if (entry.isDirectory()) {
      collectVideos(full, out);
    } else if (entry.isFile()) {
      const ext = path.extname(entry.name).toLowerCase();
      if (VIDEO_EXTS.has(ext)) out.push({ full, ext, name: entry.name });
    }
  }
  return out;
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
        console.log(`[WebM] Updated refs in ${path.relative(process.cwd(), full)}`);
      }
    }
  }
}

const videos = TARGET_DIRS.flatMap((d) => collectVideos(path.resolve(d)));
if (videos.length === 0) {
  console.log('[WebM] No convertible video files found.');
} else {
  const ffmpegBin = resolveFfmpeg();
  if (!ffmpegBin) {
    console.warn('[WebM] ffmpeg is not available on PATH; skipping video transcoding.');
    process.exit(0);
  }
  for (const { full, ext, name } of videos) {
    const webmPath = full.slice(0, -ext.length) + '.webm';
    execFileSync(
      ffmpegBin,
      [
        '-y',
        '-i', full,
        '-c:v', 'libvpx-vp9',
        '-crf', '34',
        '-b:v', '0',
        '-row-mt', '1',
        '-deadline', 'good',
        '-cpu-used', '2',
        '-vf', "scale='min(1920,iw)':-2",
        '-pix_fmt', 'yuv420p',
        '-c:a', 'libopus',
        '-b:a', '64k',
        '-ac', '2',
        webmPath,
      ],
      { stdio: 'inherit' }
    );
    fs.unlinkSync(full);
    converted.push([name, name.slice(0, -ext.length) + '.webm']);
    console.log(`[WebM] Converted ${path.relative(process.cwd(), full)} -> ${path.relative(process.cwd(), webmPath)}`);
  }
  rewriteLocalRefs(path.resolve('src'));
}
