document.addEventListener('DOMContentLoaded', () => {
  const statusText = document.getElementById('status-text');
  const percentageText = document.getElementById('percentage-text');
  const progressFill = document.getElementById('progress-fill');
  const versionBadge = document.getElementById('version-badge');

  // Query dynamic application version from Rust backend via Tauri bridge
  try {
    const currentVersion = window.splashAPI && window.splashAPI.getAppVersion
      ? window.splashAPI.getAppVersion()
      : null;

    if (currentVersion && versionBadge) {
      versionBadge.textContent = `v${currentVersion}`;
    }
    if (window.splashAPI && window.splashAPI.getAppVersionAsync && versionBadge) {
      window.splashAPI.getAppVersionAsync().then((v) => {
        if (v) versionBadge.textContent = `v${v}`;
      }).catch(() => {});
    }
  } catch (e) {
    console.error('Failed to load version in splash:', e);
  }

  // 6 startup phases rotating roughly every 1.25s across the 7.5s splash lifecycle
  const steps = [
    { threshold: 0, text: 'Checking environment & system resources...' },
    { threshold: 17, text: 'Loading isolated session partitions & local caches...' },
    { threshold: 34, text: 'Verifying proxy tunnels & WebRTC privacy shield...' },
    { threshold: 51, text: 'Loading modular theme palettes & localization...' },
    { threshold: 68, text: 'Initializing isolated native WebView sandbox...' },
    { threshold: 85, text: 'Launching WhatsNexus Desktop...' }
  ];

  const durationMs = 7300; // ~7.3s smooth progress before the 7500ms main-process transition
  const startTime = performance.now();

  function updateProgress() {
    const now = performance.now();
    const elapsed = now - startTime;
    const progress = Math.min(100, Math.round((elapsed / durationMs) * 100));

    // Update fill width and percentage text
    progressFill.style.width = `${progress}%`;
    percentageText.textContent = `${progress}%`;

    // Determine current status message
    for (let i = steps.length - 1; i >= 0; i--) {
      if (progress >= steps[i].threshold) {
        if (statusText.textContent !== steps[i].text) {
          statusText.textContent = steps[i].text;
        }
        break;
      }
    }

    if (progress < 100) {
      requestAnimationFrame(updateProgress);
    } else {
      const card = document.querySelector('.splash-card');
      if (card) card.classList.add('is-exiting');
      setTimeout(() => {
        if (window.splashAPI && window.splashAPI.finishSplash) {
          window.splashAPI.finishSplash();
        }
      }, 220);
    }
  }

  requestAnimationFrame(updateProgress);
});
