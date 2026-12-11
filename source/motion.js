/* The semester rail and the study desk use normal document scrolling.
   Keep measurements separate from transforms so scrubbing works in reverse. */
(() => {
  const get = s => document.querySelector(s);
  const home = get('#home'), stage = get('.opening'), library = get('.launchpad');
  const sequence = get('.sequence');
  const ticker = get('.ticker'), motion = matchMedia('(prefers-reduced-motion: reduce)');
  const cube = get('#crystal'), pause = get('#motion');
  const intro = get('.intro');
  const items = [...library.querySelectorAll('.subject-card')];
  const cap = n => Math.min(1, Math.max(0, n));
  const track = ticker.firstElementChild;
  track.append(...[...track.children].map(el => el.cloneNode(true)));
  ticker.append(track.cloneNode(true));
  let frame = 0, lastTravel = -1;
  function paint() {
    frame = 0;
    const animate = !motion.matches && !pause.classList.contains('paused');
    document.body.classList.toggle('still', !animate);
    if (home.hidden) {
      const reading = Math.max(1, document.documentElement.scrollHeight - innerHeight);
      document.body.style.setProperty('--read',cap(scrollY / reading));
      return;
    }
    const height = innerHeight;
    const length = sequence.offsetHeight - stage.offsetHeight;
    const travel = animate ? cap((scrollY - 24) / (length || stage.offsetHeight)) : 0;
    const reveal = animate ? cap((height - library.getBoundingClientRect().top) / (height*.48)) : 1;
    const top = library.offsetTop - scrollY;
    const rects = items.map(el => el.offsetTop + top);
    if (travel !== lastTravel) {
      const step = cap((travel - .04) / .84);
      const shift = step*step*(3-2*step);
      stage.style.setProperty('--travel',travel);
      stage.style.setProperty('--shift',shift);
      intro.inert = length > 0 && shift > .60;
      cube.dispatchEvent(new CustomEvent('scrub', {detail:travel}));
      lastTravel = travel;
    }
    library.style.setProperty('--reveal',reveal);
    items.forEach((el,i) => {
      const local = cap((height - rects[i]) / Math.min(235,height*.28));
      const amount = animate ? 1 - (1-local)**3 : 1;
      el.style.setProperty('--enter',amount);
    });
  }
  function invalidate() { if (!frame) frame = requestAnimationFrame(paint); }
  window.addEventListener('scroll',invalidate,{passive:true});
  window.addEventListener('resize',invalidate);
  motion.addEventListener('change', invalidate);
  pause.addEventListener('click',invalidate);
  const observer = new ResizeObserver(invalidate);
  observer.observe(document.body);
  observer.observe(library);
  observer.observe(sequence);
  new MutationObserver(invalidate).observe(home,{attributes:true,attributeFilter:['hidden']});
  paint();

  // Store an absolute deadline so sleeping tabs and reloads don't stretch sessions.
  const duration = 25*60;
  const run = get('#run-clock'), reset = get('#reset-clock'), mini = get('#mini-clock');
  const digits = [...document.querySelectorAll('.digits b')];
  let end = 0, left = duration, interval = 0;
  try {
    const saved = JSON.parse(localStorage.getItem('cie2-focus'));
    if (saved && Number.isFinite(saved.end) && saved.left >= 0 && saved.left <= duration) {
      end = saved.end;
      left = saved.left;
    }
  } catch {}
  function save() {
    try { localStorage.setItem('cie2-focus',JSON.stringify({end,left})); } catch {}
  }
  function render() {
    if (end) {
      left = Math.max(0, Math.ceil((end-Date.now())/1000));
      if (!left) {
        end=0;
        save();
        clearInterval(interval);
        interval=0;
      }
    }
    const display = Math.floor(left/60).toString().padStart(2,'0') + ':' + String(left%60).padStart(2,'0');
    const label = left ? (end ? 'Pause' : left===duration ? 'Start' : 'Resume') + ' focus timer' : 'Start another session';
    if (run.title === label && mini.textContent === (left ? display : 'Done')) return;
    run.setAttribute('aria-label', label);
    run.title = label;
    mini.title = label;
    mini.setAttribute('aria-label',label+', '+display+' remaining');
    mini.hidden = left === duration && !end;
    mini.textContent = left ? display : 'Done';
    get('.digits').setAttribute('aria-label',display+' remaining');
    run.classList.toggle('active',!!end);
    get('.focus-label span').textContent = left ? 'Focus timer' : 'Time for a break';
    digits.forEach((el,i) => {
      const digit=display[i+(i>1?1:0)];
      if (el.textContent === digit) return;
      el.textContent = digit;
      if (!motion.matches && !home.hidden && el.animate) {
        el.animate([{transform:'perspective(240px) rotateX(-85deg)',opacity:.35},{transform:'none',opacity:1}],
          {duration:340,easing:'cubic-bezier(.2,.8,.35,1)'});
      }
    });
  }
  function sync() {
    clearInterval(interval);
    render();
    if (end) interval=setInterval(render,500);
    save();
  }
  function toggle() {
    render();
    if (end) end = 0;
    else {
      if (!left) left = duration;
      end = Date.now()+left*1000;
    }
    sync();
  }
  run.onclick = mini.onclick = toggle;
  reset.onclick = () => {left=duration;end=0;sync()};
  document.addEventListener('visibilitychange',render);
  sync();
})();
