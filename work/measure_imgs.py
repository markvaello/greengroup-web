#!/usr/bin/env python3
"""Measure how wide each <img> is drawn (as a share of the window), on phones and desktops,
over every Spanish page of deploy/ served at http://localhost:8799. Writes src/img_sizes.json:
{ "/assets/x.webp": {"m": 0.93, "d": 0.5} }   (m = max share at <=640px, d = max share above).
object-fit:cover is taken into account (the photo may need to be wider than its box)."""
import json, os, sys
from playwright.sync_api import sync_playwright
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
BASE = sys.argv[1] if len(sys.argv) > 1 else 'http://localhost:8799'
PAGES = ['/', '/servicios/', '/controladores-de-acceso/', '/auxiliares-de-servicio/', '/porteria-y-conserjeria/', '/parking/',
         '/limpieza/', '/seguridad-privada/', '/seguridad-para-eventos/', '/seguridad-para-empresas/',
         '/seguridad-para-comunidades/', '/contacto-seguridad-privada/', '/sobre-nosotros/', '/contacto/', '/aviso-legal/']
JS = r'''() => { const W = innerWidth, out = [];
  document.querySelectorAll('img').forEach(im => {
    const src = (im.getAttribute('src') || im.getAttribute('data-src') || '');
    if (!src.startsWith('/assets/')) return;
    const r = im.getBoundingClientRect(); let w = r.width, h = r.height;
    if (!w || !h) { out.push([src, 0]); return; }
    const fit = getComputedStyle(im).objectFit, nw = im.naturalWidth, nh = im.naturalHeight;
    if (fit === 'cover' && nw && nh) w = Math.max(w, h * nw / nh);
    out.push([src, w / W]); });
  const v = document.querySelector('video[poster]');
  if (v) { const r = v.getBoundingClientRect(); out.push([v.getAttribute('poster'), Math.max(r.width, r.height*16/9)/W]); }
  return out; }'''
res = {}
with sync_playwright() as p:
    b = p.chromium.launch()
    for kind, sizes in (('m', [(360, 780), (390, 844), (430, 932)]), ('d', [(800, 900), (1100, 900), (1440, 900), (1920, 1080)])):
        for (w, h) in sizes:
            pg = b.new_page(viewport={'width': w, 'height': h})
            for u in PAGES:
                pg.goto(BASE + u, wait_until='load'); pg.wait_for_timeout(700)
                for src, ratio in pg.evaluate(JS):
                    d = res.setdefault(src, {'m': 0, 'd': 0}); d[kind] = max(d[kind], round(ratio, 3))
            pg.close()
    b.close()
json.dump(res, open(os.path.join(ROOT, 'src', 'img_sizes.json'), 'w'), indent=1, sort_keys=True)
print(len(res), 'images'); [print(k, v) for k, v in sorted(res.items())]
