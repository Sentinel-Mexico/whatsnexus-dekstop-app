/* AUTO-GENERATED Zero-FOUC OS Theme Detector (place in <head>) */
(function() {
  try {
    var saved = localStorage.getItem('theme_preference');
    var osDark = window.matchMedia && window.matchMedia('(prefers-color-scheme: dark)').matches;
    var resolved = (saved === 'light' || saved === 'dark') ? saved : (osDark ? 'dark' : 'light');
    document.documentElement.setAttribute('data-theme', resolved);
    document.documentElement.setAttribute('data-theme-source', (saved === 'light' || saved === 'dark') ? 'user' : 'system');
  } catch (e) {}
})();
