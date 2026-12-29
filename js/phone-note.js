// Phones get a note that recommends a computer. "Continue anyway" opens the game for the rest of the visit.
(() => {
  const KEY = 'orbital-breeze-phone-ok', root = document.documentElement;
  // Upright, the phone layout fits the screen as it is. Sideways there is too little height for it,
  // so draw the desktop layout wide and let the phone scale it down.
  const fit = () => {
    if (!matchMedia('(pointer: coarse)').matches || Math.min(screen.width, screen.height) > 500) return;
    const sideways = matchMedia('(orientation: landscape)').matches;
    document.querySelector('meta[name="viewport"]').content = sideways ? 'width=1400' : 'width=device-width, initial-scale=1';
  };
  const open = () => { root.classList.add('phone-ok'); fit(); };
  matchMedia('(orientation: landscape)').addEventListener('change', () => { if (root.classList.contains('phone-ok')) fit(); });
  let ok = false;
  try { ok = sessionStorage.getItem(KEY) === '1'; } catch (e) { /* ask again on each page */ }
  if (ok) open();
  document.addEventListener('click', (e) => {
    if (!e.target.closest('.phone-go')) return;
    try { sessionStorage.setItem(KEY, '1'); } catch (err) { /* ask again on each page */ }
    open();
  });
})();
