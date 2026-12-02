// header border once the page scrolls
const hdr = document.querySelector('.top');
addEventListener('scroll', () => hdr && hdr.classList.toggle('scrolled', scrollY > 8), { passive: true });

// close the phone menu after choosing a link
document.querySelectorAll('.menu nav a').forEach(a => a.addEventListener('click', () => a.closest('details').open = false));

// voice wave bars (carousel card and call agents page)
document.querySelectorAll('.wave').forEach(w => w.innerHTML = [14,30,46,24,56,38,20,44,28,52,22,40,16,34,48,26].map(h => `<b style="height:${h}px"></b>`).join(''));

// 360° cylindrical carousel (home page only)
const ring = document.getElementById('ring');
if (ring) {
  const cards = [...ring.querySelectorAll('.card')];
  const stage = document.getElementById('stage'), count = document.getElementById('count'), bar = document.getElementById('bar');
  const n = cards.length, step = 360 / n, reduced = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const mod = (a, m) => ((a % m) + m) % m;
  const frontOf = r => mod(Math.round(-r / step), n);
  console.assert(frontOf(0) === 0 && frontOf(-step) === 1 && frontOf(step) === n - 1 && frontOf(-360 * 3 - step * 2) === 2, 'front index wraps');
  cards.forEach((c, i) => c.style.setProperty('--i', i));
  ring.style.setProperty('--step', step + 'deg');

  // radius so neighbouring cards just clear each other around the cylinder
  function layout() {
    const w = cards[0].offsetWidth, h = Math.max(...cards.map(c => c.offsetHeight));
    ring.style.setProperty('--w', w + 'px'); ring.style.setProperty('--h', h + 'px'); stage.style.setProperty('--h', h + 'px');
    ring.style.setProperty('--r', Math.round((w / 2) / Math.tan(Math.PI / n) + 20) + 'px');
    render();
  }

  let rot = 0, vel = 0, target = null, dragging = false, moved = false, last = -1, idleUntil = 0, prev = performance.now();
  const AUTO = -6; // degrees per second
  // coming back from a service page: put the page and the carousel where the visitor left them
  const navType = performance.getEntriesByType('navigation')[0]?.type;
  try {
    const saved = JSON.parse(sessionStorage.getItem('tw-home') || 'null');
    if (saved && navType === 'back_forward') { rot = saved.rot; idleUntil = performance.now() + 3000; history.scrollRestoration = 'manual'; const go = () => scrollTo(0, saved.y); requestAnimationFrame(go); setTimeout(go, 150); document.fonts?.ready.then(() => setTimeout(go, 0)); }
  } catch (e) {}
  addEventListener('pagehide', () => { try { sessionStorage.setItem('tw-home', JSON.stringify({ y: scrollY, rot })); } catch (e) {} });
  document.addEventListener('click', e => { if (e.target.closest('a[href]')) try { sessionStorage.setItem('tw-home', JSON.stringify({ y: scrollY, rot })); } catch (er) {} }, true);
  const clamp1 = v => Math.max(0, Math.min(1, v));
  const wordEl = document.getElementById('cword'), view = document.getElementById('cview'), sub = document.getElementById('csub');
  // the big word slides in fresh each time a new card reaches the front
  const showWord = c => { if (!wordEl) return; wordEl.innerHTML = `<span>${c.dataset.word}</span>`; sub.textContent = c.dataset.sub; view.href = c.getAttribute('href'); };
  function render() {
    ring.style.setProperty('--rot', rot + 'deg');
    const front = frontOf(rot);
    bar.style.setProperty('--p', (mod(-rot, 360) / 360).toFixed(3));
    cards.forEach((c, i) => {
      const d = Math.abs(mod(i * step + rot + 180, 360) - 180);
      // seen from inside the cylinder: near cards stay solid, the ones swinging past the edges fade out
      c.style.opacity = clamp1((105 - d) / 35).toFixed(2); c.style.visibility = d > 105 ? 'hidden' : '';
      c.classList.toggle('front', i === front);
      c.tabIndex = i === front ? 0 : -1;
      c.setAttribute('aria-hidden', i !== front);
    });
    if (front !== last) { last = front; showWord(cards[front]); count.innerHTML = `<b>${String(front + 1).padStart(2, '0')}</b> / ${String(n).padStart(2, '0')}`; }
  }
  // turn to card i the shortest way round
  const goTo = i => {
    if (reduced) { cards[mod(i, n)].scrollIntoView({ inline: 'start', block: 'nearest' }); return; }
    const want = -mod(i, n) * step; target = rot + (mod(want - rot + 180, 360) - 180); vel = 0; idleUntil = performance.now() + 4000;
  };
  function tick(now) {
    const dt = Math.min(.05, (now - prev) / 1000); prev = now;
    if (!dragging) {
      if (target !== null) { rot += (target - rot) * Math.min(1, dt * 7); if (Math.abs(target - rot) < .05) { rot = target; target = null; } }
      else if (Math.abs(vel) > .01) { rot += vel; vel *= Math.pow(.92, dt * 60); }
      else if (now > idleUntil) rot += AUTO * dt; // keeps turning slowly unless someone is steering it
    }
    render(); requestAnimationFrame(tick);
  }
  document.getElementById('prev').onclick = () => goTo(frontOf(target ?? rot) - 1);
  document.getElementById('next').onclick = () => goTo(frontOf(target ?? rot) + 1);
  stage.addEventListener('keydown', e => { if (e.key === 'ArrowLeft') goTo(frontOf(rot) - 1); if (e.key === 'ArrowRight') goTo(frontOf(rot) + 1); });

  // a side card turns to the front on click; the front card opens its page; a drag never opens anything
  cards.forEach((c, i) => c.addEventListener('click', e => {
    if (moved) { e.preventDefault(); return; }
    if (!reduced && i !== frontOf(rot)) { e.preventDefault(); goTo(i); }
  }));

  if (!reduced) {
    let x0 = 0, lastX = 0, lastT = 0, down = false, pid = null;
    const k = () => 180 / stage.offsetWidth; // a full-width drag turns half a revolution
    stage.addEventListener('pointerdown', e => { down = true; moved = false; x0 = lastX = e.clientX; lastT = performance.now(); pid = e.pointerId; });
    stage.addEventListener('pointermove', e => {
      if (!down) return;
      if (!dragging && Math.abs(e.clientX - x0) > 6) { dragging = true; moved = true; target = null; vel = 0; stage.classList.add('drag'); stage.setPointerCapture(pid); }
      if (!dragging) return;
      const dx = e.clientX - lastX, now = performance.now();
      rot += dx * k(); vel = dx * k() * Math.min(1, 16 / Math.max(1, now - lastT)); lastX = e.clientX; lastT = now;
    });
    const end = () => { down = false; if (!dragging) return; dragging = false; stage.classList.remove('drag'); idleUntil = performance.now() + 3000; setTimeout(() => moved = false, 0); };
    ['pointerup', 'pointercancel', 'lostpointercapture'].forEach(ev => stage.addEventListener(ev, end));
    // sideways trackpad scroll turns the ring only over the carousel; elsewhere it stays the browser's back / forward swipe
    // (window capture, so it runs before Lenis and the page-wide swipe guard further down)
    addEventListener('wheel', e => {
      if (Math.abs(e.deltaX) <= Math.abs(e.deltaY) || !stage.contains(e.target)) return;
      e.preventDefault(); e.stopImmediatePropagation();
      target = null; vel = 0; rot -= e.deltaX * k() * .6; idleUntil = performance.now() + 2500;
    }, { capture: true, passive: false });
    // links are draggable by default: without this the browser drags a ghost of one card instead of turning the ring
    cards.forEach(c => c.draggable = false);
    stage.addEventListener('dragstart', e => e.preventDefault());
    requestAnimationFrame(tick);
  }
  addEventListener('resize', layout);
  document.fonts?.ready.then(layout); layout();
}

// open an accordion item named in the link (e.g. solutions.html#smart-retail)
// accordions keep history: opening an item adds a step, so Back closes it instead of leaving the page
let syncing = false;
const syncFromHash = scroll => {
  syncing = true;
  const d = location.hash && document.getElementById(decodeURIComponent(location.hash.slice(1)));
  document.querySelectorAll('details.acc').forEach(x => { x.open = x === d; });
  if (d && d.tagName === 'DETAILS' && scroll) d.scrollIntoView({ block: 'start' });
  setTimeout(() => syncing = false, 0);
};
document.querySelectorAll('details.acc').forEach(d => d.addEventListener('toggle', () => {
  if (syncing) return;
  if (d.open && location.hash !== '#' + d.id) history.pushState(null, '', '#' + d.id);
  // a grid card grows to full width and can jump rows, so bring it back into view
  if (d.open && d.classList.contains('icard')) window.lenis ? lenis.scrollTo(d, { offset: -90 }) : d.scrollIntoView({ block: 'start', behavior: reducedMo ? 'auto' : 'smooth' });
  else if (!d.open && location.hash === '#' + d.id) history.replaceState(null, '', location.pathname + location.search);
}));
addEventListener('popstate', () => syncFromHash(true));
addEventListener('hashchange', () => syncFromHash(true));
if (location.hash) syncFromHash(true);

// ---------- pattern art: flowing lines drawn inside a few cards (canvas.art) ----------
const rand = seed => () => { seed |= 0; seed = seed + 0x6D2B79F5 | 0; let t = Math.imul(seed ^ seed >>> 15, 1 | seed); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const css = v => getComputedStyle(document.documentElement).getPropertyValue(v).trim();
const DESIGNS = {
  flow(c, w, h, r, o) { // layered flowing lines, like fabric
    const n = Math.round(h / 9) + 20, f = 2.2 / w, ph = r() * 6;
    for (let i = 0; i < n; i++) {
      const y0 = (i / n) * h * 1.3 - h * .15, hot = Math.abs(i - n * .55) < n * .08;
      c.strokeStyle = hot ? o.accent : (i % 3 ? o.ink : o.soft); c.globalAlpha = (hot ? .55 : .16) * o.k; c.lineWidth = hot ? 1.4 : 1;
      c.beginPath();
      for (let x = -10; x <= w + 10; x += 8) { const y = y0 + Math.sin(x * f + ph + i * .07) * h * .12 + Math.sin(x * f * 2.3 + i * .045) * h * .05; x < 0 ? c.moveTo(x, y) : c.lineTo(x, y); }
      c.stroke();
    }
  },
};
function paint(cv) {
  const w = cv.clientWidth, h = cv.clientHeight; if (!w || !h) return;
  const dpr = Math.min(2, devicePixelRatio || 1); cv.width = w * dpr; cv.height = h * dpr;
  const c = cv.getContext('2d'); c.setTransform(dpr, 0, 0, dpr, 0, 0); c.clearRect(0, 0, w, h);
  const dark = cv.hasAttribute('data-dark');
  const o = { accent: css('--art1'), ink: dark ? '#f1f1ec' : css('--art2'), soft: css('--art3'), k: 1 };
  DESIGNS.flow(c, w, h, rand(+(cv.dataset.seed || 1) * 977), o); c.globalAlpha = 1;
}
const paintAll = () => document.querySelectorAll('canvas.art').forEach(paint);
let rt; addEventListener('resize', () => { clearTimeout(rt); rt = setTimeout(paintAll, 150); });
matchMedia('(prefers-color-scheme: dark)').addEventListener('change', paintAll);
document.querySelectorAll('details').forEach(d => d.addEventListener('toggle', () => d.open && d.querySelectorAll('canvas.art').forEach(paint)));
paintAll(); document.fonts?.ready.then(paintAll);

// ================= interactive landing =================
const reducedMo = matchMedia('(prefers-reduced-motion: reduce)').matches;
const inView = (el, fn) => { if (!el) return; const io = new IntersectionObserver(es => es.forEach(e => { if (e.isIntersecting) { fn(); io.disconnect(); } }), { threshold: .35 }); io.observe(el); };

// hero feed: example activity cycles in, newest on top
const feed = document.getElementById('feed');
if (feed && !reducedMo) {
  const items = [['ok', 'Booked Thu 10:30 for a new lead'], ['ok', 'CRM updated with call summary'], ['wait', 'Quote ready · waiting for your OK'], ['ok', 'Reminder sent for tomorrow 9:00'], ['ok', 'Stock synced across POS and website'], ['ok', 'Invoice filed and drafted for review'], ['ok', 'WhatsApp question answered']];
  let k = 3;
  setInterval(() => {
    if (document.hidden) return;
    const [kind, text] = items[k++ % items.length];
    const t = document.createElement('div'); t.className = 'toast in'; t.innerHTML = `<i class="dot ${kind}"></i><span>${text}</span>`;
    feed.prepend(t); if (feed.children.length > 3) feed.lastElementChild.remove();
  }, 2600);
}

// agent demo: steps light up in order, then waits for approval
const run = document.querySelector('.vs .run'), approve = document.getElementById('approve');
if (run) {
  const lis = [...run.children];
  const play = () => {
    lis.forEach(l => l.classList.remove('on', 'sent')); approve.hidden = false; approve.textContent = 'Approve'; lis[3].querySelector('span').textContent = 'Quote ready. Send it?';
    if (reducedMo) { lis.forEach(l => l.classList.add('on')); return; }
    lis.forEach((l, i) => setTimeout(() => l.classList.add('on'), 450 * (i + 1)));
  };
  approve.addEventListener('click', () => { lis[3].classList.add('sent'); lis[3].querySelector('span').textContent = 'Approved by you. Quote sent ✓'; approve.hidden = true; });
  document.getElementById('replay').addEventListener('click', play);
  if (reducedMo) inView(run, play);
}

// MCP demo: pick a tool, see the request go through the server and get logged
const log = document.getElementById('mcplog'), gate = document.getElementById('gate');
if (log) {
  const REQ = { crm: ['crm.find_customer', '"Acme Co"', 'read', 'Found: Acme Co · last order 12 Nov'], cal: ['calendar.book', 'Thu 10:30', 'write', 'Booked · confirmation sent'], inv: ['inventory.check', 'SKU 4471', 'read', 'In stock: 12'], acc: ['accounting.draft_invoice', '#214', 'write', 'Draft saved · needs approval'] };
  const line = (html, cls = '') => { const d = document.createElement('div'); d.className = 'ln ' + cls; d.innerHTML = html; log.append(d); while (log.children.length > 5) log.firstElementChild.remove(); };
  document.querySelectorAll('.mcp-d .tools button').forEach(b => b.addEventListener('click', () => {
    document.querySelectorAll('.mcp-d .tools button').forEach(x => x.setAttribute('aria-pressed', x === b));
    const [fn, arg, mode, res] = REQ[b.dataset.tool];
    log.querySelector('.muted')?.remove();
    line(`→ <b>${fn}</b>(${arg})`);
    gate.classList.add('flash'); setTimeout(() => gate.classList.remove('flash'), 600);
    setTimeout(() => line(`✓ permission: ${mode} allowed · logged`, 'ok'), reducedMo ? 0 : 350);
    setTimeout(() => line(`← ${res}`), reducedMo ? 0 : 700);
  }));
}

// what changes: before / with us switch, plays once when it comes into view
const ba2 = document.getElementById('ba2'), sw = document.querySelector('.switch');
if (ba2) {
  const set = s => { ba2.dataset.state = s; sw.classList.toggle('after', s === 'after'); sw.querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', b.dataset.s === s)); };
  let auto; // the intro flip must not undo the visitor's own choice
  sw.addEventListener('click', e => { const b = e.target.closest('button'); if (b) { clearTimeout(auto); set(b.dataset.s); } });
  set('after');
  window.baManual = () => auto === -1; sw.addEventListener('click', () => { auto = -1; });
}

// how we work: tabs with arrow-key support
const stepper = document.getElementById('stepper');
if (stepper) {
  const tabs = [...stepper.querySelectorAll('[role=tab]')], pans = [...stepper.querySelectorAll('[role=tabpanel]')], tl = stepper.querySelector('.st-tabs');
  const sel = i => { tabs.forEach((t, j) => { t.setAttribute('aria-selected', i === j); t.tabIndex = i === j ? 0 : -1; pans[j].hidden = i !== j; }); tl.style.setProperty('--a', i); };
  tabs.forEach((t, i) => { t.addEventListener('click', () => sel(i)); t.addEventListener('mouseenter', () => matchMedia('(hover:hover)').matches && sel(i)); });
  tl.addEventListener('keydown', e => { const i = tabs.findIndex(t => t.getAttribute('aria-selected') === 'true'); if (e.key === 'ArrowRight' || e.key === 'ArrowLeft') { const n = (i + (e.key === 'ArrowRight' ? 1 : 4)) % 5; sel(n); tabs[n].focus(); } });
}

// ================= scroll story (landing) =================
{
  const hdr0 = document.querySelector('.top'), root = document.documentElement;
  const setHdr = () => root.style.setProperty('--hdr', hdr0.offsetHeight + 'px'); setHdr(); addEventListener('resize', setHdr);
  // tone: the section crossing the middle of the screen decides dark or light
  const hero = document.querySelector('.c3d'), toned = [...document.querySelectorAll('[data-tone]')], osDark = matchMedia('(prefers-color-scheme: dark)');
  const pin = document.getElementById('pin'), lines = pin ? [...pin.querySelectorAll('.ln > span')] : [];
  if (pin) new IntersectionObserver((es, o) => es.forEach(e => { if (e.isIntersecting) { pin.classList.add('seen'); o.disconnect(); } }), { threshold: .3 }).observe(pin);
  const drift = [...document.querySelectorAll('[data-speed]')], band0 = document.querySelector('.band');
  if (band0 && !reducedMo) band0.classList.add('reveal');
  const clamp01 = v => Math.max(0, Math.min(1, v));
  let ticking = false, pinT = 0, pinP = 0, easing = false;
  // the headline eases toward the scroll position instead of jumping with each wheel step
  const ease = () => {
    pinP += (pinT - pinP) * .12;
    if (Math.abs(pinT - pinP) < .0005) pinP = pinT;
    const smooth = t => t * t * (3 - 2 * t);
    // first two lines leave upward one after the other; the last line stays
    lines.forEach((l, i) => { if (i < 2) l.style.setProperty('--y', (-140 * smooth(clamp01((pinP - i * .22) / .4))).toFixed(2) + '%'); });
    if (pinP !== pinT) requestAnimationFrame(ease); else easing = false;
  };
  const update = () => {
    ticking = false;
    const vh = innerHeight, mid = vh / 2;
    // dark sections only in dark mode; light mode stays light throughout
    if (toned.length) document.body.classList.toggle('dark', osDark.matches && toned.some(s => { const r = s.getBoundingClientRect(); return r.top <= mid && r.bottom >= mid; }));
    if (reducedMo) return;
    // opening screen eases back as you scroll away from it
    if (hero) { const r = hero.getBoundingClientRect(); hero.style.setProperty('--hx', clamp01(-r.top / Math.max(1, r.height)).toFixed(3)); }
    // parallax: each [data-speed] element drifts by its parent's distance from mid-screen (parent, so the drift never feeds back; smaller on phones)
    const k = innerWidth < 760 ? .5 : 1;
    drift.forEach(s => { const r = s.parentElement.getBoundingClientRect(); const off = (r.top + r.height / 2 - mid) * +s.dataset.speed * k; const cap = s.classList.contains('shot') ? 130 : 36; s.style.translate = `0 ${Math.max(-cap, Math.min(cap, off)).toFixed(1)}px`; });
    if (band0) { const r = band0.getBoundingClientRect(); band0.style.setProperty('--c', (12 + 70 * clamp01((vh - r.top) / (vh * .8))).toFixed(1) + '%'); }
  };
  const onScroll = () => { if (!ticking) { ticking = true; requestAnimationFrame(update); } };
  addEventListener('scroll', onScroll, { passive: true }); addEventListener('resize', onScroll); update();
  // lines use the CSS entrance once, then follow scroll
  lines.forEach(l => l.addEventListener('animationend', () => { l.style.animation = 'none'; }, { once: true }));
}

// ================= pop / slide reveals (all pages) =================
if (!reducedMo && 'IntersectionObserver' in window) {
  const RV = [['.sec-top .h-lg', 'up'], ['.sec-top .aside', 'right'], ['.mcp', 'up'],
    ['.bx', 'pop'], ['.rowlink', 'left'], ['.faq details', 'up'], ['.st-tabs button', 'up'], ['.pin .feed', 'up'],
    ['.who .shot', 'flip3d'], ['.giant', 'up'], ['.band', 'tilt'], ['.tgrid > *', 'pop'], ['.grid3 > *', 'pop'], ['.acc:not(.icard)', 'up'], ['.steps > *', 'left'], ['.person', 'pop'], ['.phead .txt', 'left'], ['.hero-card', 'pop']];
  // the 3D flip only plays on the way in; flipping cards back out while they are still half on screen looked glitchy
  const io = new IntersectionObserver(es => es.forEach(e => { if (e.target.dataset.rv === 'flip3d') { if (e.isIntersecting) { e.target.classList.add('on'); io.unobserve(e.target); } } else e.target.classList.toggle('on', e.isIntersecting); }), { rootMargin: '0px 0px -6% 0px', threshold: .12 });
  RV.forEach(([sel, kind]) => document.querySelectorAll(sel).forEach(el => {
    if (el.closest('.c3d')) return;
    el.classList.add('rv'); el.dataset.rv = kind;
    // siblings come in one after another
    const i = [...el.parentElement.children].filter(c => c.matches(sel)).indexOf(el);
    el.style.transitionDelay = (Math.max(0, i) % 5 * 90) + 'ms';
    io.observe(el);
  }));
}

// ================= smooth scrolling (Lenis, self-hosted in assets/) =================
if (!reducedMo && window.Lenis) {
  // sideways trackpad swipes are the browser's back/forward gesture: keep them away from Lenis so it can't swallow them
  addEventListener('wheel', e => { if (Math.abs(e.deltaX) > Math.abs(e.deltaY)) e.stopImmediatePropagation(); }, { capture: true, passive: true });
  window.lenis = new Lenis({ lerp: 0.1 });
  const raf = t => { lenis.raf(t); requestAnimationFrame(raf); };
  requestAnimationFrame(raf);
  // same-page links glide instead of jumping
  document.addEventListener('click', e => {
    const a = e.target.closest('a[href^="#"]');
    const el = a && a.getAttribute('href').length > 1 && document.getElementById(a.getAttribute('href').slice(1));
    if (el && el.tagName !== 'DETAILS') { e.preventDefault(); lenis.scrollTo(el, { offset: -90 }); history.pushState(null, '', a.getAttribute('href')); }
  });
}

// opening screen: stretch the name to the full width of the page
{
  const nm = document.getElementById('hxname');
  if (nm) {
    const fit = () => { const box = nm.parentElement; nm.style.fontSize = '100px'; nm.style.fontSize = (100 * box.clientWidth / nm.scrollWidth) + 'px'; };
    fit(); addEventListener('resize', fit); document.fonts && document.fonts.ready.then(fit);
  }
}

// ================= scroll-scrubbed story: Answers vs. work, What changes =================
// each section gets --p from 0 (top edge entering the bottom of the screen) to 1 (section centred), and its steps follow it both ways
if (!reducedMo) {
  const vs = document.getElementById('versus'), chg = document.getElementById('changes');
  const bot = vs ? [...vs.querySelectorAll('.vs:not(.do) li')] : [], ag = vs ? [...vs.querySelectorAll('.vs.do .run li')] : [];
  const bx = chg ? [...chg.querySelectorAll('.bx')] : [];
  const prog = el => { const r = el.getBoundingClientRect(), vh = innerHeight; return Math.max(0, Math.min(1, (vh - r.top) / (vh * .5 + r.height * .5))); };
  if (vs) { bot.forEach(l => l.classList.add('sc')); document.getElementById('replay').hidden = true; }
  let ticking = false;
  const scrub = () => {
    ticking = false;
    if (vs) {
      const p = prog(vs); vs.style.setProperty('--p', p.toFixed(3));
      bot.forEach((l, i) => l.classList.toggle('in', p > .15 + i * .1));
      ag.forEach((l, i) => l.classList.toggle('on', p > .45 + i * .12));
    }
    if (chg && !window.baManual?.()) {
      chg.style.setProperty('--p', prog(chg).toFixed(3));
      // desktop: the section is held on screen, flips follow how far you've scrolled through the hold;
      // phones: each card flips once it reaches the upper part of the screen, after its Before has been in view
      const pin = document.getElementById('chgpin'), held = pin.offsetHeight > chg.offsetHeight + 50;
      let flips;
      if (held) { const r = pin.getBoundingClientRect(), t = Math.max(0, Math.min(1, -r.top / Math.max(1, r.height - innerHeight))); flips = bx.map((b, i) => t > .2 + i * .22); }
      else flips = bx.map(b => { const r = b.getBoundingClientRect(); return r.top + r.height / 2 < innerHeight * .35; });
      bx.forEach((b, i) => b.classList.toggle('flip', flips[i]));
      const all = flips.every(Boolean);
      document.getElementById('ba2').dataset.state = 'scroll';
      const sw2 = chg.querySelector('.switch'); sw2.classList.toggle('after', all);
      sw2.querySelectorAll('button').forEach(b => b.setAttribute('aria-pressed', b.dataset.s === (all ? 'after' : 'before')));
    }
  };
  const onScroll = () => { if (!ticking) { ticking = true; requestAnimationFrame(scrub); } };
  addEventListener('scroll', onScroll, { passive: true }); addEventListener('resize', onScroll); scrub();
}

// services list: the preview follows the pointer within its row, on the side with room
document.querySelectorAll('.srow > summary').forEach(sm => {
  const pv = sm.querySelector('.sprev'); if (!pv) return;
  let lastX = 0;
  sm.addEventListener('pointermove', e => {
    const r = sm.getBoundingClientRect(), x = e.clientX - r.left;
    sm.style.setProperty('--mx', x + 'px');
    pv.classList.toggle('flipx', x > r.width - 300);
    sm.style.setProperty('--rz', Math.max(-6, Math.min(6, (e.clientX - lastX) * .4)) + 'deg'); lastX = e.clientX;
  });
});

// 3D tilt: a tile leans toward the pointer and a glare follows it (mouse only, off for reduced motion)
if (matchMedia('(hover: hover) and (pointer: fine)').matches && !matchMedia('(prefers-reduced-motion: reduce)').matches) {
  document.querySelectorAll('.belief4, .grid3 > a.tile, .hero-card').forEach(el => el.setAttribute('data-tilt', ''));
  document.querySelectorAll('[data-tilt]').forEach(el => {
    el.addEventListener('pointermove', e => {
      const r = el.getBoundingClientRect(), x = (e.clientX - r.left) / r.width, y = (e.clientY - r.top) / r.height;
      el.classList.add('tilting');
      el.style.setProperty('--tx', (x * 2 - 1).toFixed(3)); el.style.setProperty('--ty', (y * 2 - 1).toFixed(3));
      el.style.setProperty('--gx', (x * 100).toFixed(1) + '%'); el.style.setProperty('--gy', (y * 100).toFixed(1) + '%');
    });
    el.addEventListener('pointerleave', () => { el.classList.remove('tilting'); ['--tx', '--ty', '--gx', '--gy'].forEach(v => el.style.removeProperty(v)); });
  });
}

// Who we help: every card arrives from its own random side, turn and moment
document.querySelectorAll('.who .strew > .shot').forEach(c => {
  const r = (a, b) => a + Math.random() * (b - a), side = Math.random() < .5 ? -1 : 1;
  c.style.setProperty('--fx', (side * r(20, 90)).toFixed(0) + 'px'); c.style.setProperty('--fy', r(50, 130).toFixed(0) + 'px');
  c.style.setProperty('--frx', r(10, 32).toFixed(0) + 'deg'); c.style.setProperty('--fry', (side * r(6, 22)).toFixed(0) + 'deg');
  c.style.setProperty('--fd', r(0, .45).toFixed(2) + 's');
});
// background floor grid: still on purpose. Moving it every scroll frame repainted a huge 3D layer and made scrolling stutter
{ const floor = document.body.appendChild(Object.assign(document.createElement('div'), { className: 'bgfloor' })); floor.setAttribute('aria-hidden', 'true'); }

// sample scenario pages: each moment turns to "With us" once it reaches the lower part of the screen, and back on the way up
{ const mos = [...document.querySelectorAll('.mo')];
  if (mos.length) { const f = () => { const m = innerHeight * .62; mos.forEach(el => { const r = el.getBoundingClientRect(); el.classList.toggle('on', r.top + r.height * .35 < m); }); };
    addEventListener('scroll', f, { passive: true }); addEventListener('resize', f); f(); } }

// email links: many people have no mail app set up (and previews block mailto), so offer a choice instead of a dead click
{ let pop = null;
  const close = () => { if (pop) { pop.remove(); pop = null; } };
  document.addEventListener('click', e => {
    const a = e.target.closest('a[href^="mailto:"]');
    if (!a) { if (pop && !pop.contains(e.target)) close(); return; }
    e.preventDefault(); close();
    const u = new URL(a.href.replace('mailto:', 'http://x/?to=').replace('?subject', '&subject'));
    const to = u.searchParams.get('to'), sub = u.searchParams.get('subject') || '';
    const q = encodeURIComponent, opts = [
      ['Gmail', `https://mail.google.com/mail/?view=cm&fs=1&to=${q(to)}&su=${q(sub)}`],
      ['Outlook', `https://outlook.office.com/mail/deeplink/compose?to=${q(to)}&subject=${q(sub)}`],
      ['Mail app on this device', a.href],
      ['Copy address', null]];
    pop = document.createElement('div'); pop.className = 'mailpop'; pop.setAttribute('role', 'menu');
    pop.innerHTML = '<b>Email us with</b>' + opts.map(([t, h], i) => h ? `<a role="menuitem" href="${h}" ${i < 2 ? 'target="_blank" rel="noopener"' : ''}>${t}</a>` : `<button role="menuitem" type="button">${t}</button>`).join('');
    pop.querySelector('button').onclick = () => { (navigator.clipboard ? navigator.clipboard.writeText(to) : Promise.reject()).then(() => pop.querySelector('button').textContent = 'Copied ✓').catch(() => pop.querySelector('button').textContent = to); };
    pop.querySelectorAll('a').forEach(l => l.addEventListener('click', ev => { if (l.href.startsWith('mailto:')) { ev.preventDefault(); location.href = l.href; } setTimeout(close, 50); }));
    document.body.appendChild(pop);
    const r = a.getBoundingClientRect(), w = pop.offsetWidth, h = pop.offsetHeight;
    pop.style.left = Math.max(12, Math.min(innerWidth - w - 12, r.left)) + 'px';
    pop.style.top = (r.bottom + h + 12 < innerHeight ? r.bottom + 8 : r.top - h - 8) + 'px';
    pop.querySelector('a').focus();
  });
  addEventListener('keydown', e => { if (e.key === 'Escape') close(); });
  addEventListener('scroll', close, { passive: true });
}
// rotate the three workflow-trace routes across card backgrounds
document.querySelectorAll('.ftile,.shot .seam,.sprev').forEach((e, i) => e.style.setProperty('--flow', `var(--flow${i % 3})`));
