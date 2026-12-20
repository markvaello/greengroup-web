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
    /* cada punto muestra una foto distinta, sacada de la propia página */
    var view = list.closest('main.view'), pic = img && img.querySelector('img'), pool = [], seen = {};
    function addPic(el){ var s = el && el.getAttribute('src'); if (!s || seen[s]) return; seen[s] = 1; pool.push({src:s, pos:el.style.objectPosition || 'center 40%'}); }
    addPic(pic);
    if (view) view.querySelectorAll('.phead-bg, .split-img img, .tile img, .sec-svc img, .banner-img img').forEach(addPic);
    function setPic(k){
      if (!img || !pool.length) return;
      if (!pic) { pic = document.createElement('img'); pic.alt = ''; pic.decoding = 'async'; var ph = img.querySelector('.ph-empty'); if (ph) ph.remove(); img.insertBefore(pic, img.querySelector('.why-bar')); }
      var p = pool[k % pool.length]; pic.src = p.src; pic.style.objectPosition = p.pos;
    }
    items.forEach(function(d, k){
      d.addEventListener('toggle', function(){ if (d.open) setPic(k); });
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
/* ---------- formulario de contacto (empresa / particular) ---------- */
(function(){
  var SVC = window.GG_SVC || {};
  function fill(form){
    var g = form.querySelector('[data-gen]'), s = form.querySelector('[data-spec]');
    var list = SVC[g.value] || [];
    s.innerHTML = '<option value="" selected></option>' + list.map(function(x){ return '<option>' + x + '</option>'; }).join('');
    s.disabled = !list.length;
    s.closest('.cf-f').classList.toggle('is-off', !list.length);
  }
  function setTipo(form, tipo){
    form.dataset.tipo = tipo;
    form.querySelectorAll('[data-only]').forEach(function(el){
      var on = el.getAttribute('data-only') === tipo;
      el.hidden = !on;
      el.querySelectorAll('input,select,textarea').forEach(function(i){ i.disabled = !on; });
    });
  }
  function valid(form){
    var ok = true, first = null;
    form.querySelectorAll('input,select,textarea').forEach(function(i){
      if (i.disabled) return;
      var bad = !i.checkValidity();
      var box = i.closest('.cf-f,.cf-chk,.cf-q');
      if (box && !box.classList.contains('cf-q')) box.classList.toggle('is-err', bad);
      if (bad){ ok = false; if (!first) first = i; }
    });
    if (first){ var t = first.closest('.cf-f,.cf-chk,.cf-q') || first; t.scrollIntoView({behavior:'smooth', block:'center'}); if (first.type !== 'radio' && first.type !== 'checkbox') setTimeout(function(){ first.focus({preventScroll:true}); }, 350); }
    return ok;
  }
  document.querySelectorAll('[data-cf]').forEach(function(form){
    form.querySelectorAll('input[name=tipo]').forEach(function(r){
      r.addEventListener('change', function(){ setTipo(form, r.value); form.querySelector('.cf-q').classList.remove('is-err'); });
    });
    var g = form.querySelector('[data-gen]');
    g.addEventListener('change', function(){ fill(form); });
    fill(form);
    form.querySelectorAll('[data-only]').forEach(function(el){ el.querySelectorAll('input,select,textarea').forEach(function(i){ i.disabled = true; }); });
    var nif = form.querySelector('[data-nif]');
    if (nif) nif.addEventListener('input', function(){ nif.value = nif.value.toUpperCase().replace(/[^A-Z0-9]/g, ''); });
    form.addEventListener('input', function(e){ var b = e.target.closest('.cf-f,.cf-chk'); if (b && e.target.checkValidity()) b.classList.remove('is-err'); });
    form.addEventListener('change', function(e){ var b = e.target.closest('.cf-f,.cf-chk'); if (b && e.target.checkValidity()) b.classList.remove('is-err'); });
    form.addEventListener('submit', function(e){
      e.preventDefault();
      if (!form.dataset.tipo){ form.querySelector('.cf-q').classList.add('is-err'); form.querySelector('.cf-q').scrollIntoView({behavior:'smooth', block:'center'}); return; }
      if (!valid(form)) return;
      var lines = [];
      new FormData(form).forEach(function(v, k){ if (v) lines.push(k + ': ' + v); });
      try { window.open('mailto:info@greengroupsl.com?subject=' + encodeURIComponent('Solicitud web (' + form.dataset.tipo + ')') + '&body=' + encodeURIComponent(lines.join('\n')), '_blank'); } catch (err) {}
      form.querySelector('.cf-body').hidden = true; form.querySelector('.cf-q').hidden = true; form.querySelector('.cf-ok').hidden = false;
    });
  });
})();

/* ---------- carrusel de Inicio en la cabecera de Contacto ---------- */
(function(){
  var box = document.querySelector('#view-contacto .phead-slides');
  if (!box) return;
  var imgs = box.querySelectorAll('img'), i = 0;
  imgs[0].classList.add('on');
  setInterval(function(){
    if (box.closest('main.view').hidden) return;
    var cur = imgs[i]; i = (i + 1) % imgs.length;
    imgs.forEach(function(im){ im.classList.remove('off'); });
    cur.classList.remove('on'); cur.classList.add('off');
    imgs[i].classList.add('on');
  }, 5000);
})();
