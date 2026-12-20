(function(){
  var views = {};
  document.querySelectorAll('main.view').forEach(function(v){ views[v.id.replace('view-', '')] = v; });

  /* ---------- rutas ---------- */
  function show(){
    var h = location.hash.replace(/^#\/?/, '');
    var anchor = null;
    if (h && !views[h]) { var el = document.getElementById(h); if (el) { anchor = el; h = (el.closest('main.view') || {}).id; h = h ? h.replace('view-', '') : 'home'; } else h = 'home'; }
    var r = h || 'home';
    Object.keys(views).forEach(function(k){ views[k].hidden = k !== r; });
    var v = views[r];
    document.title = v.getAttribute('data-title') || document.title;
    document.body.classList.toggle('on-home', r === 'home');
    document.querySelectorAll('[data-route]').forEach(function(a){ a.classList.toggle('active', a.getAttribute('data-route') === r); });
    closeMenu(); closeDd();
    if (anchor) { setTimeout(function(){ anchor.scrollIntoView({behavior:'smooth'}); }, 30); }
    else window.scrollTo(0, 0);
    setTimeout(function(){ layoutCars(v); reveal(); onScroll(); }, 20);
  }
  window.addEventListener('hashchange', show);

  /* enlaces a un ancla dentro de la página (#formulario, #intro) */
  document.addEventListener('click', function(e){
    var a = e.target.closest('a[href^="#"]');
    if (!a) return;
    var href = a.getAttribute('href');
    if (href.charAt(1) !== '/' && href.length > 1) {
      var cur = document.querySelector('main.view:not([hidden])');
      var t = cur && cur.querySelector(href);
      if (t) { e.preventDefault(); t.scrollIntoView({behavior:'smooth'}); }
    }
  });

  /* ---------- cabecera ---------- */
  function onScroll(){ document.body.classList.toggle('scrolled', window.scrollY > 40); }
  window.addEventListener('scroll', onScroll, {passive:true});
  function closeDd(){ document.querySelectorAll('.dd.open').forEach(function(d){ d.classList.remove('open'); d.querySelector('.dd-btn').setAttribute('aria-expanded', 'false'); }); }
  document.querySelectorAll('.dd-btn').forEach(function(b){
    b.addEventListener('click', function(e){
      e.stopPropagation();
      var d = b.parentNode, open = !d.classList.contains('open');
      closeDd(); if (open) { d.classList.add('open'); b.setAttribute('aria-expanded', 'true'); }
    });
  });
  document.addEventListener('click', function(e){ if (!e.target.closest('.dd')) closeDd(); });

  var menu = document.querySelector('.m-menu'), burger = document.querySelector('.burger');
  function closeMenu(){ menu.classList.remove('open'); menu.setAttribute('aria-hidden', 'true'); burger.setAttribute('aria-expanded', 'false'); }
  burger.addEventListener('click', function(){ menu.classList.add('open'); menu.setAttribute('aria-hidden', 'false'); burger.setAttribute('aria-expanded', 'true'); });
  menu.querySelector('.m-close').addEventListener('click', closeMenu);

  /* ---------- carruseles ---------- */
  var cars = [];
  document.querySelectorAll('.car').forEach(function(c){
    var track = c.querySelector('.car-track'), dots = c.querySelector('.car-dots');
    var st = {c:c, track:track, dots:dots, i:0, pages:1};
    c.querySelector('.car-prev').addEventListener('click', function(){ go(st, st.i - 1); });
    c.querySelector('.car-next').addEventListener('click', function(){ go(st, st.i + 1); });
    var x0 = null;
    track.addEventListener('touchstart', function(e){ x0 = e.touches[0].clientX; }, {passive:true});
    track.addEventListener('touchend', function(e){ if (x0 === null) return; var dx = e.changedTouches[0].clientX - x0; if (Math.abs(dx) > 40) go(st, st.i + (dx < 0 ? 1 : -1)); x0 = null; });
    cars.push(st);
  });
  function per(st){ return parseFloat(getComputedStyle(st.track).getPropertyValue('--per')) || 1; }
  function layout(st){
    var n = st.track.children.length, p = per(st);
    st.pages = Math.max(1, Math.ceil(n - p + 1 - 0.001));
    st.dots.innerHTML = '';
    for (var k = 0; k < st.pages; k++) { var b = document.createElement('button'); b.type = 'button'; b.setAttribute('aria-label', 'Ir a ' + (k + 1)); (function(k){ b.addEventListener('click', function(){ go(st, k); }); })(k); st.dots.appendChild(b); }
    go(st, Math.min(st.i, st.pages - 1));
  }
  function go(st, k){
    if (k < 0) k = st.pages - 1; if (k >= st.pages) k = 0;
    st.i = k;
    var item = st.track.children[0];
    var gap = parseFloat(getComputedStyle(st.track).columnGap) || 0;
    var step = item ? item.getBoundingClientRect().width + gap : 0;
    var maxShift = Math.max(0, st.track.scrollWidth - st.c.clientWidth);
    st.track.style.transform = 'translateX(' + (-Math.min(k * step, maxShift)) + 'px)';
    [].forEach.call(st.dots.children, function(d, j){ d.classList.toggle('on', j === k); });
  }
  function layoutCars(root){ cars.forEach(function(st){ if (!root || root.contains(st.c)) layout(st); }); }
  window.addEventListener('resize', function(){ layoutCars(); });
  /* el carrusel de banners pasa solo */
  setInterval(function(){ cars.forEach(function(st){ if (st.c.classList.contains('car-banners') && st.c.offsetParent && !st.c.matches(':hover')) go(st, st.i + 1); }); }, 6000);

  /* ---------- aparición y contadores ---------- */
  var io = 'IntersectionObserver' in window ? new IntersectionObserver(function(es){
    es.forEach(function(e){ if (e.isIntersecting) { e.target.classList.add('in'); count(e.target); io.unobserve(e.target); } });
  }, {threshold:0.12}) : null;
  function reveal(){
    document.querySelectorAll('main.view:not([hidden]) .reveal:not(.in)').forEach(function(el){ if (io) io.observe(el); else el.classList.add('in'); });
  }
  function count(root){
    root.querySelectorAll('[data-count]').forEach(function(el){
      var to = +el.getAttribute('data-count'), t0 = null;
      function f(t){ if (!t0) t0 = t; var p = Math.min(1, (t - t0) / 1400); el.textContent = '+' + Math.round(to * (1 - Math.pow(1 - p, 3))); if (p < 1) requestAnimationFrame(f); }
      requestAnimationFrame(f);
    });
  }

  /* inicio: fotos de fondo en el orden fijado (HERO_ORDER), cada 4 s */
  (function(){
    var box = document.querySelector('.hero-slides'); if (!box) return;
    var imgs = [].slice.call(box.children);
    var i = 0, prev = null;
    function next(){
      var cur = imgs[i % imgs.length];
      if (prev) { prev.classList.remove('on'); prev.classList.add('off'); }
      cur.classList.remove('off'); void cur.offsetWidth; cur.classList.add('on');
      var old = prev; setTimeout(function(){ if (old && old !== cur) old.classList.remove('off'); }, 1700);
      prev = cur; i++;
    }
    next(); setInterval(next, 4000);
  })();

  show();

  /* ---------- el vuelo de Green ----------
     Cada apartado tiene una sola ala que va dibujando, una tras otra, todas sus líneas verdes.
     El avance depende del desplazamiento: al bajar avanza, al subir retrocede. */
  var reduce = window.matchMedia && matchMedia('(prefers-reduced-motion: reduce)').matches;
  var groups = [];
  document.querySelectorAll('section').forEach(function(sec){
    var items = sec.querySelectorAll('.bk i, u, .fig-u, .news-wave path');
    if (!items.length) return;
    var segs = [];
    items.forEach(function(el){
      if (el.tagName.toLowerCase() === 'path') {
        var L = el.getTotalLength(); el.style.strokeDasharray = L; el.style.strokeDashoffset = L;
        segs.push({el: el, kind: 'path', L: L});
      } else if (el.tagName === 'I') segs.push({el: el, kind: el.classList.contains('h') ? 'h' : 'v'});
      else { segs.push({el: el, kind: 'u'}); sec.classList.add('estela-on'); }
    });
    var w = document.createElement('span'); w.className = 'ala-v'; w.setAttribute('aria-hidden', 'true'); document.body.appendChild(w);
    groups.push({sec: sec, segs: segs, w: w});
  });

  function horiz(el){ /* 1 si el elemento está a la vista dentro de su carrusel, 0 si está fuera */
    var car = el.closest('.car'); if (!car) return 1;
    var r = el.closest('.fcard, .car-track > *') ? el.closest('.fcard, .car-track > *').getBoundingClientRect() : el.getBoundingClientRect();
    var c = car.getBoundingClientRect();
    var a = Math.min(r.right, c.right) - Math.max(r.left, c.left);
    return Math.max(0, Math.min(1, a / (r.width * .9)));
  }
  function geom(s){ /* puntos de inicio y fin, en la pantalla */
    var el = s.el;
    if (s.kind === 'h' || s.kind === 'v') {
      var p = el.parentNode.getBoundingClientRect(), x = p.left + el.offsetLeft, y = p.top + el.offsetTop, W = el.offsetWidth, H = el.offsetHeight;
      if (s.kind === 'v') return [{x1: x + W/2, y1: y, x2: x + W/2, y2: y + H}];
      var rev = getComputedStyle(el).transformOrigin.indexOf('100%') === 0 || (parseFloat(getComputedStyle(el).transformOrigin) > W/2);
      return [{x1: rev ? x + W : x, y1: y + H/2, x2: rev ? x : x + W, y2: y + H/2}];
    }
    if (s.kind === 'u') {
      return Array.prototype.map.call(el.getClientRects(), function(r){ var yy = r.top + r.height * .9; return {x1: r.left, y1: yy, x2: r.right, y2: yy}; });
    }
    return null;
  }
  function draw(g){
    var r = g.sec.getBoundingClientRect(), vh = innerHeight;
    if (!r.height) { g.w.classList.remove('on'); return; }
    /* zona que ocupan las líneas del apartado */
    var top = Infinity, bot = -Infinity;
    g.segs.forEach(function(s){ var q = (s.kind === 'h' || s.kind === 'v') ? s.el.parentNode.parentNode.getBoundingClientRect() : s.el.getBoundingClientRect(); if (q.height || q.width) { top = Math.min(top, q.top); bot = Math.max(bot, q.bottom); } });
    if (top === Infinity) return;
    /* la animación arranca una sola vez, cuando la zona de las líneas ya se ve bien */
    if (!g.t0 && !reduce && top < vh * .8 && bot > vh * .15) { g.t0 = performance.now(); g.D = Math.max(1600, g.segs.length * 1100); follow(g.D + 300); }
    var P = reduce ? 1 : (g.t0 ? Math.min(1, (performance.now() - g.t0) / g.D) : 0);
    P = P < .5 ? 2 * P * P : 1 - Math.pow(-2 * P + 2, 2) / 2;
    var n = g.segs.length, wingAt = null;
    g.segs.forEach(function(s, i){
      var hid = horiz(s.el) < .5;
      var f = hid ? 1 : Math.max(0, Math.min(1, P * n - i));
      var el = s.el;
      if (s.kind === 'h') el.style.transform = 'scaleX(' + f + ')';
      else if (s.kind === 'v') el.style.transform = 'scaleY(' + f + ')';
      else if (s.kind === 'u') {
        var rects = geom(s), tot = 0; rects.forEach(function(q){ tot += q.x2 - q.x1; });
        el.style.backgroundSize = (f * tot) + 'px 100%';
        if (f > 0 && f < 1 && !wingAt && !hid) {
          var d = f * tot;
          for (var k = 0; k < rects.length; k++) { var q = rects[k], L = q.x2 - q.x1; if (d <= L || k === rects.length - 1) { wingAt = {x: q.x1 + Math.min(d, L), y: q.y1, a: 0}; break; } d -= L; }
        }
        return;
      } else if (s.kind === 'path') {
        el.style.strokeDashoffset = s.L * (1 - f);
        if (f > 0 && f < 1 && !wingAt) {
          var m = el.getScreenCTM(), pt = el.getPointAtLength(f * s.L), pt2 = el.getPointAtLength(Math.min(s.L, f * s.L + 2));
          var X = m.a * pt.x + m.c * pt.y + m.e, Y = m.b * pt.x + m.d * pt.y + m.f, X2 = m.a * pt2.x + m.c * pt2.y + m.e, Y2 = m.b * pt2.x + m.d * pt2.y + m.f;
          wingAt = {x: X, y: Y, a: Math.atan2(Y2 - Y, X2 - X) * 180 / Math.PI};
        }
        return;
      }
      if (f > 0 && f < 1 && !wingAt) {
        var q = geom(s)[0];
        wingAt = {x: q.x1 + (q.x2 - q.x1) * f, y: q.y1 + (q.y2 - q.y1) * f, a: Math.atan2(q.y2 - q.y1, q.x2 - q.x1) * 180 / Math.PI};
      }
    });
    if (wingAt && !reduce) {
      var flip = Math.abs(wingAt.a) > 90, ang = flip ? wingAt.a - 180 : wingAt.a;
      g.w.style.transform = 'translate(' + wingAt.x + 'px,' + wingAt.y + 'px) rotate(' + ang + 'deg)' + (flip ? ' scaleX(-1)' : '');
      g.w.classList.add('on');
    } else g.w.classList.remove('on');
  }
  var queued = false;
  function vuelo(){ if (queued) return; queued = true; requestAnimationFrame(function(){ queued = false; groups.forEach(draw); }); }
  var loopUntil = 0;
  function loop(){ vuelo(); if (performance.now() < loopUntil) requestAnimationFrame(loop); }
  function follow(ms){ var go = performance.now() >= loopUntil; loopUntil = Math.max(loopUntil, performance.now() + ms); if (go) requestAnimationFrame(loop); }
  window.addEventListener('scroll', vuelo, {passive: true});
  window.addEventListener('resize', vuelo);
  window.addEventListener('hashchange', function(){ follow(900); });
  document.addEventListener('transitionrun', function(e){ if (e.target.classList && e.target.classList.contains('car-track')) follow(800); });
  document.addEventListener('click', function(e){ if (e.target.closest('.car')) follow(900); });
  follow(1200);
})();