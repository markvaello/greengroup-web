#!/usr/bin/env python3
"""Build the public site in deploy/ (+ deploy.zip) from dist/index.html.

The preview (dist/index.html) is one page with every section and language.
For search engines the public site gets one real page per section and language:
    /                      /servicios/            /controladores-de-acceso/ ...   (Spanish)
    /en/                   /en/services/          /en/access-control-staff/ ...  (and ca, fr, de, ...)
Each page contains only its own section, already translated, with its own <title>,
description, canonical, hreflang alternates, Open Graph and structured data.
CSS, JavaScript and each language's texts are shared files under /assets/ (cached).
The same app.js runs everywhere; window.__SEO__ switches it to real URLs.
"""
import os, re, json, shutil, zipfile, datetime, hashlib, html
from bs4 import BeautifulSoup
from PIL import Image

ROOT = os.path.dirname(os.path.abspath(__file__))
DIST = os.path.join(ROOT, 'dist'); OUT = os.path.join(ROOT, 'deploy')
SITE_NAME = 'GreenGroup'   # name Google shows above the address (WebSite structured data)
SITE = 'https://greengroup-demo.netlify.app'   # DEMO en Netlify (dirección gratuita). Dominio definitivo pendiente
DEMO = True   # demo: oculta para Google (noindex). Poner False al publicar en el dominio definitivo
ROUTES = ['home', 'servicios', 'controladores', 'auxiliares', 'conserje', 'parking', 'limpieza',
          'seginicio', 'seguridad', 'segservicios', 'segeventos', 'segempresas', 'segcomunidades', 'seghoteles', 'segcontacto', 'nosotros', 'contacto', 'legal']
SERVICE_ROUTES = ['controladores', 'auxiliares', 'conserje', 'parking', 'limpieza',
                  'seguridad', 'segeventos', 'segempresas', 'segcomunidades', 'seghoteles']
GS_ROUTES = ['seginicio', 'seguridad', 'segservicios', 'segeventos', 'segempresas', 'segcomunidades', 'seghoteles', 'segcontacto']   # Green Seguridad
BLOG = json.load(open(os.path.join(ROOT, 'src', 'blog.json'), encoding='utf-8'))['posts']   # blog: índices + una página por entrada
ROUTES += ['blog', 'segblog'] + [b['id'] for b in BLOG]
GS_ROUTES += ['segblog'] + [b['id'] for b in BLOG if b['part'] == 'gs']
VIEW_ALIAS = {'segcontacto': 'contacto'}   # Contacto de Green Seguridad: la misma página Contacto, con su aspecto
OG_LOCALE = dict(es='es_ES', ca='ca_ES', en='en_GB', fr='fr_FR', de='de_DE', ru='ru_RU',
                 zh='zh_CN', it='it_IT', ja='ja_JP', ar='ar_AR')
ICON_TOKEN = 'ICON'

SEO = json.load(open(os.path.join(ROOT, 'src', 'seo.json'), encoding='utf-8'))
LANGS = list(SEO)   # languages = those in src/seo.json (for now only Spanish)
dump = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')

def url(lang, route):
    pre = '' if lang == 'es' else '/' + lang
    if route == 'home': return pre + '/'
    return pre + '/' + SEO[lang][route]['slug'] + '/'
URLS = {L: {r: url(L, r) for r in ROUTES} for L in LANGS}
MERGED = {}   # pages merged into another one (none)
OLD_URLS = {L: {r: URLS[L][r] for r in MERGED} for L in LANGS}
for L in LANGS:
    for a, b in MERGED.items(): URLS[L][a] = URLS[L][b]
PAGES = [r for r in ROUTES if r not in MERGED]

# ---------------------------------------------------------------- split the built page
src = open(os.path.join(DIST, 'index.html'), encoding='utf-8').read()
src = src.replace('<!DOCTYPE html>\n<html lang="es">\n<meta charset="utf-8">\n', '', 1)
src = re.sub(r'<!--PREVIEW-KEEP-START-->.*?<!--PREVIEW-KEEP-END-->\n?', '', src, flags=re.S)
st = src.find('<style>'); se = src.find('</style>', st)
head_part = src[:st]
css = src[st + len('<style>'):se]
ms = src.rfind('<script>'); me = src.rfind('</script>')
body = src[se + len('</style>'):ms].strip()
js = src[ms + len('<script>'):me]

head_part = re.sub(r'<title>.*?</title>\n?', '', head_part, flags=re.S)

def take(name, text):
    """pull `window.NAME = {...};\\n` out of the script and return (obj, rest)"""
    k = text.find('window.%s = ' % name)
    i = k + len('window.%s = ' % name)
    obj, end = json.JSONDecoder().raw_decode(text, i)
    assert text[end] == ';'
    return obj, text[:k] + text[end + 1:].lstrip('\n')
I18N, js = take('__I18N__', js)
ICONS, _ = take('__I18N_ICONS__', js)
FLAGS, _ = take('__I18N_FLAGS__', js)

absify = lambda s: re.sub(r'(?<![\w/.-])assets/', '/assets/', s)
css, js, body, head_part = absify(css), absify(js), absify(body), absify(head_part)

# ---------------------------------------------------------------- output folder + assets
shutil.rmtree(OUT, ignore_errors=True); os.makedirs(os.path.join(OUT, 'assets', 'i18n'))
used = set(re.findall(r'/assets/[A-Za-z0-9_./-]+\.(?:webp|png|jpg|mp4|webm|woff2|svg)', css + js + body + head_part))
for rel in sorted(used):
    p = os.path.join(DIST, rel.lstrip('/'))
    if os.path.exists(p):
        os.makedirs(os.path.dirname(os.path.join(OUT, rel.lstrip('/'))), exist_ok=True)
        shutil.copy2(p, os.path.join(OUT, rel.lstrip('/')))

def write_hashed(folder, stem, ext, text):
    h = hashlib.md5(text.encode('utf-8')).hexdigest()[:10]
    rel = f'/assets/{folder}{stem}.{h}.{ext}'
    open(os.path.join(OUT, rel.lstrip('/')), 'w', encoding='utf-8').write(text)
    return rel
CSS_URL = write_hashed('', 'site', 'css', css)
APP_URL = write_hashed('', 'app', 'js', f'window.__SEO_URLS__ = {dump(URLS)};\n' + js)
I18N_URL = {}
for L in LANGS:
    d = {'es': I18N['es']}
    if L != 'es': d[L] = I18N[L]
    I18N_URL[L] = write_hashed('i18n/', L, 'js',
        f'window.__I18N__ = {dump(d)};\nwindow.__I18N_ICONS__ = {dump(ICONS)};\nwindow.__I18N_FLAGS__ = {dump(FLAGS)};\n')

# favicons + social image
logo = Image.open(os.path.join(DIST, 'assets', 'logo.webp')).convert('RGBA')   # ala del logo de GreenGroup
def square(im, size, fill=0.80):
    # fondo pizarra del logo GreenGroup; el ala ocupa ~70% para que quepa entera en el círculo de Google
    s = 1024; c = Image.new('RGBA', (s, s), (30, 42, 49, 255))
    w, h = im.size; k = fill * s / max(w, h)
    lg = im.resize((round(w*k), round(h*k)), Image.LANCZOS)
    c.paste(lg, ((s - lg.width)//2, (s - lg.height)//2), lg)
    return c.convert('RGB').resize((size, size), Image.LANCZOS)
for _n in (32, 48, 96, 192):
    square(logo, _n, 0.70).save(os.path.join(OUT, f'favicon-{_n}.png'))
square(logo, 180, 0.74).save(os.path.join(OUT, 'apple-touch-icon.png'))
square(logo, 512, 0.70).save(os.path.join(OUT, 'icon-512.png'))
square(logo, 48, 0.70).save(os.path.join(OUT, 'favicon.ico'), sizes=[(48, 48), (32, 32), (16, 16)])
og = Image.open(os.path.join(DIST, 'assets', 'hero-poster.webp')).convert('RGB'); w, h = og.size
tw, th = 1200, 630; r = max(tw / w, th / h)
og = og.resize((round(w*r), round(h*r)), Image.LANCZOS)
x = (og.width - tw)//2; y = (og.height - th)//2
og.crop((x, y, x+tw, y+th)).save(os.path.join(OUT, 'og-image.jpg'), quality=85)

# ---------------------------------------------------------------- speed (photos sized per screen, LCP first)
# src/img_sizes.json (work/measure_imgs.py) says how wide each photo is drawn on phones (m) and
# computers (d), as a share of the window. Each photo gets smaller copies (-w480/-w768/-w1080/-w1440)
# and srcset+sizes, so a phone downloads a copy that fits its screen, never a blurrier one.
IMG_SIZES = json.load(open(os.path.join(ROOT, 'src', 'img_sizes.json'), encoding='utf-8'))
_cg = [v for k, v in IMG_SIZES.items() if k.startswith('/assets/cg/')]
if _cg:
    CG = {'m': max(v['m'] for v in _cg), 'd': max(v['d'] for v in _cg)}
    for k in IMG_SIZES:
        if k.startswith('/assets/cg/'): IMG_SIZES[k] = CG
VARIANT_W = [480, 768, 1080, 1440]
_srcset_cache = {}
def srcset_for(src):
    if src in _srcset_cache: return _srcset_cache[src]
    out = None
    p = os.path.join(DIST, src.lstrip('/'))
    if src.endswith('.webp') and os.path.exists(p):
        im = Image.open(p); W = im.width
        ws = [w for w in VARIANT_W if w <= W - 160]
        if ws:
            parts = []
            for w in ws:
                rel = src[:-5] + f'-w{w}.webp'
                dst = os.path.join(OUT, rel.lstrip('/'))
                if not os.path.exists(dst):
                    os.makedirs(os.path.dirname(dst), exist_ok=True)
                    alpha = im.mode in ('RGBA', 'LA') or (im.mode == 'P' and 'transparency' in im.info)   # logos: keep the transparent background
                    im.convert('RGBA' if alpha else 'RGB').resize((w, round(im.height * w / W)), Image.LANCZOS).save(dst, 'WEBP', quality=80, method=6)
                parts.append(f'{rel} {w}w')
            parts.append(f'{src} {W}w')
            m = IMG_SIZES.get(src)
            if m and m['m'] and m['d']:
                pct = lambda r: max(10, min(300, int(r * 110 + 0.999)))
                sizes = f'(max-width:640px) {pct(m["m"])}vw, {pct(m["d"])}vw'
            else:
                sizes = '100vw'
            out = (', '.join(parts), sizes)
    _srcset_cache[src] = out
    return out

def speed_body(body_html):
    soup = BeautifulSoup(body_html, 'html.parser')
    # menus, top bar, footer, carousels and cookie notice: Google may not quote them under a result,
    # so it takes the page's own description (its subtitle) instead
    for sel in ('.announce-bar', 'header.site-header > div', '.mobile-menu', 'footer > div',
                '.cg-stage', '.sector-grid', '.cookie-banner'):
        for el in soup.select(sel):
            if el.name in ('div', 'section', 'span'): el['data-nosnippet'] = ''
    for im in soup.select('img[src^="/assets/"]'):
        s = srcset_for(im['src'])
        if s and not im.has_attr('srcset'): im['srcset'], im['sizes'] = s
    # header photo of each page = the largest thing on screen: load it first, never lazily
    for box in soup.select('.page-head-bg, .hero-bg-slides'):
        imgs = box.find_all('img')
        if not imgs: continue
        first = imgs[0]
        if first.has_attr('loading'): del first['loading']
        first['fetchpriority'] = 'high'
        # Contacto slideshow: the other photos load after the page has finished loading
        if 'head-slides' in box.get('class', []) or 'hero-bg-slides' in box.get('class', []):
            for im in imgs[1:]:
                im['data-src'] = im['src']; del im['src']
                if im.has_attr('srcset'): im['data-srcset'] = im['srcset']; del im['srcset']
    for im in soup.select('img.hero-bg-img'):
        if im.has_attr('loading'): del im['loading']
        im['fetchpriority'] = 'high'
    # hero video: starts downloading after the page has loaded (poster shows meanwhile)
    for v in soup.select('video.hero-bg-video'):
        v['preload'] = 'none'
        for s in v.find_all('source'):
            s['data-src'] = s['src']; del s['src']
    return str(soup)
body = speed_body(body)

def lcp_preload(route):
    """the photo at the top of the page = the largest thing on screen: start downloading it first"""
    m = re.search(r'<main\b[^>]*\bid="view-%s".*?</main>' % VIEW_ALIAS.get(route, route), body, re.S)
    if not m: return ''
    other = 'only-gg' if route in GS_ROUTES else 'only-gs'
    attrs = None
    for x in re.finditer(r'class="(?:page-head-bg|hero-bg-slides)([^"]*)"[^>]*>\s*<img\b([^>]*)>', m.group(0)):
        if other not in x.group(1): attrs = x.group(2); break
    if not attrs: return ''
    a = dict(re.findall(r'([\w-]+)="([^"]*)"', attrs))
    if 'src' not in a: return ''
    extra = f' imagesrcset="{a["srcset"]}" imagesizes="{a.get("sizes", "100vw")}"' if 'srcset' in a else ''
    return f'<link rel="preload" as="image" href="{a["src"]}"{extra} fetchpriority="high">\n'

# ---------------------------------------------------------------- translate the markup per language
def frag(html_text):
    return list(BeautifulSoup(html_text, 'html.parser').contents)

def translated_body(L):
    soup = BeautifulSoup(body, 'html.parser')
    d, base = I18N[L], I18N['es']
    for el in soup.select('[data-i18n]'):
        k = el['data-i18n']
        v = d['texts'].get(k, base['texts'].get(k))
        if v is None: continue
        if k in ICONS: v = v.replace(ICON_TOKEN, ICONS[k])
        el.clear()
        for c in frag(v): el.append(c)
    for attr in ('alt', 'placeholder', 'title', 'aria-label'):
        for el in soup.select('[data-i18n-attr-%s]' % attr):
            k = el['data-i18n-attr-' + attr]
            v = d['attrs'].get(k, base['attrs'].get(k))
            if v is not None: el[attr] = v
    for v in soup.select('main.route-view[id^="view-"]'):
        pk = v['id'][5:]
        t = d['titles'].get(pk) or base['titles'].get(pk)
        if t: v['data-page-title'] = t
    for el in soup.select('[data-lang-option]'):
        cls = [c for c in el.get('class', []) if c != 'active']
        if el['data-lang-option'] == L: cls.append('active')
        el['class'] = cls
    for el in soup.select('[data-lang-current]'): el.string = L.upper()
    for el in soup.select('[data-lang-flag]'):
        if L in FLAGS:
            el.clear()
            for c in frag(FLAGS[L]): el.append(c)
    for a in soup.select('a[href^="#/"]'):
        r = a['href'][2:].split('?')[0].strip('/') or 'home'
        a['href'] = URLS[L].get(r, URLS[L]['home'])
    return str(soup)

MAIN_RE = re.compile(r'<main\b[^>]*\bid="view-([a-z0-9]+)"[^>]*>.*?</main>', re.S)
def page_body(tb, route):
    def keep(m):
        if m.group(1) != route: return ''
        return re.sub(r'(<main\b[^>]*?)\shidden=""', r'\1', m.group(0), count=1)
    return MAIN_RE.sub(keep, tb)

# ---------------------------------------------------------------- structured data
SOCIAL = ['https://www.instagram.com/greengroupsl/', 'https://www.facebook.com/people/GreenGroup/61574006326306/']
AREA = [{'@type': 'AdministrativeArea', 'name': 'Cataluña'}, {'@type': 'Country', 'name': 'España'}]
BUSINESS = {
    '@type': 'LocalBusiness', '@id': SITE + '/#business',
    'name': 'GreenGroup', 'alternateName': 'Green Group',
    # legalName y taxID: PENDIENTES (razón social y CIF)
    'url': SITE + '/', 'logo': SITE + '/icon-512.png', 'image': SITE + '/og-image.jpg',
    'telephone': '+34640297039', 'email': 'info@greengroupsl.com',
    'address': {'@type': 'PostalAddress', 'streetAddress': 'Pº del Vint i Dos de Juliol, 618, local', 'postalCode': '08222',
                'addressLocality': 'Terrassa', 'addressRegion': 'Barcelona', 'addressCountry': 'ES'},
    'openingHours': 'Mo-Fr 10:00-14:00',
    'areaServed': AREA,
    'sameAs': SOCIAL,
}
SECURITY = {
    '@type': 'Organization', '@id': SITE + '/#green-seguridad',
    'name': 'Green Seguridad', 'url': SITE + '/' + SEO['es']['seginicio']['slug'] + '/',
    'legalName': 'Green Seguridad y Vigilancia SL',   # nº de habilitación: RSP 2026/003; taxID (CIF): PENDIENTE
    'telephone': '+34640297039', 'email': 'info@greengroupsl.com', 'areaServed': AREA,
}
def plain(t): return re.sub(r'\s+', ' ', html.unescape(re.sub(r'<[^>]+>', ' ', t or ''))).strip()

def ld_json(L, route, page_url):
    T = lambda k: I18N[L]['texts'].get(k, I18N['es']['texts'].get(k, ''))
    title = lambda r: plain(I18N[L]['titles'].get(r) or I18N['es']['titles'].get(r))
    gs = route in GS_ROUTES
    graph = [BUSINESS] + ([SECURITY] if gs else [])
    if route == 'home':
        graph.append({'@type': 'WebSite', '@id': SITE + '/#website', 'url': SITE + '/', 'name': SITE_NAME, 'alternateName': ['GREEN GROUP', 'Grupo Green', 'greengroupsl.com'],
                      'inLanguage': L, 'publisher': {'@id': SITE + '/#business'}})
    else:
        crumbs = [(plain(T('nav_inicio')) or 'Inicio', SITE + URLS[L]['home'])]
        if gs and route != 'seginicio':
            crumbs.append((title('seginicio'), SITE + URLS[L]['seginicio']))
        elif route in SERVICE_ROUTES and not gs:
            crumbs.append((plain(T('nav_servicios')) or title('servicios'), SITE + URLS[L]['servicios']))
        crumbs.append((title(route), page_url))
        graph.append({'@type': 'BreadcrumbList', 'itemListElement': [
            {'@type': 'ListItem', 'position': i + 1, 'name': n, 'item': u} for i, (n, u) in enumerate(crumbs)]})
    if route in SERVICE_ROUTES:
        graph.append({'@type': 'Service', 'name': title(route), 'serviceType': title(route),
                      'description': SEO[L][route]['desc'], 'url': page_url, 'inLanguage': L,
                      'provider': {'@id': SITE + ('/#green-seguridad' if gs else '/#business')}, 'areaServed': AREA})
    mm = re.search(r'<main\b[^>]*\bid="view-%s".*?</main>' % VIEW_ALIAS.get(route, route), body, re.S)
    if mm and 'faq-section' in mm.group(0):
        sec = BeautifulSoup(mm.group(0), 'html.parser').select_one('.faq-section')
        qa = []
        if sec:
            for det in sec.select('details.faq-item'):
                if 'only-desktop' in det.get('class', []) or 'only-mobile' in det.get('class', []): pass
                q = det.select_one('summary [data-i18n]'); a = det.select_one('.faq-a [data-i18n]')
                if q and a:
                    qa.append({'@type': 'Question', 'name': plain(T(q['data-i18n'])),
                               'acceptedAnswer': {'@type': 'Answer', 'text': plain(T(a['data-i18n']))}})
        if qa: graph.append({'@type': 'FAQPage', 'inLanguage': L, 'mainEntity': qa})
    return dump({'@context': 'https://schema.org', '@graph': graph})

# ---------------------------------------------------------------- page head
def head(L, route, noindex=False):
    m = SEO[L][route]; esc = lambda t: html.escape(t, quote=True)
    page_url = SITE + (URLS[L][route] if route in URLS[L] else '/')
    alts = ''
    if not noindex:
        alts = ''.join(f'<link rel="alternate" hreflang="{x}" href="{SITE}{URLS[x][route]}">\n' for x in LANGS)
        alts += f'<link rel="alternate" hreflang="x-default" href="{SITE}{URLS["es"][route]}">\n'
    og_alt = ''.join(f'<meta property="og:locale:alternate" content="{OG_LOCALE[x]}">\n' for x in LANGS if x != L)
    seo_js = dump({'lang': L, 'route': route})
    return f'''<!doctype html>
<html lang="{L}"{' class="part-gs"' if route in GS_ROUTES else ''}>
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<meta name="format-detection" content="telephone=no,date=no,address=no,email=no">
<title>{esc(m['title'])}</title>
<meta name="description" content="{esc(m['desc'])}">
{'<meta name="robots" content="noindex,nofollow">' if DEMO else ('<meta name="robots" content="noindex,follow">' if noindex else '<meta name="robots" content="index,follow,max-image-preview:large">')}
{'' if noindex else f'<link rel="canonical" href="{page_url}">'}
{alts}{'' if noindex else lcp_preload(route)}<meta name="theme-color" content="{'#0D100F' if route in GS_ROUTES else '#1E2A31'}">
<link rel="icon" type="image/png" sizes="48x48" href="/favicon-48.png">
<link rel="icon" type="image/png" sizes="96x96" href="/favicon-96.png">
<link rel="icon" type="image/png" sizes="192x192" href="/favicon-192.png">
<link rel="icon" type="image/png" sizes="32x32" href="/favicon-32.png">
<link rel="icon" href="/favicon.ico" sizes="any">
<link rel="apple-touch-icon" href="/apple-touch-icon.png">
<meta property="og:type" content="website">
<meta property="og:site_name" content="{SITE_NAME}">
<meta property="og:title" content="{esc(m['title'])}">
<meta property="og:description" content="{esc(m['desc'])}">
<meta property="og:url" content="{page_url}">
<meta property="og:image" content="{SITE}/og-image.jpg">
<meta property="og:image:width" content="1200">
<meta property="og:image:height" content="630">
<meta property="og:locale" content="{OG_LOCALE[L]}">
{og_alt}<meta name="twitter:card" content="summary_large_image">
<meta name="twitter:title" content="{esc(m['title'])}">
<meta name="twitter:description" content="{esc(m['desc'])}">
<meta name="twitter:image" content="{SITE}/og-image.jpg">
{'' if noindex else '<script type="application/ld+json">' + ld_json(L, route, page_url) + '</script>'}
<script>window.__SEO__ = {seo_js};</script>
{head_part.strip()}
<link rel="stylesheet" href="{CSS_URL}">
<style>html,body{{margin:0;padding:0;background:#121A1F}}</style>
</head>
<body{' class="part-gs"' if route in GS_ROUTES else ''}>
'''

def foot(L):
    return f'\n<script src="{I18N_URL[L]}"></script>\n<script src="{APP_URL}"></script>\n</body>\n</html>\n'

# ---------------------------------------------------------------- write all pages
count = 0
for L in LANGS:
    tb = translated_body(L)
    for r in PAGES:
        rel = URLS[L][r].lstrip('/')
        folder = os.path.join(OUT, rel)
        os.makedirs(folder, exist_ok=True)
        page = head(L, r) + page_body(tb, VIEW_ALIAS.get(r, r)) + foot(L)
        # the header photos of the other part of the group are not needed on this page
        drop = 'only-gg' if r in GS_ROUTES else 'only-gs'
        page = re.sub(r'<div[^>]*class="page-head-bg[^"]*\b%s\b[^"]*"[^>]*>.*?</div>' % drop, '', page, flags=re.S)
        page = re.sub(r'\n{3,}', '\n\n', page)
        open(os.path.join(folder, 'index.html'), 'w', encoding='utf-8').write(page)
        count += 1
    if L == 'es':
        p404 = head('es', '404', noindex=True).replace('"route":"404"', '"route":"404"') + page_body(tb, '404') + foot('es')
        open(os.path.join(OUT, '404.html'), 'w', encoding='utf-8').write(re.sub(r'\n{3,}', '\n\n', p404))

# ---------------------------------------------------------------- robots, sitemap, headers
open(os.path.join(OUT, 'robots.txt'), 'w').write('User-agent: *\nAllow: /\n' if DEMO else f'User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n')
today = datetime.date.today().isoformat()
PRIO = {'home': '1.0', 'legal': '0.2', 'contacto': '0.8', 'servicios': '0.9'}
sm = ['<?xml version="1.0" encoding="UTF-8"?>',
      '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml">']
for r in PAGES:
    for L in LANGS:
        sm.append(f'<url><loc>{SITE}{URLS[L][r]}</loc><lastmod>{today}</lastmod>'
                  f'<priority>{PRIO.get(r, "0.8" if L == "es" else "0.6")}</priority>')
        for x in LANGS:
            sm.append(f'  <xhtml:link rel="alternate" hreflang="{x}" href="{SITE}{URLS[x][r]}"/>')
        sm.append(f'  <xhtml:link rel="alternate" hreflang="x-default" href="{SITE}{URLS["es"][r]}"/>')
        sm.append('</url>')
sm.append('</urlset>')
open(os.path.join(OUT, 'sitemap.xml'), 'w', encoding='utf-8').write('\n'.join(sm) + '\n')
open(os.path.join(OUT, '_headers'), 'w').write(
    '/assets/*\n  Cache-Control: public, max-age=31536000, immutable\n'
    '/*\n  X-Content-Type-Options: nosniff\n  Referrer-Policy: strict-origin-when-cross-origin\n  X-Frame-Options: SAMEORIGIN\n'
    + ('  X-Robots-Tag: noindex, nofollow\n' if DEMO else ''))
# old single-page addresses and common variants
U = URLS['es']
open(os.path.join(OUT, '_redirects'), 'w').write(
    '/es  /  301\n/es/*  /:splat  301\n/index.html  /  301\n'
    # direcciones de la web actual de greengroupsl.com
    '/index.php  /  301\n'
    f'/auxiliares.php  {U["auxiliares"]}  301\n'
    f'/controladores.php  {U["controladores"]}  301\n'
    f'/porteria.php  {U["conserje"]}  301\n'
    f'/parking.php  {U["parking"]}  301\n'
    f'/limpieza.php  {U["limpieza"]}  301\n'
    f'/contact.php  {U["contacto"]}  301\n'
    f'/faq.php  {U["contacto"]}  301\n'
    f'/trabajo.php  {U["nosotros"]}  301\n'
    f'/privacidad.php  {U["legal"]}  301\n'
    f'/terminos.php  {U["legal"]}  301\n'
    '/blog-1.php  /  301\n/blog-2.php  /  301\n/blog-3.php  /  301\n')

zp = os.path.join(ROOT, 'deploy.zip')
if os.path.exists(zp): os.remove(zp)
with zipfile.ZipFile(zp, 'w', zipfile.ZIP_DEFLATED) as z:
    for base, _, files in os.walk(OUT):
        for f in files:
            full = os.path.join(base, f); z.write(full, os.path.relpath(full, OUT))
tot = sum(os.path.getsize(os.path.join(b, f)) for b, _, fs in os.walk(OUT) for f in fs)
print(f'deploy/: {count} pages + 404, {len(used)} assets, {tot/1024/1024:.1f} MB; zip {os.path.getsize(zp)/1024/1024:.1f} MB')
