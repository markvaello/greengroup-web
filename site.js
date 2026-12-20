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

  /* ---------- el vuelo de Green ---------- */
  document.querySelectorAll('.bracket.ala').forEach(function(a, i){ a.style.setProperty('--d', ((i * 2.7) % 7).toFixed(1) + 's'); });
  var vuelo = document.querySelector('.vuelo');
  if (vuelo) {
    var lastY = window.scrollY, idle = null;
    var fill = vuelo.querySelector('.vuelo-fill');
    function vuela(){
      var H = document.documentElement.scrollHeight - window.innerHeight;
      var y = window.scrollY, p = H > 0 ? Math.min(1, Math.max(0, y / H)) : 0;
      vuelo.style.setProperty('--p', p.toFixed(4));
      var dy = y - lastY; lastY = y;
      if (Math.abs(dy) > 1) {
        vuelo.style.setProperty('--tilt', (dy > 0 ? 62 : -28) + 'deg');
        vuelo.classList.add('flap');
        clearTimeout(idle);
        idle = setTimeout(function(){ vuelo.classList.remove('flap'); vuelo.style.setProperty('--tilt', '0deg'); }, 260);
      }
    }
    window.addEventListener('scroll', vuela, {passive: true});
    window.addEventListener('hashchange', function(){ setTimeout(vuela, 60); });
    vuela();
  }
})();