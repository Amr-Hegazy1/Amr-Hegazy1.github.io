(function () {
  const root = document.documentElement;
  const isDark = () => root.dataset.theme
    ? root.dataset.theme === 'dark'
    : matchMedia('(prefers-color-scheme: dark)').matches;

  document.getElementById('theme-toggle').addEventListener('click', () => {
    root.dataset.theme = isDark() ? 'light' : 'dark';
    try { localStorage.setItem('theme', root.dataset.theme); } catch (e) {}
  });

  // Embedded X posts: match the theme, and show the screenshot if the embed doesn't load.
  const slots = document.querySelectorAll('.xslot');
  if (!slots.length) return;
  if (isDark()) {
    document.querySelectorAll('.twitter-tweet').forEach((t) => { t.dataset.theme = 'dark'; });
  }
  let tries = 0;
  (function check() {
    tries++;
    slots.forEach((slot) => {
      const loaded = !!slot.querySelector('iframe');
      const failed = !loaded && tries >= 12;
      slot.classList.toggle('xfailed', failed);
      slot.querySelector('.xfallback').hidden = !failed;
    });
    if (tries < 40) setTimeout(check, 500);
  })();
})();
