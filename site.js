(function(){
  var views = {};
  document.querySelectorAll('main.view').forEach(function(v){ views[v.id.replace('view-', '')] = v; });

  /* ---------- rutas ---------- */
  function show(){
    var h = location.hash.replace(/^#\/?/, '');
    var anchor = null;
    if (h && !views[h]) { var el = document.getElementById(h); if (el) { anchor = el; h = (el.closest('main.view') || {}).id; h = h ? h.replace('view-', '') : 'home'; } else h = 'home'; }
    var r = h || 'home';
    try { sessionStorage.setItem('gg-ruta', location.hash.replace(/^#\/?/, '')); if (!firstLoad) sessionStorage.setItem('gg-y', '0'); } catch (e) {}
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

  /* al recargar la página (por ejemplo, tras un cambio), volver a la misma página y al mismo punto */
  var firstLoad = true;
  try {
    if (!location.hash || location.hash === '#' || location.hash === '#/') {
      var saved = sessionStorage.getItem('gg-ruta');
      if (saved) history.replaceState(null, '', '#/' + saved);
    }
  } catch (e) {}
  show();
  try {
    var y0 = +sessionStorage.getItem('gg-y') || 0;
    if (y0) { setTimeout(function(){ window.scrollTo(0, y0); }, 60); setTimeout(function(){ window.scrollTo(0, y0); }, 400); }
  } catch (e) {}
  firstLoad = false;
  var yTimer = null;
  window.addEventListener('scroll', function(){ clearTimeout(yTimer); yTimer = setTimeout(function(){ try { sessionStorage.setItem('gg-y', String(Math.round(window.scrollY))); } catch (e) {} }, 150); }, {passive: true});

  /* ---------- ¿Por qué confiar?: un punto abierto cada vez, con ala dorada ---------- */
  var WING = '<span class="why-wing" aria-hidden="true"><svg viewBox="0 0 945 815"><g fill="currentColor"><polygon points="0,0 772.92,221.08 629.64,580.44 140,452.56 122.84,395.72 426.4,458.96 105.48,339.96 80.28,264.68 496.44,357.4 64.44,210.8 43.84,141.84 479.32,232.28 25.32,83.92"/><polygon points="629.64,580.44 941,662.12 635.92,731.52 726.6,808.8 554,766.08"/></g></svg></span>';
  document.querySelectorAll('.why-list').forEach(function(list){
    var grid = list.closest('.why-grid'), img = grid && grid.querySelector('.why-img');
    var items = list.querySelectorAll('.why-i');
    items.forEach(function(d){
      var b = d.querySelector('summary b'); if (b) b.insertAdjacentHTML('afterend', WING);
      d.addEventListener('toggle', function(){
        if (!d.open) return;
        items.forEach(function(o){ if (o !== d && o.open) o.open = false; });
        if (img) { img.classList.remove('why-play'); void img.offsetWidth; img.classList.add('why-play'); }
      });
    });
  });

  /* ---------- sectores: zoom por turnos en las fichas de servicio ---------- */
  (function(){var t=-1;function tick(){t++;document.querySelectorAll('.sec-svc-grid').forEach(function(g){var c=g.querySelectorAll('.sec-svc');if(!c.length)return;c.forEach(function(e,i){e.classList.toggle('zoom',i===t%c.length)})})}tick();setInterval(tick,3000)})();
  /* ---------- línea ondulada del blog: se dibuja al aparecer ---------- */
  document.querySelectorAll('.news-wave path').forEach(function(p){ var L = p.getTotalLength(); p.style.strokeDasharray = L; p.style.strokeDashoffset = L; });
})();