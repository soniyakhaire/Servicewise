const reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;

// Account menu: close on outside click or Escape.
const account = document.querySelector('.account');
if (account) {
  document.addEventListener('click', e => { if (!account.contains(e.target)) account.open = false; });
  document.addEventListener('keydown', e => {
    if (e.key === 'Escape' && account.open) { account.open = false; account.querySelector('summary').focus(); }
  });
}

// Clickable examples on the AI page.
document.querySelectorAll('[data-example]').forEach(b => b.addEventListener('click', () => {
  const p = document.querySelector('#problem');
  if (p) { p.value = b.dataset.example; p.focus(); }
}));

// Magnifying glass while searching. The short wait lets it be seen; skipped for reduced motion.
document.querySelectorAll('.search-form').forEach(form => {
  const glass = form.querySelector('.magnifier');
  let timer;
  form.addEventListener('submit', e => {
    if (reduced) return;
    e.preventDefault();
    if (timer) return;
    glass.hidden = false;
    timer = setTimeout(() => form.submit(), 600);
  });
  // Reset when the page is restored with the Back button.
  addEventListener('pageshow', () => { clearTimeout(timer); timer = null; glass.hidden = true; });
});

// Service cards bounce in when they scroll into view.
if (!reduced && 'IntersectionObserver' in window) {
  const watcher = new IntersectionObserver(entries => entries.forEach(entry => {
    if (entry.isIntersecting) { entry.target.classList.add('bounce-in'); watcher.unobserve(entry.target); }
  }), { threshold: .15 });
  document.querySelectorAll('.service-card').forEach(card => watcher.observe(card));
}

// Home banner.
const banner = document.querySelector('.banner');
if (banner) {
  const track = banner.querySelector('.track');
  const slides = [...banner.querySelectorAll('.slide')];
  const dots = [...banner.querySelectorAll('.dot')];
  const pause = banner.querySelector('.pause');
  let current = 0, paused = reduced, focused = false, timer;
  // Wait for the paint intro to finish before the banner starts moving.
  let delay = document.documentElement.classList.contains('play-intro') ? 2600 : 0;
  banner.classList.add('ready');

  function schedule() {
    clearTimeout(timer);
    if (!paused && !focused) timer = setTimeout(() => show(current + 1), 5000 + delay);
    delay = 0;
  }
  function show(n) {
    current = (n + slides.length) % slides.length;
    track.style.transform = `translateX(-${current * 100}%)`;
    slides.forEach((s, i) => { s.inert = i !== current; s.classList.toggle('active', i === current); });
    dots.forEach((d, i) => d.setAttribute('aria-current', String(i === current)));
    schedule();
  }
  function label() {
    pause.textContent = paused ? '▶ Play' : '❚❚ Pause';
    banner.classList.toggle('paused', paused);
  }
  dots.forEach((d, i) => d.addEventListener('click', () => show(i)));
  pause.addEventListener('click', () => { paused = !paused; label(); schedule(); });
  track.addEventListener('focusin', () => { focused = true; schedule(); });
  track.addEventListener('focusout', () => { focused = false; schedule(); });
  label();
  show(0);
}

// Estimate breakdown: 20% visit, 50% labour, the rest parts.
const bs = document.querySelector('#break-service'), bo = document.querySelector('#break-output');
if (bs && bo) {
  const update = () => {
    const n = Number(bs.selectedOptions[0].dataset.base);
    const visit = Math.round(n * .2), labour = Math.round(n * .5), parts = n - visit - labour;
    bo.textContent = `Visit ₹${visit} · Labour ₹${labour} · Parts ₹${parts} · Total ₹${n} (demo)`;
  };
  bs.addEventListener('change', update);
  update();
}

// Parts check: warn when the quote is higher than the printed MRP.
const partsForm = document.querySelector('#parts-form');
if (partsForm) {
  const out = document.querySelector('#parts-result');
  const rupees = n => '₹' + n.toLocaleString('en-IN', { maximumFractionDigits: 2 });
  partsForm.addEventListener('submit', e => {
    e.preventDefault();
    const quote = Math.round(Number(document.querySelector('#part-quote').value) * 100);
    const mrp = Math.round(Number(document.querySelector('#part-mrp').value) * 100);
    if (!(quote > 0 && mrp > 0)) { out.className = 'notice warn'; out.textContent = 'Enter both prices.'; return; }
    const diff = (quote - mrp) / 100;
    out.className = diff > 0 ? 'notice warn' : 'notice';
    out.textContent = diff > 0
      ? `Warning: the quote is ${rupees(diff)} (${(diff / mrp * 10000).toFixed(1)}%) higher than the printed MRP. A packaged part should not be sold above MRP. Ask to see the pack and get an itemised bill, with labour listed separately.`
      : diff === 0
        ? 'The quote matches the printed MRP. Ask whether fitting is included.'
        : `The quote is ${rupees(-diff)} below the printed MRP. Check that the part is new, genuine and under warranty.`;
  });
  partsForm.addEventListener('input', () => { out.className = ''; out.textContent = ''; });
}
