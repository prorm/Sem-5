/* CIE II Study OS — vanilla JS, no dependencies. */
(() => {
'use strict';
const root = document.documentElement;
root.classList.add('js');
const $ = (s, el = document) => el.querySelector(s);
const $$ = (s, el = document) => [...el.querySelectorAll(s)];
const store = {
  get(k, d) { try { const v = localStorage.getItem(k); return v == null ? d : JSON.parse(v); } catch { return d; } },
  set(k, v) { try { localStorage.setItem(k, JSON.stringify(v)); } catch {} }
};
const motionPreference = matchMedia('(prefers-reduced-motion: reduce)');
let reduced = motionPreference.matches;
motionPreference.addEventListener('change', e => { reduced = e.matches; });
const toastEl = $('#toast');
let toastTimer;
function toast(msg) {
  toastEl.textContent = msg; toastEl.hidden = false;
  clearTimeout(toastTimer); toastTimer = setTimeout(() => { toastEl.hidden = true; }, 2800);
}

/* ------------------------------------------------------------ theme + panic */
const themeBtn = $('#theme');
function syncTheme() {
  const dark = root.dataset.theme === 'dark';
  $('meta[name="theme-color"]').content = dark ? '#0a0a14' : '#eeeaff';
  themeBtn.title = dark ? 'Switch to light mode' : 'Switch to dark mode';
  themeBtn.setAttribute('aria-label', themeBtn.title);
}
syncTheme();
themeBtn.addEventListener('click', () => {
  const change = () => {
    if (root.dataset.theme === 'dark') delete root.dataset.theme;
    else root.dataset.theme = 'dark';
    store.set('cie2-theme', root.dataset.theme || 'light');
    syncTheme();
  };
  if (reduced || !document.startViewTransition) return change();
  document.startViewTransition(change);
});
const panicBtn = $('#panic');
function setPanic(on) {
  document.body.classList.toggle('panic', on);
  panicBtn.setAttribute('aria-pressed', String(on));
  store.set('cie2-panic', on);
}
panicBtn.addEventListener('click', () => {
  const on = panicBtn.getAttribute('aria-pressed') !== 'true';
  setPanic(on);
  toast(on ? 'Panic Mode on: only ★★★ topics, simulators and master answers.' : 'Panic Mode off: full guide restored.');
});
setPanic(store.get('cie2-panic', false));

/* ------------------------------------------------------------ router */
const home = $('#home');
const subjects = $$('.subject');
const switcher = $('#subject-switch');
const topPdf = $('#top-pdf');
const TAB_KEYS = ['plan', 'u3', 'u4', 'u5', 'cheat', 'cards', 'mocks'];
let current = null;

function pdfAvailable(code) {
  return Array.isArray(window.PDF_MANIFEST) && window.PDF_MANIFEST.includes(code);
}
function activateTab(section, key, focus) {
  if (!TAB_KEYS.includes(key)) key = 'plan';
  const tabs = $$('.tab', section);
  tabs.forEach(t => t.setAttribute('aria-selected', String(t.dataset.tab === key)));
  $$('.panel', section).forEach(p => p.classList.toggle('active', p.dataset.panel === key));
  moveInk(section);
  store.set('cie2-tab-' + section.dataset.code, key);
  store.set('cie2-last', section.dataset.code);
  const selected = tabs.find(t => t.dataset.tab === key);
  const nav = selected.parentElement;
  nav.scrollLeft = selected.offsetLeft - (nav.clientWidth - selected.offsetWidth) / 2;
  if (focus) selected.focus();
}
function moveInk(section) {
  const sel = $('.tab[aria-selected="true"]', section);
  const ink = $('.tab-ink', section);
  if (!sel || !ink) return;
  ink.style.width = sel.offsetWidth + 'px';
  ink.style.transform = `translateX(${sel.offsetLeft}px)`;
}
function show(code, tab, anchor) {
  const section = code && $(`#subject-${code.toLowerCase()}`);
  home.hidden = !!section;
  subjects.forEach(s => { s.hidden = s !== section; });
  current = section ? code : null;
  switcher.value = current || '';
  document.body.dataset.subject = current || '';
  if (section) {
    root.style.setProperty('--subject', getComputedStyle(section).getPropertyValue('--accent'));
    topPdf.hidden = false;
    topPdf.href = window.PDF_FILES[code];
    topPdf.dataset.code = code;
    activateTab(section, TAB_KEYS.includes(tab) ? tab : store.get('cie2-tab-' + code, 'plan'));
    document.title = `${code} · CIE II Study OS`;
  } else {
    root.style.removeProperty('--subject');
    topPdf.hidden = true;
    const last = subjects.find(el => el.dataset.code === store.get('cie2-last'));
    if (last) {
      $('#start').href = '#/' + last.dataset.code;
      $('#start span').textContent = 'Resume ' + last.dataset.code;
      $('#start').title = $('h2', last).textContent;
    }
    document.title = 'CIE II Study OS · Semester 5';
  }
  if (anchor) {
    const target = document.getElementById(anchor);
    if (target) requestAnimationFrame(() => target.scrollIntoView({ behavior: reduced ? 'auto' : 'smooth', block: 'start' }));
  } else {
    const resume = section && !tab && $('.tab[aria-selected=true]', section).dataset.tab !== 'plan';
    window.scrollTo({ top: resume ? panelTop(section) : 0, behavior: 'auto' });
  }
}
function panelTop(section) {
  // Measure the active panel; unlike the sticky tabs, it stays in document flow.
  return $('.panel.active',section).getBoundingClientRect().top + window.scrollY -
    $('.tabs',section).offsetHeight - $('#top').offsetHeight;
}
function route() {
  const h = decodeURIComponent(location.hash.slice(1));
  let m;
  if ((m = h.match(/^\/([A-Z0-9]+)(?:\/(\w+))?$/))) return show(m[1], m[2]);
  if ((m = h.match(/^t-([a-z0-9]+)-(.+)$/))) {
    const target = document.getElementById(h);
    if (target) {
      const panel = target.closest('.panel');
      return show(m[1].toUpperCase(), panel?.dataset.panel, h);
    }
  }
  if ((m = h.match(/^(mock|sim)-/))) {
    const target = document.getElementById(h);
    const section = target?.closest('.subject');
    if (section) return show(section.dataset.code, target.closest('.panel')?.dataset.panel, h);
  }
  if (h === 'subjects' || h === 'insight') {
    if (current || document.body.dataset.subject === undefined) show(null);
    if (h === 'insight') $('.intel-box').open = true;
    const destination = document.getElementById(h);
    destination.scrollIntoView({behavior: reduced ? 'auto' : 'smooth'});
    return;
  }
  show(null);
}
window.addEventListener('hashchange', () => {
  const crossPage = current ? location.hash === '#/' : /^#\/[A-Z0-9]+/.test(location.hash);
  if (!crossPage || reduced || !document.startViewTransition) return route();
  document.startViewTransition(route);
});
document.addEventListener('click', e => {
  const link = e.target.closest('a[href^="#"]');
  if (!link || link.hasAttribute('download') || e.ctrlKey || e.metaKey || e.shiftKey || e.altKey) return;
  // Intercept the browser's immediate fragment jump so the scene scrubs
  // naturally when a library shortcut is used. History still works normally.
  if (link.hash === '#subjects' || link.hash === '#insight') {
    e.preventDefault();
    if (link.hash !== location.hash) history.pushState(null, '', link.hash);
    route();
  } else if (link.hash === location.hash) {
    e.preventDefault();
    route();
  }
});
switcher.addEventListener('change', () => { location.hash = switcher.value ? `#/${switcher.value}/plan` : '#/'; });
subjects.forEach(section => {
  const code = section.dataset.code;
  $$('.tab', section).forEach((tab, i, all) => {
    tab.addEventListener('click', () => { history.replaceState(null, '', `#/${code}/${tab.dataset.tab}`); activateTab(section, tab.dataset.tab); window.scrollTo({ top: panelTop(section), behavior: reduced ? 'auto' : 'smooth' }); });
    tab.addEventListener('keydown', e => {
      if (e.key !== 'ArrowRight' && e.key !== 'ArrowLeft') return;
      const next = all[(i + (e.key === 'ArrowRight' ? 1 : all.length - 1)) % all.length];
      e.preventDefault();
      history.replaceState(null, '', '#/' + code + '/' + next.dataset.tab);
      activateTab(section, next.dataset.tab, true);
    });
  });
});
window.addEventListener('resize', () => { if (current) moveInk($(`#subject-${current.toLowerCase()}`)); });

/* ------------------------------------------------------------ mastery + readiness */
let mastered = new Set(store.get('cie2-master-v1', []));
function updateReadiness() {
  const all = $$('[data-master]');
  const complete = all.filter(box => mastered.has(box.dataset.master)).length;
  $('#total-ready').textContent = complete + ' / ' + all.length + ' topics mastered';
  $('.overall i').style.width = (100 * complete / all.length) + '%';
  $$('[data-ring]').forEach(ring => {
    const code = ring.dataset.ring;
    const section = $(`#subject-${code.toLowerCase()}`);
    const total = +section.dataset.total;
    const done = $$('[data-master]', section).filter(c => mastered.has(c.dataset.master)).length;
    const pct = total ? Math.round(done / total * 100) : 0;
    $('.fill', ring).style.strokeDashoffset = String(106.8 * (1 - pct / 100));
    $('span', ring).textContent = pct + '%';
    const head = ring.closest('.readiness');
    if (head) {
      $('.ready-text', head).textContent = `${done} of ${total} topics locked in`;
      $('.bar i', head).style.width = pct + '%';
    }
  });
  subjects.forEach(section => {
    const code = section.dataset.code;
    const must = JSON.parse(section.dataset.must);
    const left = must.filter(t => !mastered.has(`${code}:${t}`)).length;
    const el = $(`[data-must-left="${code}"]`);
    if (el) {
      el.textContent = left;
      el.nextSibling.textContent = left === 1 ? ' high-priority topic left' : ' high-priority topics left';
    }
  });
}
$$('[data-master]').forEach(box => {
  box.checked = mastered.has(box.dataset.master);
  box.addEventListener('change', () => {
    if (box.checked) mastered.add(box.dataset.master); else mastered.delete(box.dataset.master);
    store.set('cie2-master-v1', [...mastered]);
    updateReadiness();
    if (box.checked) {
      celebrate(box);
      const unit = box.closest('.unit');
      const all = $$('[data-master]', unit);
      if (all.every(b => b.checked)) toast(`${$('.unit-title .pill', unit).textContent} complete. Calm, steady progress ✓`);
    }
  });
});
updateReadiness();
let coldDone = new Set(store.get('cie2-cold-v1', []));
$$('[data-cold]').forEach(box => {
  box.checked = coldDone.has(box.dataset.cold);
  box.addEventListener('change', () => {
    if (box.checked) coldDone.add(box.dataset.cold); else coldDone.delete(box.dataset.cold);
    store.set('cie2-cold-v1', [...coldDone]);
  });
});

/* ------------------------------------------------------------ master-answer blur, answers, copy */
$$('.ma-blur').forEach(btn => btn.addEventListener('click', () => {
  const sheet = btn.closest('.ma-sheet');
  const on = !sheet.classList.contains('blind');
  sheet.classList.toggle('blind', on);
  btn.setAttribute('aria-pressed', String(on));
  btn.textContent = on ? 'Reveal answer' : 'Practice blind';
}));
function setAnswer(box, shown) {
  const button = $('button', box);
  box.dataset.open = String(shown);
  button.setAttribute('aria-expanded', String(shown));
  button.textContent = shown ? 'Hide answer' : 'Tap to reveal';
  $('.answer-content', box).inert = !shown;
}
$$('.answer').forEach(box => {
  setAnswer(box, false);
  $('button', box).addEventListener('click', () => setAnswer(box, box.dataset.open !== 'true'));
});
$$('.copy').forEach(button => button.addEventListener('click', async () => {
  const source = document.getElementById(button.dataset.source);
  const blocks = $$('code', source);
  const code = blocks.map(b => b.textContent.trimEnd()).join('\n');
  try { await navigator.clipboard.writeText(code); button.textContent = 'Copied'; }
  catch {
    const range = document.createRange();
    range.setStartBefore(blocks[0].firstChild); range.setEndAfter(blocks[blocks.length - 1].lastChild);
    const sel = getSelection(); sel.removeAllRanges(); sel.addRange(range);
    button.textContent = 'Text selected';
  }
  setTimeout(() => { button.textContent = 'Copy code'; }, 1600);
}));

/* ------------------------------------------------------------ step-through simulators */
function pulse(group) {
  if (reduced) return;
  const path = $('path', group);
  const svg = group.ownerSVGElement;
  const len = path.getTotalLength();
  const dot = document.createElementNS('http://www.w3.org/2000/svg', 'circle');
  dot.setAttribute('r', '5'); dot.setAttribute('class', 'pulse');
  svg.appendChild(dot);
  const t0 = performance.now(), dur = 950;
  (function frame(now) {
    const k = Math.min(1, (now - t0) / dur);
    const e = k < .5 ? 2 * k * k : 1 - Math.pow(-2 * k + 2, 2) / 2;
    const p = path.getPointAtLength(len * e);
    dot.setAttribute('cx', p.x); dot.setAttribute('cy', p.y);
    if (k < 1) requestAnimationFrame(frame); else dot.remove();
  })(t0);
}
function initSim(fig) {
  const data = JSON.parse($('.sim-data', fig).textContent);
  const svg = $('svg', fig), stage = $('.sim-stage', fig), pop = $('.sim-pop', fig);
  const cap = $('.sim-cap', fig), count = $('.sim-count', fig), playBtn = $('[data-act="play"]', fig);
  const el = id => $(`[data-id="${id}"]`, svg);
  const n = data.steps.length;
  const showIds = new Set(data.steps.flatMap(s => s.show));
  const original = {};
  data.steps.forEach(s => Object.keys(s.label).forEach(id => { original[id] = $('.nt', el(id)).textContent; }));
  let i = -1, timer = null;
  fig.classList.add('armed');
  function render() {
    const shown = new Set(), marks = {}, labels = { ...original };
    for (let k = 0; k <= i; k++) {
      data.steps[k].show.forEach(id => shown.add(id));
      Object.assign(marks, data.steps[k].mark);
      Object.assign(labels, data.steps[k].label);
    }
    showIds.forEach(id => el(id)?.classList.toggle('sim-hide', !shown.has(id)));
    $$('.sn', svg).forEach(g => g.classList.remove('active', 'run', 'lost', 'warn'));
    $$('.se', svg).forEach(g => g.classList.remove('flow'));
    Object.entries(marks).forEach(([id, cls]) => { if (cls) el(id)?.classList.add(cls); });
    Object.entries(labels).forEach(([id, text]) => { $('.nt', el(id)).textContent = text; });
    const step = data.steps[i];
    if (step) {
      step.on.forEach(id => el(id)?.classList.add('active'));
      step.flow.forEach(id => { const g = el(id); if (g) { g.classList.add('flow'); pulse(g); } });
    }
    cap.textContent = step ? step.c : data.intro;
    cap.classList.remove('tick'); void cap.offsetWidth; cap.classList.add('tick');
    count.textContent = `${Math.max(i + 1, 0)} / ${n}`;
    let jumpOn = null;
    data.jumps.forEach((j, k) => { if (i >= j.at) jumpOn = k; });
    $$('.sim-jump', fig).forEach((b, k) => b.setAttribute('aria-pressed', String(k === jumpOn)));
  }
  function stop() { clearInterval(timer); timer = null; playBtn.textContent = '▶ Play'; }
  function advance() { if (i >= n - 1) { stop(); return false; } i++; render(); return true; }
  function play() {
    if (timer) return stop();
    if (i >= n - 1) i = -1;
    playBtn.textContent = '⏸ Pause';
    advance();
    timer = setInterval(() => { if (!advance()) stop(); }, reduced ? 3200 : 2500);
  }
  $('[data-act="step"]', fig).addEventListener('click', () => { stop(); advance(); });
  $('[data-act="reset"]', fig).addEventListener('click', () => { stop(); i = -1; render(); });
  playBtn.addEventListener('click', play);
  $$('.sim-jump', fig).forEach(b => b.addEventListener('click', () => {
    stop(); i = +b.dataset.at; render();
    if (b.dataset.play === '1') { playBtn.textContent = '⏸ Pause'; timer = setInterval(() => { if (!advance()) stop(); }, reduced ? 3200 : 2500); }
  }));
  function role(g) {
    const [name, text] = data.roles[g.dataset.id];
    const r = g.getBoundingClientRect(), s = stage.getBoundingClientRect();
    pop.innerHTML = '';
    const b = document.createElement('b'); b.textContent = name;
    pop.append(b, document.createTextNode(text));
    pop.hidden = false;
    const left = Math.min(Math.max(r.left - s.left + r.width / 2 - 130, 0), s.width - 272);
    pop.style.left = left + 'px';
    pop.style.top = (r.bottom - s.top + 8) + 'px';
    clearTimeout(pop._t); pop._t = setTimeout(() => { pop.hidden = true; }, 4200);
  }
  $$('.sn', svg).forEach(g => {
    g.addEventListener('click', () => role(g));
    g.addEventListener('keydown', e => { if (e.key === 'Enter' || e.key === ' ') { e.preventDefault(); role(g); } });
  });
  render();
}
const STREAM_CAPS = {
  append: ['Append mode: a running count is never final, so Spark rejects this query (AnalysisException). Add a window + withWatermark() to use Append.'],
  update: ['T1 — Update: cat = 1 and dog = 2 are new, so both rows go to the sink.',
           'T2 — Update: only cat (now 2) and owl (new) changed → 2 rows written; dog is skipped.',
           'T3 — Update: dog = 3 and owl = 2 changed → 2 rows written.'],
  complete: ['T1 — Complete: the whole result table (2 rows) is written.',
             'T2 — Complete: all 3 rows are rewritten, even unchanged dog = 2.',
             'T3 — Complete: all 3 rows again. Fine for small aggregates; heavy for big ones.']
};
function initStream(fig) {
  const trigs = $$('.trig', fig), cap = $('.sim-cap', fig), count = $('.sim-count', fig), playBtn = $('[data-act="play"]', fig);
  let t = 0, timer = null;
  fig.classList.add('armed');
  function render() {
    const mode = fig.dataset.mode;
    trigs.forEach((el, k) => { el.classList.toggle('shown', k < t); el.classList.toggle('now', k === t - 1); });
    $('.qm', fig).textContent = `"${mode}"`;
    $$('.mode', fig).forEach(b => b.setAttribute('aria-pressed', String(b.dataset.mode === mode)));
    const caps = STREAM_CAPS[mode];
    cap.textContent = t === 0 ? 'Pick a mode, then press Step → to fire triggers. Highlighted result rows changed in that trigger.' : caps[Math.min(t - 1, caps.length - 1)];
    count.textContent = `${t} / 3`;
  }
  function stop() { clearInterval(timer); timer = null; playBtn.textContent = '▶ Play'; }
  function advance() { if (t >= 3) { stop(); return false; } t++; render(); return true; }
  $$('.mode', fig).forEach(b => b.addEventListener('click', () => { fig.dataset.mode = b.dataset.mode; render(); }));
  $('[data-act="step"]', fig).addEventListener('click', () => { stop(); advance(); });
  $('[data-act="reset"]', fig).addEventListener('click', () => { stop(); t = 0; render(); });
  playBtn.addEventListener('click', () => {
    if (timer) return stop();
    if (t >= 3) t = 0;
    playBtn.textContent = '⏸ Pause'; advance();
    timer = setInterval(() => { if (!advance()) stop(); }, 2600);
  });
  render();
}
$$('.sim').forEach(fig => (fig.classList.contains('stream-sim') ? initStream : initSim)(fig));

/* ------------------------------------------------------------ flashcards */
$$('.deck').forEach(deckEl => {
  const code = deckEl.dataset.deck;
  const cards = JSON.parse($('.deck-data', deckEl).textContent);
  const card = $('.flip-card', deckEl), front = $('.front', card), back = $('.back', card);
  const key = 'cie2-locked-' + code;
  let locked = new Set(store.get(key, []));
  let order = cards.map((_, k) => k), pos = 0;
  function render() {
    if (front.childElementCount && !reduced) {
      card.parentElement.animate([
        {transform:'translateX(16px) rotate(1deg)',opacity:.45},
        {transform:'none',opacity:1}
      ], {duration:420,easing:'cubic-bezier(.2,.85,.2,1)'});
    }
    const k = order[pos], c = cards[k];
    card.classList.remove('flipped');
    card.classList.toggle('is-locked', locked.has(k));
    front.innerHTML = `<small>${c.t} · card ${pos + 1} of ${order.length}</small><span>${c.f}</span><small style="color:var(--muted)">tap / Space to flip</small>`;
    back.innerHTML = `<small>${locked.has(k) ? 'Locked in ✓' : 'Answer'}</small><span>${c.b}</span>`;
    $('.deck-count', deckEl).textContent = `${pos + 1} / ${order.length}`;
    $('.deck-locked', deckEl).textContent = `${locked.size} / ${cards.length} locked in`;
  }
  const act = {
    flip() { card.classList.toggle('flipped'); },
    next() { pos = (pos + 1) % order.length; render(); },
    prev() { pos = (pos - 1 + order.length) % order.length; render(); },
    fuzzy() {
      const k = order.splice(pos, 1)[0];
      locked.delete(k); store.set(key, [...locked]);
      order.splice(Math.min(pos + 3, order.length), 0, k);
      if (pos >= order.length) pos = 0;
      render(); toast('Re-queued: you will see it again in 3 cards.');
    },
    lock() { celebrate($('[data-deck-act=lock]',deckEl)); locked.add(order[pos]); store.set(key, [...locked]); card.classList.add('is-locked'); setTimeout(act.next, reduced ? 0 : 280); },
    shuffle() { for (let k = order.length - 1; k > 0; k--) { const j = Math.floor(Math.random() * (k + 1)); [order[k], order[j]] = [order[j], order[k]]; } pos = 0; render(); },
    restart() { order = cards.map((_, k) => k); pos = 0; render(); }
  };
  card.addEventListener('click', act.flip);
  $$('[data-deck-act]', deckEl).forEach(b => b.addEventListener('click', () => act[b.dataset.deckAct]()));
  document.addEventListener('keydown', e => {
    if (!deckEl.closest('.panel').classList.contains('active') || deckEl.closest('.subject').hidden) return;
    if (/INPUT|SELECT|TEXTAREA|BUTTON/.test(document.activeElement.tagName) && document.activeElement !== card) return;
    const map = { ' ': 'flip', ArrowRight: 'next', ArrowLeft: 'prev', f: 'fuzzy', l: 'lock' };
    if (map[e.key]) { e.preventDefault(); act[map[e.key]](); }
  });
  render();
});

/* ------------------------------------------------------------ mocks */
$$('.paper').forEach(paper => {
  const timerEl = $('.timer', paper), clock = $('.clock', timerEl);
  let left = 3600, tick = null;
  const fmt = s => `${String(Math.floor(s / 60)).padStart(2, '0')}:${String(s % 60).padStart(2, '0')}`;
  $$('[data-timer]', timerEl).forEach(b => b.addEventListener('click', () => {
    if (b.dataset.timer === 'reset') { clearInterval(tick); tick = null; left = 3600; clock.textContent = fmt(left); timerEl.classList.remove('low'); $('[data-timer="start"]', timerEl).textContent = 'Start 60-min timer'; return; }
    if (tick) { clearInterval(tick); tick = null; b.textContent = 'Resume'; return; }
    b.textContent = 'Pause';
    tick = setInterval(() => {
      left--; clock.textContent = fmt(left);
      if (left <= 300) timerEl.classList.add('low');
      if (left <= 0) { clearInterval(tick); tick = null; toast('Time! Pens down — open the marking scheme and score yourself.'); }
    }, 1000);
  }));
  let mcq = 0;
  $$('.mcq', paper).forEach(q => $$('.mcq-opt', q).forEach(opt => opt.addEventListener('click', () => {
    if (q.dataset.done) return;
    q.dataset.done = '1';
    const ok = opt.dataset.ok === '1';
    opt.classList.add(ok ? 'right' : 'wrong');
    if (!ok) $$('.mcq-opt', q).find(o => o.dataset.ok === '1').classList.add('right');
    $('.mcq-why', q).hidden = false;
    if (ok) mcq++;
    score();
  })));
  function score() {
    const groups = $$('.key-q', paper).map(g => ({ g, s: $$('input:checked', g).reduce((a, c) => a + +c.dataset.m, 0) }));
    groups.forEach(({ g, s }) => { $('.gscore', g).textContent = s ? `${s} marks` : ''; g.classList.remove('best'); });
    const best = [...groups].sort((a, b) => b.s - a.s).slice(0, 2).filter(x => x.s > 0);
    best.forEach(x => x.g.classList.add('best'));
    const total = mcq + best.reduce((a, x) => a + x.s, 0);
    $('.score', paper).textContent = `${total} / 30`;
    $('.meter i', paper).style.width = Math.min(100, total / 30 * 100) + '%';
    if (total >= 27 && !paper.dataset.cheered) { paper.dataset.cheered = '1'; toast('27+ / 30 — that is full-marks territory. ✓'); }
  }
  $$('.checklist input', paper).forEach(c => c.addEventListener('change', score));
});

/* ------------------------------------------------------------ PDF download + single-subject print fallback */
function printSubject(code) {
  const section = $(`#subject-${code.toLowerCase()}`);
  const opened = $$('details:not([open])', section);
  opened.forEach(d => { d.open = true; });
  $$('.answer', section).forEach(b => setAnswer(b, true));
  $$('.ma-sheet.blind', section).forEach(s => s.classList.remove('blind'));
  document.body.classList.add('print-single-subject');
  section.classList.add('print-target');
  const done = () => {
    document.body.classList.remove('print-single-subject');
    section.classList.remove('print-target');
    opened.forEach(d => { d.open = false; });
    window.removeEventListener('afterprint', done);
  };
  window.addEventListener('afterprint', done);
  (document.fonts ? document.fonts.ready : Promise.resolve()).then(() => window.print());
}
document.addEventListener('click', e => {
  const quick = e.target.closest('.lm-link');
  if (quick && !(Array.isArray(window.LASTMIN_MANIFEST) && window.LASTMIN_MANIFEST.includes(quick.dataset.code))) {
    e.preventDefault();
    toast('The last-minute PDF is not next to this file — open the deployed site or run build.bat.');
    return;
  }
  const link = e.target.closest('.pdf-link');
  if (!link) return;
  const code = link.dataset.code || current;
  if (!code) return;
  if (!pdfAvailable(code)) {
    e.preventDefault();
    toast('PDF folder not found next to this file — opening a clean print of this subject instead.');
    if (current !== code) location.hash = `#/${code}/plan`;
    setTimeout(() => printSubject(code), 350);
  }
});

/* ------------------------------------------------------------ scroll reveal */
if (!reduced && 'IntersectionObserver' in window) {
  const io = new IntersectionObserver(entries => entries.forEach(en => {
    if (en.isIntersecting) { en.target.classList.add('in'); io.unobserve(en.target); }
  }), { rootMargin: '0px 0px -8% 0px' });
  $$('.plan-block, .sheet-block, .act, .sim, .ma-sheet, .classic-topic, .paper').forEach(el => { el.classList.add('reveal'); io.observe(el); });
  window.addEventListener('beforeprint', () => $$('.reveal').forEach(el => el.classList.add('in')));
}

/* A short burst follows a real mastery action. */
function celebrate(control) {
  if (reduced || !control.animate) return;
  const bounds = control.getBoundingClientRect();
  for (let i = 0; i < 14; i++) {
    const dot = document.createElement('i');
    const color = ['#ac8aff','#59e2ff','#7bffd2','#ff99cf'][i % 4];
    dot.style.cssText = 'position:fixed;pointer-events:none;z-index:40;width:5px;height:8px;border-radius:2px;background:' + color;
    dot.style.left = bounds.left + bounds.width / 2 + 'px';
    dot.style.top = bounds.top + bounds.height / 2 + 'px';
    document.body.append(dot);
    const x = 72 * Math.cos(2.4*i), y = -24 - (i%5)*13;
    const burst = dot.animate([
      {transform:'scale(.3)'},
      {transform:`translate(${x*.8}px,${y}px) rotate(120deg)`,offset:.5},
      {transform:`translate(${x}px,${y+38}px) rotate(240deg)`,opacity:0}
    ],{duration:580+i*12,easing:'ease-out'});
    burst.onfinish = () => dot.remove();
  }
}

/* Subject layouts share links and progress, including across reloads. */
const grid = $('.card-grid');
const views = $$('.views button');
function layout(list) {
  grid.classList.toggle('list',list);
  views.forEach((b,i) => b.setAttribute('aria-pressed',String(i === Number(list))));
}
layout(store.get('cie2-list', false));
views.forEach((button,i) => button.onclick = () => {
  if (button.getAttribute('aria-pressed') === 'true') return;
  const items = $$('.subject-card');
  const before = items.map(card => card.getBoundingClientRect());
  layout(!!i);
  store.set('cie2-list',!!i);
  if (reduced) return;
  const after = items.map(card => card.getBoundingClientRect());
  items.forEach((card,n) => {
    const x = before[n].x - after[n].x, y = before[n].y - after[n].y;
    card.animate([{transform:`translate(${x}px,${y}px) scale(.94)`,opacity:.35},{transform:'none',opacity:1}],
      {duration:380,delay:n*25,fill:'backwards',easing:'cubic-bezier(.18,.85,.2,1)'});
  });
});
for (const card of $$('.subject-card')) {
  card.onpointermove = event => {
    if (reduced || event.pointerType === 'touch') return;
    const rect = card.getBoundingClientRect();
    card.style.setProperty('--x', event.clientX - rect.x + 'px');
    card.style.setProperty('--y', event.clientY - rect.y + 'px');
  };
}

/* Local search uses the rendered topics as its index. */
const finder = $('#finder'), query = $('input',finder), results = $('.results',finder);
const entries = subjects.flatMap(section => {
  const code = section.dataset.code, name = $('h2',section).textContent;
  const topics = $$('.topic[id]',section).map(el => ({
    title: $('h4',el).textContent, caption: code + ' · Unit ' + el.closest('.panel').dataset.panel.slice(1),
    href:'#' + el.id, priority: el.dataset.stars === '3'
  }));
  return [{title:name,caption:code,href:'#/'+code+'/plan',subject:true}, ...topics];
});
function search() {
  const words = query.value.trim().toLowerCase().split(/\s+/);
  results.replaceChildren();
  for (const item of entries) {
    if (!words[0] && !item.subject) continue;
    if (document.body.classList.contains('panic') && !item.priority && !item.subject) continue;
    const haystack = (item.caption + ' ' + item.title).toLowerCase();
    if (!words.every(word => haystack.includes(word))) continue;
    const link = document.createElement('a'), info = document.createElement('small');
    info.textContent = item.caption;
    link.append(info, item.title);
    link.href = item.href;
    link.onclick = () => finder.close();
    results.append(link);
  }
  if (!results.children.length) {
    const p = document.createElement('p');
    p.textContent = document.body.classList.contains('panic') ?
      'No matches in Panic Mode. Turn it off to search all topics.' : 'No matches. Try a subject code or another topic.';
    results.append(p);
  }
  results.scrollTop = 0;
}
$('#search').onclick = () => {
  query.value = '';
  search();
  finder.showModal();
  query.focus();
};
$('.query button').onclick = () => finder.close();
finder.onclick = e => { if (e.target === finder) finder.close(); };
query.oninput = search;
finder.onkeydown = e => {
  const links = $$('a',results);
  if (!links.length) return;
  if (e.key === 'Enter' && e.target === query) { e.preventDefault(); links[0].click(); }
  if (e.key === 'ArrowDown' || e.key === 'ArrowUp') {
    e.preventDefault();
    const next = links.indexOf(e.target) + (e.key === 'ArrowDown' ? 1 : -1);
    (links[next] || query).focus();
  }
};
document.addEventListener('keydown',e => {
  if ((e.ctrlKey || e.metaKey) && e.key.toLowerCase() === 'k') {
    e.preventDefault();
    if (finder.open) finder.close(); else $('#search').click();
  }
});

route();
})();
