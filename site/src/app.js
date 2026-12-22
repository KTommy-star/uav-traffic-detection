/* uav-traffic-detection project page — interactions (no dependencies).
   Theme cycle, motion pause, scroll progress, scroll reveal, count-up,
   nav scroll-spy, CI calculator (same formula as congestion.py), OS tabs, copy. */
(function () {
  'use strict';
  var root = document.documentElement;
  var reduce = window.matchMedia('(prefers-reduced-motion: reduce)');

  /* ---------------- theme: auto -> light -> dark ---------------- */
  var THEMES = ['auto', 'light', 'dark'];
  var THEME_LABEL = { auto: '主题：自动', light: '主题：浅色', dark: '主题：深色' };
  var themeBtn = document.getElementById('themeBtn');
  function currentTheme() {
    try {
      var t = localStorage.getItem('uav-theme');
      return THEMES.indexOf(t) >= 0 ? t : 'auto';
    } catch (e) { return 'auto'; }
  }
  function applyTheme(t, fromClick) {
    if (t === 'light' || t === 'dark') root.setAttribute('data-theme', t);
    else if (fromClick) root.removeAttribute('data-theme');
    if (themeBtn) {
      themeBtn.textContent = THEME_LABEL[t];
      themeBtn.setAttribute('data-theme-state', t);
    }
  }
  applyTheme(currentTheme(), false);
  if (themeBtn) {
    themeBtn.addEventListener('click', function () {
      var next = THEMES[(THEMES.indexOf(currentTheme()) + 1) % THEMES.length];
      try { localStorage.setItem('uav-theme', next); } catch (e) {}
      applyTheme(next, true);
    });
  }

  /* ---------------- motion pause (WCAG 2.2.2) ---------------- */
  var motionBtn = document.getElementById('motionBtn');
  if (motionBtn) {
    var syncMotionBtn = function () {
      motionBtn.hidden = reduce.matches;
      var paused = root.classList.contains('motion-paused');
      motionBtn.setAttribute('aria-pressed', String(paused));
      motionBtn.textContent = paused ? '动效：关' : '动效：开';
    };
    syncMotionBtn();
    if (reduce.addEventListener) reduce.addEventListener('change', syncMotionBtn);
    motionBtn.addEventListener('click', function () {
      root.classList.toggle('motion-paused');
      syncMotionBtn();
    });
  }

  /* ---------------- 2px scroll progress ---------------- */
  var bar = document.querySelector('.scroll-progress span');
  if (bar) {
    var queued = false;
    var draw = function () {
      queued = false;
      var max = root.scrollHeight - window.innerHeight;
      var p = max > 0 ? Math.min(1, Math.max(0, window.scrollY / max)) : 0;
      bar.style.transform = 'scaleX(' + p.toFixed(4) + ')';
    };
    var queue = function () { if (!queued) { queued = true; requestAnimationFrame(draw); } };
    window.addEventListener('scroll', queue, { passive: true });
    window.addEventListener('resize', queue);
    draw();
  }

  /* ---------------- scroll reveal (stagger inside grids) ---------------- */
  var reveal = Array.prototype.slice.call(document.querySelectorAll('[data-reveal]'));
  reveal.forEach(function (el) {
    var group = el.closest('.grid');
    if (!group) return;
    var peers = Array.prototype.slice.call(group.querySelectorAll(':scope > [data-reveal]'));
    var i = peers.indexOf(el);
    if (i > 0) el.style.setProperty('--reveal-delay', Math.min(i * 55, 220) + 'ms');
  });
  if (!('IntersectionObserver' in window) || reduce.matches) {
    reveal.forEach(function (el) { el.classList.add('in'); });
  } else {
    var io = new IntersectionObserver(function (entries, obs) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) return;
        entry.target.classList.add('in');
        obs.unobserve(entry.target);
      });
    }, { rootMargin: '0px 0px -6% 0px', threshold: 0.06 });
    reveal.forEach(function (el) { io.observe(el); });
  }

  /* ---------------- display-only count-up (5 / 4 / 6) ---------------- */
  var counters = Array.prototype.slice.call(document.querySelectorAll('[data-count]'));
  var countUp = function (el) {
    var target = Number(el.dataset.count);
    if (!isFinite(target) || reduce.matches) { el.textContent = String(target); return; }
    var dur = 800, t0 = performance.now();
    var tick = function (now) {
      var t = Math.min(1, (now - t0) / dur);
      var eased = 1 - Math.pow(1 - t, 3);
      el.textContent = String(Math.round(target * eased));
      if (t < 1) requestAnimationFrame(tick);
    };
    requestAnimationFrame(tick);
  };
  if (counters.length && 'IntersectionObserver' in window && !reduce.matches) {
    var cio = new IntersectionObserver(function (entries, obs) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) return;
        countUp(entry.target);
        obs.unobserve(entry.target);
      });
    }, { threshold: 0.5 });
    counters.forEach(function (el) { cio.observe(el); });
  }

  /* ---------------- nav scroll-spy ---------------- */
  var navLinks = Array.prototype.slice.call(document.querySelectorAll('.nav a[href^="#"]'));
  var sections = navLinks.map(function (a) { return document.querySelector(a.getAttribute('href')); })
    .filter(function (s) { return s && s.id; });
  if (sections.length && 'IntersectionObserver' in window) {
    var bySection = new Map();
    sections.forEach(function (s) {
      var link = navLinks.find(function (a) { return a.getAttribute('href') === '#' + s.id; });
      if (link) bySection.set(s, link);
    });
    var nio = new IntersectionObserver(function (entries) {
      entries.forEach(function (entry) {
        if (!entry.isIntersecting) return;
        navLinks.forEach(function (a) { a.classList.remove('active'); });
        var link = bySection.get(entry.target);
        if (link) link.classList.add('active');
      });
    }, { rootMargin: '-40% 0px -52% 0px', threshold: 0 });
    sections.forEach(function (s) { nio.observe(s); });
  }

  /* ---------------- CI calculator (four-factor weighted index + EMA note) ---------------- */
  var speed = document.getElementById('ciSpeed');
  var density = document.getElementById('ciDensity');
  var timeS = document.getElementById('ciTime');
  var queue = document.getElementById('ciQueue');
  if (speed && density && timeS && queue) {
    var out = {
      speed: document.getElementById('ciSpeedOut'),
      density: document.getElementById('ciDensityOut'),
      time: document.getElementById('ciTimeOut'),
      queue: document.getElementById('ciQueueOut')
    };
    var elVal = document.getElementById('ciVal');
    var elLevel = document.getElementById('ciLevel');
    var elPin = document.getElementById('ciPin');
    var elFormula = document.getElementById('ciFormula');
    var elHint = document.getElementById('ciHint');
    var LEVELS = [
      { key: 'smooth', name: '畅通', max: 0.3 },
      { key: 'mild', name: '轻度拥堵', max: 0.6 },
      { key: 'moderate', name: '中度拥堵', max: 0.8 },
      { key: 'severe', name: '重度拥堵', max: Infinity }
    ];
    var clamp01 = function (v) { return Math.max(0, Math.min(1, v)); };
    var compute = function (v, k, t, q) {
      var is = clamp01(1 - v / 50);          /* speed ratio: 1 - v / free_flow_speed */
      var id = clamp01(k / 120);             /* density / max_density */
      var it = clamp01(t / 30 - 1);          /* travel-time ratio over free-flow time */
      var iq = clamp01(q / 100);             /* queue / max_queue_length */
      var ci = 0.35 * is + 0.40 * id + 0.20 * it + 0.05 * iq;
      var lv = LEVELS.find(function (l) { return ci < l.max; }) || LEVELS[LEVELS.length - 1];
      return { is: is, id: id, it: it, iq: iq, ci: ci, level: lv };
    };
    var update = function () {
      var v = Number(speed.value), k = Number(density.value), t = Number(timeS.value), q = Number(queue.value);
      var r = compute(v, k, t, q);
      out.speed.textContent = String(v);
      out.density.textContent = String(k);
      out.time.textContent = String(t);
      out.queue.textContent = String(q);
      elVal.textContent = r.ci.toFixed(2);
      elLevel.textContent = r.level.name;
      elLevel.setAttribute('data-level', r.level.key);
      elPin.style.left = (r.ci * 100).toFixed(1) + '%';
      elFormula.textContent =
        'I = [' + r.is.toFixed(2) + ', ' + r.id.toFixed(2) + ', ' + r.it.toFixed(2) + ', ' + r.iq.toFixed(2) + '] × [0.35, 0.40, 0.20, 0.05]\n' +
        'CI = 0.35·' + r.is.toFixed(2) + ' + 0.40·' + r.id.toFixed(2) + ' + 0.20·' + r.it.toFixed(2) +
        ' + 0.05·' + r.iq.toFixed(2) + ' = ' + r.ci.toFixed(2);
      elHint.textContent = '当前落入「' + r.level.name + '」区间（' + r.ci.toFixed(2) +
        '）。实际流水线还会与上一帧做 EMA 平滑：0.4 × 新值 + 0.6 × 历史。';
    };
    [speed, density, timeS, queue].forEach(function (el) { el.addEventListener('input', update); });
    var resetBtn = document.getElementById('ciReset');
    if (resetBtn) {
      resetBtn.addEventListener('click', function () {
        speed.value = '28'; density.value = '54'; timeS.value = '42'; queue.value = '8';
        update();
      });
    }
    update();
  }

  /* ---------------- OS tabs ---------------- */
  var tabs = Array.prototype.slice.call(document.querySelectorAll('.os-tab'));
  if (tabs.length) {
    var selectTab = function (tab) {
      tabs.forEach(function (t) {
        var on = t === tab;
        t.setAttribute('aria-selected', String(on));
        t.tabIndex = on ? 0 : -1;
        var panel = document.getElementById(t.getAttribute('aria-controls'));
        if (panel) panel.hidden = !on;
      });
    };
    tabs.forEach(function (t, i) {
      t.addEventListener('click', function () { selectTab(t); });
      t.addEventListener('keydown', function (ev) {
        if (ev.key !== 'ArrowRight' && ev.key !== 'ArrowLeft') return;
        ev.preventDefault();
        var next = tabs[(i + (ev.key === 'ArrowRight' ? 1 : tabs.length - 1)) % tabs.length];
        next.focus();
        selectTab(next);
      });
    });
    selectTab(tabs[0]);
  }

  /* ---------------- copy buttons ---------------- */
  Array.prototype.slice.call(document.querySelectorAll('.copy')).forEach(function (btn) {
    btn.addEventListener('click', function () {
      var src = document.querySelector(btn.dataset.copy);
      if (!src) return;
      var text = src.textContent.replace(/\s+$/, '');
      var done = function () {
        btn.textContent = '已复制';
        btn.classList.add('done');
        setTimeout(function () { btn.textContent = '复制'; btn.classList.remove('done'); }, 1500);
      };
      var fallback = function () {
        var range = document.createRange();
        range.selectNodeContents(src);
        var sel = window.getSelection();
        sel.removeAllRanges();
        sel.addRange(range);
        try { document.execCommand('copy'); done(); } catch (e) { btn.textContent = '请手动复制'; }
      };
      if (navigator.clipboard && navigator.clipboard.writeText) {
        navigator.clipboard.writeText(text).then(done).catch(fallback);
      } else {
        fallback();
      }
    });
  });
})();
