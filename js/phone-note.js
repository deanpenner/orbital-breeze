// Phones get a note that recommends a computer. "Continue anyway" opens the game for the rest of the visit.
(() => {
  const KEY = 'orbital-breeze-phone-ok', root = document.documentElement;
  // The game is laid out for a wide screen, so draw it that wide and let the phone scale it down.
  const open = () => {
    root.classList.add('phone-ok');
    if (matchMedia('(pointer: coarse)').matches && Math.min(screen.width, screen.height) <= 500) {
      document.querySelector('meta[name="viewport"]').content = 'width=1100';
    }
  };
  let ok = false;
  try { ok = sessionStorage.getItem(KEY) === '1'; } catch (e) { /* ask again on each page */ }
  if (ok) open();
  document.addEventListener('click', (e) => {
    if (!e.target.closest('.phone-go')) return;
    try { sessionStorage.setItem(KEY, '1'); } catch (err) { /* ask again on each page */ }
    open();
  });
})();
