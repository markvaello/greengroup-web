#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""Genera dist/adaptable.html (web real, ordenador y móvil), dist/index.html (vista previa de ordenador) y dist/movil.html (vista previa de móvil)
de la web de Grupo Green. Estructura inspirada en la organización de la web de Grupo Eulen,
con contenido, fotos y marca de Grupo Green."""
import json, os, re, shutil, html
from content import *

ROOT = os.path.dirname(os.path.abspath(__file__))
DIST = os.path.join(ROOT, 'dist')
BLOG = sorted(json.load(open(os.path.join(ROOT, 'blog.json'), encoding='utf-8'))['posts'], key=lambda p: p['date'], reverse=True)
SVC = {s['id']: s for s in SERVICES}
MESES = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre']
def fecha(d):
    y, m, dd = d.split('-'); return f'{int(dd)} de {MESES[int(m)-1]} de {y}'

def esc(t): return html.escape(t, quote=True)
# fotos subidas para que se vea la cabeza entera de las personas
HEAD_POS = {'gs-dos': 'center 0%', 'gg-limpieza': 'center 0%', 'hero-19': 'center 6%'}

def img(photo, alt='', cls='', lazy=True):
    if not photo: return f'<div class="ph-empty {cls}" aria-hidden="true"><span class="ph-wing"></span></div>'
    n, pos = photo
    pos = HEAD_POS.get(n, pos)
    return f'<img class="{cls}" src="assets/{n}.webp" alt="{esc(alt)}" style="object-position:{pos}"{" loading=\"lazy\"" if lazy else ""} decoding="async"/>'

ARROW = '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12h14M13 6l6 6-6 6" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"/></svg>'
CARET = '<svg class="caret" viewBox="0 0 10 6" aria-hidden="true"><path d="M0 0h10L5 6z" fill="currentColor"/></svg>'
def ico(name):
    P = {
     'search': '<circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/>',
     'user': '<circle cx="12" cy="8" r="4"/><path d="M4 21c1.5-4 4.5-6 8-6s6.5 2 8 6"/>',
     'phone': '<path d="M5 4h4l2 5-2.5 1.5a11 11 0 0 0 5 5L15 13l5 2v4a2 2 0 0 1-2 2A16 16 0 0 1 3 6a2 2 0 0 1 2-2z"/>',
     'mail': '<rect x="3" y="5" width="18" height="14" rx="2"/><path d="M3 7l9 6 9-6"/>',
     'pin': '<path d="M12 21s-7-6.5-7-12a7 7 0 0 1 14 0c0 5.5-7 12-7 12z"/><circle cx="12" cy="9" r="2.5"/>',
     'clock': '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
     'insta': '<rect x="3" y="3" width="18" height="18" rx="5"/><circle cx="12" cy="12" r="4"/><circle cx="17.5" cy="6.5" r="1"/>',
     'fb': '<path d="M14 8h3V4h-3a4 4 0 0 0-4 4v3H7v4h3v7h4v-7h3l1-4h-4V8z"/>',
     'shirt': '<path d="M8 3l4 3 4-3 5 3-2 5-3-1v11H8V10l-3 1-2-5z"/><path d="M12 6v15"/>',
     'id': '<rect x="3" y="4" width="18" height="16" rx="2"/><circle cx="9" cy="11" r="2.5"/><path d="M5.5 17c.8-2 2-3 3.5-3s2.7 1 3.5 3M14 9h5M14 13h4"/>',
     'build': '<path d="M3 21h18M5 21V8l7-4 7 4v13M9 21v-6h6v6M9 11h.01M15 11h.01"/>',
     'head': '<path d="M4 14v-2a8 8 0 0 1 16 0v2"/><rect x="3" y="13" width="4" height="6" rx="1.5"/><rect x="17" y="13" width="4" height="6" rx="1.5"/><path d="M19 19c0 2-2 2.5-5 2.5"/>',
     'menu': '<path d="M3 6h18M3 12h18M3 18h18"/>',
     'close': '<path d="M5 5l14 14M19 5L5 19"/>',
     'play': '<path d="M8 5v14l11-7z"/>',
    }
    return f'<svg class="i" viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round">{P[name]}</svg>'

def car_nav(center=False):
    return f'''<div class="car-nav{' center' if center else ''}"><button class="car-prev" type="button" aria-label="Anterior">{ARROW}</button><div class="car-dots"></div><button class="car-next" type="button" aria-label="Siguiente">{ARROW}</button></div>'''

def cname(c, tag='p', banner=False):
    if banner and c['circ'] == 'circ-gs':
        sp = lambda w: ''.join(f'<span>{ch}</span>' for ch in w)
        return f'<span class="cn"><img class="cn-logo" src="assets/{c["circ"]}.webp" alt="" loading="lazy" width="160" height="160"/><span class="cn-tx cn-gs"><b aria-label="GREEN">{sp("GREEN")}</b><small aria-label="Seguridad">{sp("Seguridad")}</small></span></span>'
    return f'<span class="cn"><img class="cn-logo" src="assets/{c["circ"]}.webp" alt="" loading="lazy" width="160" height="160"/><span class="cn-tx"><b>{c["name"]}</b><small>{c["short"]}</small></span></span>'

def link(r): return f'#/{r}' if r != 'home' else '#/'

# ---------------------------------------------------------------- cabecera
NAV_SVC = [('seguridad', 'Seguridad y vigilancia'), ('limpieza', 'Limpieza'), ('eventos', 'Servicios integrales'), ('auxiliares', 'Servicios auxiliares'), ('mantenimiento', 'Ingeniería y mantenimiento'), ('jardineria', 'Jardinería')]

def header():
    svc = ''.join(f'<li><a href="#/{r}" data-route="{r}">{n}</a></li>' for r, n in NAV_SVC)
    sec = ''.join(f'<li><a href="#/{r}" data-route="{r}">{n}</a></li>' for n, _, r in SECTORS)
    msvc = '<li><a href="#/servicios">Todos los servicios</a></li>' + ''.join(f'<li><a href="#/{r}">{n}</a></li>' for r, n in NAV_SVC)
    return f'''<header class="site-header" id="top">
<div class="hd-in">
<a class="hd-logo" href="#/" aria-label="Grupo Green, inicio"><img src="assets/logo-grupo-green.webp" alt="Grupo Green" width="728" height="200"/></a>
<nav class="hd-nav" aria-label="Principal">
<div class="dd"><a class="dd-btn" href="#/servicios" data-route="servicios">SERVICIOS {CARET}</a><div class="dd-panel"><p class="dd-eyebrow">NUESTROS SERVICIOS</p><ul class="dd-cols">{svc}</ul></div></div>
<div class="dd"><button class="dd-btn" type="button" aria-expanded="false">SECTORES {CARET}</button><div class="dd-panel"><p class="dd-eyebrow">DÓNDE PRESTAMOS NUESTROS SERVICIOS</p><ul class="dd-cols">{sec}</ul></div></div>
<a class="hd-link" href="#/grupo" data-route="grupo">NOSOTROS</a><a class="hd-link" href="#/actualidad" data-route="actualidad">BLOG</a>
</nav>
<div class="hd-tools"><a class="hd-phone" href="tel:{PHONE_TEL}">{ico('phone')}<span>{PHONE}</span></a><a class="hd-quote" href="#/contacto" data-route="contacto">CONTACTO</a></div>
<button class="burger" type="button" aria-label="Abrir menú" aria-expanded="false">{ico('menu')}</button>
</div>
</header>
<div class="m-menu" aria-hidden="true">
<div class="m-head"><img src="assets/logo-grupo-green.webp" alt="Grupo Green" width="728" height="200"/><button class="m-close" type="button" aria-label="Cerrar menú">{ico('close')}</button></div>
<nav class="m-nav">
<a href="#/">Inicio</a>
<details><summary>Servicios {CARET}</summary><ul>{msvc}</ul></details>
<details><summary>Sectores {CARET}</summary><ul>{sec}</ul></details>
<a href="#/grupo">Nosotros</a><a href="#/actualidad">Blog</a><a href="#/contacto">Contacto</a>
</nav>
<a class="m-call" href="tel:{PHONE_TEL}">{ico('phone')} {PHONE}</a>
</div>'''

# ---------------------------------------------------------------- piezas
def card(photo, title, text, href, more='Ver detalles', i=0, num=None, items=None):
    lst = f'<ul class="fcard-list">{"".join(f"<li>{x}</li>" for x in items)}</ul>' if items else ''
    return f'''<article class="fcard{' fcard-r' if i % 2 == 0 else ''}">
<a class="fcard-img" href="{href}" tabindex="-1"><span class="bracket" aria-hidden="true"><span class="bk bk-t"><i class="h"></i><i class="v"></i></span><span class="bk bk-b"><i class="v"></i><i class="h"></i></span></span>{img(photo, title)}</a>
{f'<span class="fcard-n">{num}</span>' if num else ''}<h3><a href="{href}">{title}</a></h3><p>{text}</p>{lst}<a class="more" href="{href}">{more} {ARROW}</a>
</article>'''

def statement(t, sid=''):
    return f'<section class="statement reveal"{f" id={chr(34)}{sid}{chr(34)}" if sid else ""}><div class="wrap"><p>{t}</p></div></section>'

def news_card(p):
    return f'''<article class="ncard"><a class="ncard-img" href="#/{p["id"]}" tabindex="-1">{img((p["img"], p.get("pos", "center")), p["title"])}</a>
<time>{fecha(p["date"])}</time><h3><a href="#/{p["id"]}">{esc(p["title"])}</a></h3><a class="btn-line" href="#/{p["id"]}">Leer artículo</a></article>'''

FORM_SVC = [
    ('seguridad', 'Seguridad y vigilancia', ['Vigilancia de instalaciones', 'Videovigilancia', 'Sistemas de seguridad', 'Aerovigilancia', 'Centros de control', 'Seguridad para eventos', 'Recintos deportivos']),
    ('limpieza', 'Limpieza e higiene industrial', ['Housekeeping', 'Limpieza industrial', 'Higiene y control', 'Bioseguridad', 'Limpieza y desinfección', 'Limpieza de fin de obra', 'Limpieza convencional', 'Limpiezas puntuales']),
    ('eventos', 'Servicios integrales', ['Mantenimiento de instalaciones', 'Instalaciones técnicas', 'Climatización', 'Servicios energéticos', 'Edificios', 'Operarios de logística']),
    ('auxiliares', 'Servicios auxiliares', ['Conserjería', 'Portería', 'Aparcamientos', 'Controladores de accesos', 'Socorristas', 'Auxiliares de servicio', 'Recepción y atención al público']),
    ('mantenimiento', 'Ingeniería y mantenimiento', ['Mantenimiento de edificios', 'Mantenimiento preventivo', 'Electricidad', 'Fontanería', 'Pintura', 'Pequeñas reparaciones']),
    ('jardineria', 'Jardinería', ['Mantenimiento de jardines', 'Poda y desbroce', 'Sistemas de riego', 'Zonas verdes', 'Plantación y reposición', 'Limpieza de zonas exteriores']),
]
FORM_SVC_JSON = json.dumps({n: subs for _, n, subs in FORM_SVC}, ensure_ascii=False)

def fld(label, name, typ='text', req=True, extra='', cls=''):
    return f'<label class="cf-f{(" " + cls) if cls else ""}"><input type="{typ}" name="{name}" placeholder=" "{" required" if req else ""} {extra}/><span>{label}{"<i>*</i>" if req else ""}</span></label>'

def contact_form(subject=''):
    gen = ''.join(f'<option value="{n}"{" selected" if sid == subject else ""}>{n}</option>' for sid, n, _ in FORM_SVC)
    bld = '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><path d="M3 21h18M5 21V5l8-2v18M13 8h6v13M8 8h2M8 12h2M8 16h2M16 12h1M16 16h1"/></svg>'
    usr = '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.6" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="8" r="4"/><path d="M4 21c1.5-4 4.5-6 8-6s6.5 2 8 6"/></svg>'
    chk = '<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="2.4" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12.5l4.5 4.5L19 7.5"/></svg>'
    return f'''<section class="form-sec reveal" id="formulario"><div class="wrap form-grid">
<div class="form-intro"><h2>Pongámonos en contacto</h2><p>Cuéntenos sus necesidades para recibir una propuesta a medida, sin compromiso.</p>
<ul class="contact-list"><li>{ico('phone')}<a href="tel:{PHONE_TEL}">{PHONE}</a></li><li>{ico('mail')}<a href="mailto:{EMAIL}">{EMAIL}</a></li><li>{ico('pin')}<span>{ADDR}</span></li><li>{ico('clock')}<span>Horario de oficina: de 10.00h a 14.00h</span></li></ul>
</div>
<form class="cf" data-cf novalidate>
<div class="cf-q"><p class="cf-qt">¿Es usted una empresa?<i>*</i></p>
<div class="cf-seg" role="radiogroup" aria-label="¿Es usted una empresa?">
<label class="cf-opt"><input type="radio" name="tipo" value="empresa" required/><span class="cf-ic">{bld}</span><span class="cf-ot"><b>Sí</b><small>Soy una empresa</small></span><span class="cf-tick">{chk}</span></label>
<label class="cf-opt"><input type="radio" name="tipo" value="particular" required/><span class="cf-ic">{usr}</span><span class="cf-ot"><b>No</b><small>Soy un particular</small></span><span class="cf-tick">{chk}</span></label>
</div><p class="cf-hint">Elija una opción para continuar.</p></div>
<div class="cf-body">
<div class="cf-sec cf-svc"><p class="cf-st"><span>1</span>Servicio</p>
<div class="cf-2"><label class="cf-f cf-sel"><select name="servicio" required data-gen><option value="" disabled{"" if subject else " selected"} hidden></option>{gen}</select><span>Servicio general<i>*</i></span></label>
<label class="cf-f cf-sel"><select name="servicio_especifico" data-spec disabled><option value="" selected></option></select><span>Servicio específico</span></label></div></div>
<div class="cf-sec" data-only="empresa"><p class="cf-st"><span>2</span>Datos de la empresa</p>
<div class="cf-2">{fld('Nombre de la empresa', 'empresa')}{fld('NIF', 'nif', extra='maxlength="9" pattern="[A-Za-z0-9]{{8,9}}" autocapitalize="characters" data-nif')}</div></div>
<div class="cf-sec" data-only="particular"><p class="cf-st"><span>2</span>Motivo</p>
<label class="cf-f cf-sel"><select name="motivo" required><option value="" selected disabled hidden></option><option>Solicitar presupuesto</option><option>Solicitar información</option></select><span>Motivo de la consulta<i>*</i></span></label></div>
<div class="cf-sec cf-contact"><p class="cf-st"><span>3</span>Datos de contacto</p>
<div class="cf-2">{fld('Nombre', 'nombre', cls='cf-name')}<span data-only="particular">{fld('Apellidos', 'apellidos')}</span></div>
<div class="cf-2">{fld('Correo electrónico', 'email', 'email')}{fld('Teléfono', 'telefono', 'tel', extra='inputmode="tel"')}</div>
<label class="cf-f cf-ta"><textarea name="mensaje" rows="3" placeholder=" "></textarea><span>Mensaje (opcional)</span></label></div>
<div class="cf-end"><div class="cf-legal">
<label class="cf-chk"><input type="checkbox" name="privacidad" required/><span class="cf-box">{chk}</span><span>He leído y entendido la información facilitada y consiento el tratamiento de mis datos de carácter personal, según la <a href="#/aviso-legal">política de privacidad</a>.<i>*</i></span></label>
<label class="cf-chk"><input type="checkbox" name="comunicaciones"/><span class="cf-box">{chk}</span><span>Autorizo a Grupo Green a enviarme información relativa a las actividades, productos o servicios de las empresas del grupo.</span></label></div>
<div class="cf-foot"><button class="cf-btn" type="submit"><span>Enviar solicitud</span>{ARROW}</button><p class="cf-req"><i>*</i> Campos obligatorios</p></div></div>
</div>
<div class="cf-ok" hidden><span class="cf-ok-ic">{chk}</span><h3>¡Gracias! Hemos recibido su solicitud</h3><p>Le responderemos en menos de 24 horas laborables.</p></div>
</form>
</div></section>'''

def hero_imgs():
    return ''.join(f'<img src="assets/hero-{i:02d}.webp" alt="" decoding="async" data-k="K{i}"' + (f' style="object-position:{HEAD_POS[f"hero-{i:02d}"]}"' if f"hero-{i:02d}" in HEAD_POS else '') + '/>' for i in HERO_ORDER)

def page_head(title, lede, photo, crumbs, slides=False):
    cr = ' <span>›</span> '.join(f'<a href="{h}">{t}</a>' if h else f'<span>{t}</span>' for t, h in crumbs)
    bg = f'<div class="phead-slides" aria-hidden="true">{hero_imgs()}</div>' if slides else img(photo, title, 'phead-bg', lazy=False)
    return f'''<section class="phead{'' if photo or slides else ' phead-empty'}">{bg}<div class="phead-sh"></div>
<div class="wrap phead-in"><p class="crumbs">{cr}</p><h1>{title}</h1><p class="phead-lede">{lede}</p></div></section>'''

def other_services(cur):
    items = ''.join(f'<a href="#/{s["id"]}">{s["name"]}</a>' for s in SERVICES if s['id'] != cur)
    return f'<section class="others reveal"><div class="wrap"><p class="eyebrow">Otros servicios del grupo</p><div class="others-row">{items}</div></div></section>'

# ---------------------------------------------------------------- inicio
SHORT = {'sector-museos': 'Museos'}
CARD_NAME = {'sector-parques': 'Parques empresariales'}
# Inicio · «Servicios para cada necesidad»: una tarjeta por servicio principal
SVC_CARDS = [
    ('Limpieza industrial', 'Naves, plantas de producción, maquinaria e instalaciones solares.', 'limpieza', ('hero-09', 'center 40%')),
    ('Seguridad y vigilancia', 'Vigilantes de seguridad habilitados de Green Seguridad, de día y de noche.', 'seguridad', ('gs-tres', 'center 30%')),
    ('Aerovigilancia', 'Vigilancia con drones para grandes superficies, polígonos y plantas.', 'seguridad', ('hero-20', 'center 40%')),
    ('Conserjería', 'Conserjes y porteros para comunidades, oficinas y edificios corporativos.', 'auxiliares', ('gg-portada', 'center 50%')),
    ('Limpieza y desinfección', 'Espacios de trabajo, zonas comunes y superficies de contacto limpios y seguros.', 'limpieza', ('hero-11', 'center 40%')),
    ('Videovigilancia', 'Cámaras y supervisión remota de sus instalaciones, conectadas con nuestro equipo.', 'seguridad', ('sec-video', 'center 50%')),
    ('Jardinería', 'Cuidado de jardines y zonas verdes durante todo el año.', 'jardineria', ('hero-03', 'center 40%')),
    ('Housekeeping', 'Limpieza de habitaciones y zonas de hotel con los estándares que piden sus huéspedes.', 'limpieza', ('gg-limpieza', 'center 30%')),
    ('Ingeniería y mantenimiento', 'Mantenimiento de instalaciones, climatización y personal de montaje.', 'mantenimiento', ('hero-14', 'center 30%')),
    ('Auxiliares de servicio', 'Control de accesos, información y apoyo en edificios, recintos y eventos.', 'auxiliares', ('gg-estadio', 'center 40%')),
]
TICKER = [n for n, _, _ in SECTORS]

def ticker():
    items = ''.join(f'<li><a href="#/{r}" data-route="{r}">{SHORT.get(r, n)}{ARROW}</a></li>' for n, _, r in SECTORS)
    js = "(function(){var l=document.querySelector('.sect-band-list');if(!l||l.closest('.sect-band-track'))return;var m=document.createElement('div');m.className='sect-band-mq';var t=document.createElement('div');t.className='sect-band-track';l.parentNode.insertBefore(m,l);m.appendChild(t);t.appendChild(l);var c=l.cloneNode(true);c.setAttribute('aria-hidden','true');c.querySelectorAll('a').forEach(function(a){a.tabIndex=-1});t.appendChild(c)})();"
    return f'<section class="sect-band" aria-label="Nuestros clientes"><div class="wrap sect-band-in"><p class="sect-band-h">Especialización en <b>sectores</b></p><ul class="sect-band-list">{items}</ul></div></section>\n<script>{js}</script>'

MAPA = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'mapa-cat.svg'), encoding='utf-8').read()

BANNER_TAGS = [
    ['Videovigilancia', 'Sistemas de seguridad', 'Aerovigilancia', 'Centros de control'],
    ['Conserjería', 'Portería', 'Aparcamientos', 'Auxiliares'],
    ['Housekeeping', 'Limpieza industrial', 'Higiene y control', 'Bioseguridad'],
    ['Ingeniería', 'Mantenimiento', 'Montajes', 'Jardinería'],
]

SUBS_TITLE = {'eventos': 'Nuestros servicios integrales'}

def home():
    banners = [
      ('circ-gs', 'Seguridad y vigilancia', 'para empresas, establecimientos y eventos', ('gs-dos', 'center 25%'), 'seguridad'),
      ('circ-gg', 'Servicios auxiliares', 'control de accesos, conserjería, portería y parking', ('gg-estadio', '70% 45%'), 'auxiliares'),
      ('circ-city', 'Limpieza e higiene industrial', 'limpieza diaria, por horas o puntual', ('gg-limpieza', 'center 35%'), 'limpieza'),
      ('circ-trego', 'Servicios integrales', 'para comunidades, empresas e instalaciones', ('hero-12', 'center 45%'), 'eventos'),
    ]
    bn = ''.join(f'''<a class="banner" href="#/{r}"><div class="banner-tx"><span class="banner-logo">{cname(dict(next(c for c in COMPANIES if c["circ"]==lg), **({'short': 'Servicios de seguridad'} if lg == 'circ-gs' else {})))}</span><h3>{t}</h3><p class="banner-sub">{''.join(f'<span><i class="bdot"></i>{x}</span>' for x in tags)}</p><span class="banner-more">Más información {ARROW}</span></div><div class="banner-img">{img(ph, t)}</div></a>''' for (lg, t, s, ph, r), tags in zip(banners, BANNER_TAGS))
    svc_n = dict(NAV_SVC)
    comp_svc = {'Green Group': ['auxiliares'], 'Green Seguridad': ['seguridad'], 'City Serveis': ['limpieza'], 'Trego Group': ['eventos', 'mantenimiento', 'jardineria']}
    comp = ''.join(card(c['photo'], c['name'], c['text'], f'#/{c["link"]}', i=i, num=' · '.join(svc_n[k] for k in comp_svc.get(c['name'], [])).upper() or None) for i, c in enumerate(COMPANIES))
    svc = ''.join(card(ph, t, tx, f'#/{r}', i=i) for i, (t, tx, r, ph) in enumerate(SVC_CARDS))
    news = ''.join(f'''<div class="news-slide"><a class="news-img" href="#/{p["id"]}" tabindex="-1">{img((p["img"], p.get("pos", "center")), p["title"])}</a>
<div class="news-tx"><time>{fecha(p["date"])}</time><h3><a href="#/{p["id"]}">{esc(p["title"])}</a></h3><p>{esc(p["excerpt"])}</p><a class="btn-line" href="#/{p["id"]}">Ver detalles</a></div></div>''' for p in BLOG[:4])
    sectors = ''.join(f'''<a class="sector" href="#/{r}">{img(ph, n)}<span class="sector-sh"></span><b>{CARD_NAME.get(r, n)}</b>{ARROW}</a>''' for n, ph, r in SECTORS)
    logos = ''.join(f'<a class="logo-wall-i" href="#/{c["link"]}">{cname(c)}</a>' for c in COMPANIES)
    return f'''<main class="view" id="view-home" data-title="Grupo Green · Seguridad, servicios auxiliares, eventos, limpieza, jardinería y mantenimiento">
<section class="hero"><div class="hero-slides" aria-hidden="true">{''.join(f'<img src="assets/hero-{i:02d}.webp" alt="" decoding="async" data-k="K{i}"' + (f' style="object-position:{HEAD_POS[f"hero-{i:02d}"]}"' if f"hero-{i:02d}" in HEAD_POS else '') + '/>' for i in HERO_ORDER)}</div><div class="hero-veil"></div><div class="hero-tx"><h1><span>Cuidamos</span><span>lo que importa</span></h1></div></section>
{ticker()}
{statement('<b>Cuidar lo que importa</b> es estar cerca, conocer sus necesidades y su forma de trabajar.<br/><span>Compromiso, eficacia y excelencia</span>', 'intro')}
<section class="sectors reveal"><div class="wrap sectors-grid"><div class="sectors-tx"><h2>Presentes en el sector de actividad de cada cliente</h2>
<p>En Grupo Green trabajamos con <b>comunidades, empresas, hoteles, recintos y organizadores de eventos</b>. Conocemos las necesidades de cada sector y adaptamos el servicio a cada uno.</p></div>
<div class="car car-sectors" data-per="3"><div class="car-track">{sectors}</div>{car_nav()}</div></div></section>
<section class="figures reveal"><div class="wrap"><h2>Grupo Green somos <u>todos</u></h2>
<svg class="fig-curl" viewBox="0 0 120 120" aria-hidden="true"><defs><linearGradient id="figCurlG" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="var(--gold)"/><stop offset="1" stop-color="var(--green)"/></linearGradient></defs><path class="fig-curl-p" pathLength="1" d="M24 3C12 28 10 56 22 76C34 95 56 102 80 101C90 101 98 100 106 99" fill="none" stroke="url(#figCurlG)" stroke-width="4" stroke-linecap="round"/><path class="fig-curl-h" pathLength="1" d="M94 89L108 99L94 109" fill="none" stroke="var(--green)" stroke-width="4" stroke-linecap="round" stroke-linejoin="round"/></svg>
<div class="fig-row">
<div class="fig"><p class="fig-k">Más de:</p><p class="fig-n" data-count="150">+150</p><p class="fig-u">profesionales</p><small>En toda Cataluña</small></div>
<div class="fig"><p class="fig-k">Más de:</p><p class="fig-n" data-count="15">+15</p><p class="fig-u">años de experiencia</p><small>Estando siempre a su servicio</small></div>
<div class="fig"><p class="fig-k">Más de:</p><p class="fig-n" data-count="200">+200</p><p class="fig-u">clientes</p><small>Que confían en nosotros cada día</small></div>
</div></div></section>
<section class="intro reveal"><div class="wrap"><h2 class="h-big">Servicios para <u>cada necesidad</u>.</h2>
<div class="cols-txt"><p>Vivimos un momento en el que cada cliente necesita soluciones distintas. En <b>Grupo Green</b> combinamos servicios para que usted tenga <b>todo resuelto con una sola empresa</b>.</p>
<p>Gracias a la experiencia de nuestros equipos y a nuestra forma de trabajar, cercana y seria, <b>crecemos con nuestros clientes</b>.</p></div>
<div class="car car-cards" data-per="2"><div class="car-track">{svc}</div>{car_nav(True)}</div></div></section>
<section class="zonas zonas-emp reveal" id="zonas"><div class="wrap"><div class="zonas-grid"><div class="zonas-tx"><p class="eyebrow">Zonas de servicio</p><h2 class="h-big">Presentes en <br/><u>toda Cataluña</u></h2>
<p>Nuestra <b>sede principal está en Barcelona</b>. Desde aquí damos servicio en las cuatro provincias de Cataluña, con equipos que conocen cada zona.</p>
<ul class="zonas-list"><li class="hq"><b>Barcelona</b><span>Sede principal</span></li><li><b>Girona</b><span>Servicio en toda la provincia</span></li><li><b>Lleida</b><span>Servicio en toda la provincia</span></li><li><b>Tarragona</b><span>Servicio en toda la provincia</span></li></ul></div>
<div class="zonas-map">{MAPA}</div></div>
<div class="car car-banners" data-per="1"><div class="car-track">{bn}</div>{car_nav()}</div></div></section>
<section class="join reveal">{img(('gg-igualada', 'center 40%'), '', 'join-bg')}<div class="join-sh"></div><div class="wrap join-in"><h2>En constante búsqueda de talento</h2>
<p>Buscamos personas responsables, motivadas y con ganas de crecer. Si quiere formar parte de un equipo profesional y en crecimiento, este es su sitio.</p>
<div class="join-row"><div>{ico('shirt')}<b>Ofertas activas</b><span>todo el año</span></div><div>{ico('id')}<b>Formación</b><span>continua</span></div><div>{ico('build')}<b>Servicios</b><span>en toda Cataluña</span></div><div>{ico('head')}<b>Un equipo</b><span>que le acompaña</span></div></div>
<a class="btn-ghost" href="#/empleo">ACCEDA A SU NUEVA OPORTUNIDAD LABORAL</a></div></section>
<section class="press reveal"><div class="wrap"><h2 class="h-big">Últimas noticias de Grupo <span style="color:var(--green)">Green</span></h2><div class="press-row press-4">{''.join(news_card(p) for p in BLOG[:4])}</div></div></section>
</main>'''

# ---------------------------------------------------------------- páginas de servicio
def service(s):
    tiles = ''.join(f'''<div class="tile{'' if ph else ' tile-empty'}">{img(ph, t)}<span class="tile-sh"></span><b>{t}</b></div>''' for t, ph in s['subs'])
    # why: foto del punto 01; why4: foto fija del punto 04
    w4 = s.get('why4')
    why4 = f' data-p4="assets/{w4[0]}.webp|{w4[1]}"' if w4 else ''
    why = ''.join(f'''<details class="why-i"{' open' if i == 0 else ''}><summary><span>{t}</span><b>{i+1:02d}</b></summary><p>{d}</p></details>''' for i, (t, d) in enumerate(WHY))
    paras = ''.join(f'<p>{p}</p>' for p in s['paras'])
    return f'''<main class="view" id="view-{s["id"]}" data-title="{s["title"]} · Grupo Green" hidden>
{page_head(s['title'], s['lede'], s['photo'], [('Inicio', '#/'), ('Servicios', None), (s['name'], None)])}
{statement(f'En <b>Grupo Green</b> le ofrecemos {s["name"].lower()} <b>con personal propio, formado y cercano</b>, adaptado a lo que usted necesita.')}
<section class="split reveal"><div class="wrap split-grid"><div class="split-tx"><h2>{s['h2']}</h2>{paras}<a class="btn" href="#formulario">SOLICITE INFORMACIÓN</a></div>
<div class="split-img"><span class="bracket" aria-hidden="true"><span class="bk bk-t"><i class="h"></i><i class="v"></i></span><span class="bk bk-b"><i class="v"></i><i class="h"></i></span></span>{img(s['side'], s['title'])}</div></div></section>
<section class="subs reveal"><div class="wrap"><h2 class="h-mid">{SUBS_TITLE.get(s["id"], "Nuestros servicios de " + s["name"].lower())}</h2><div class="tiles">{tiles}</div></div></section>
<section class="why reveal"><div class="wrap why-grid"><div><h2 class="h-mid">¿Por qué confiar en Grupo Green?</h2><div class="why-list">{why}</div></div>
<div class="why-img"{why4}><span class="bracket" aria-hidden="true"><span class="bk bk-t"><i class="h"></i><i class="v"></i></span><span class="bk bk-b"><i class="v"></i><i class="h"></i></span></span>{img(s.get('why') or s['photo'] or ('gs-dos', 'center 25%'), '')}<span class="why-bar"></span></div></div></section>
{contact_form(s['id'])}
{other_services(s['id'])}
</main>'''

SVC_NAME = {'seguridad': 'Seguridad y vigilancia', 'mantenimiento': 'Ingeniería y mantenimiento'}
SVC_IMG = {'seguridad': ('sec-tornos', 'center 45%'), 'auxiliares': ('gg-conserje-2', 'center 85%'), 'limpieza': ('gg-limpieza', 'center 40%'), 'mantenimiento': ('hero-14', 'center 40%'), 'jardineria': ('hero-15', 'center 40%'), 'eventos': ('gg-estadio', '70% 45%')}
TEAM = [('gs-tres', 'center 30%'), ('gg-malalts', 'center 60%'), ('gs-dos', 'center 25%'), ('gg-azul', 'center 40%'), ('gg-conserje-2', 'center 85%')]

SPLIT_TITLE = {'sector-industria': 'Servicios industriales'}

def sector_page(s):
    names = {x['id']: x['name'] for x in SERVICES}
    cards = ''.join(f'''<a class="sec-svc" href="#/{v[0]}">{img(v[3] if len(v) > 3 else SVC_IMG[v[0]], '')}<span class="sec-svc-sh"></span><b>{SVC_NAME.get(v[0], v[1])}</b><span class="sec-svc-go">{ARROW}</span></a>''' for i, v in enumerate(s['svcs']))
    why = ''.join(f'''<details class="why-i"{' open' if i == 0 else ''}><summary><span>{t}</span><b>{i+1:02d}</b></summary><p>{d}</p></details>''' for i, (t, d) in enumerate(WHY))
    paras = ''.join(f'<p>{p}</p>' for p in s['paras'])
    others = ''.join(f'<a href="#/{x["id"]}">{x["name"]}</a>' for x in SECTORS_FULL if x['id'] != s['id'])
    return f'''<main class="view" id="view-{s["id"]}" data-title="{s["name"]} · Grupo Green" hidden>
{page_head(s['name'], s['lede'], s['photo'], [('Inicio', '#/'), ('Sectores', None), (s['name'], None)])}
<section class="split reveal"><div class="wrap split-grid"><div class="split-tx"><h2>{SPLIT_TITLE.get(s['id'], 'Servicios para ' + s['name'].lower())}</h2>{paras}<a class="btn" href="#formulario">SOLICITE INFORMACIÓN</a></div>
<div class="split-img"><span class="bracket" aria-hidden="true"><span class="bk bk-t"><i class="h"></i><i class="v"></i></span><span class="bk bk-b"><i class="v"></i><i class="h"></i></span></span>{img(s['side'], s['name'])}</div></div></section>
<section class="sec-svcs reveal"><div class="wrap"><h2 class="h-mid">Soluciones integrales para {s['name'].lower()}</h2><div class="sec-svc-grid">{cards}</div></div></section>
<section class="why reveal"><div class="wrap why-grid"><div><h2 class="h-mid">¿Por qué confiar en Grupo Green?</h2><div class="why-list">{why}</div></div>
<div class="why-img"><span class="bracket" aria-hidden="true"><span class="bk bk-t"><i class="h"></i><i class="v"></i></span><span class="bk bk-b"><i class="v"></i><i class="h"></i></span></span>{img((TEAM[0] if s['id'] == 'sector-logistica' else TEAM[[x for x in SECTORS_FULL if x['id'] != 'sector-logistica'].index(s) % len(TEAM)]), '')}<span class="why-bar"></span></div></div></section>
{contact_form()}
<section class="others reveal"><div class="wrap"><p class="eyebrow">Otros sectores</p><div class="others-row">{others}</div></div></section>
</main>'''

# ---------------------------------------------------------------- otras páginas

# ---------------------------------------------------------------- página general de servicios
SVC_OVERVIEW = [
    ('seguridad', 'Seguridad y vigilancia', 'Vigilantes de seguridad habilitados de Green Seguridad, videovigilancia y aerovigilancia, de día y de noche.', ('gs-tres', 'center 30%')),
    ('limpieza', 'Limpieza', 'Limpieza de oficinas, naves e industria, housekeeping para hoteles y limpieza y desinfección con City Serveis.', ('gg-limpieza', 'center 35%')),
    ('eventos', 'Servicios integrales', 'Trego Group: instalaciones técnicas, climatización, servicios energéticos y operarios de logística.', ('sec-logistica', '60% 60%')),
    ('auxiliares', 'Servicios auxiliares', 'Controladores de accesos, conserjería, recepción, socorristas y gestión de parking con GreenGroup.', ('gg-portada', 'center 50%')),
    ('mantenimiento', 'Ingeniería y mantenimiento', 'Mantenimiento preventivo y correctivo de edificios: electricidad, fontanería, pintura y reparaciones.', ('hero-08', 'center 45%')),
    ('jardineria', 'Jardinería', 'Mantenimiento de jardines y zonas verdes, poda, desbroce y sistemas de riego.', ('hero-03', 'center 45%')),
]
CLIENT_SLOTS = 10

def servicios():
    tiles = ''.join(f'''<a class="svx" href="#/{r}">{img(ph, n)}<span class="svx-sh"></span><span class="svx-tx"><b>{n}</b><span class="svx-d">{d}</span><span class="svx-go">Ver servicio {ARROW}</span></span></a>''' for r, n, d, ph in SVC_OVERVIEW)
    slot = ''.join('<li class="cl-slot"><span>Logo de cliente</span></li>' for _ in range(CLIENT_SLOTS))
    return f'''<main class="view" id="view-servicios" data-title="Servicios · Grupo Green" hidden>
{page_head('Nuestros servicios', 'Seguridad, limpieza, servicios integrales, auxiliares, mantenimiento y jardinería, con un solo interlocutor.', None, [('Inicio', '#/'), ('Servicios', None)], slides=True)}
<section class="svo-intro reveal"><div class="wrap svo-grid"><div class="svo-tx"><p class="eyebrow">Grupo Green</p><h2 class="h-big">Todo lo que su empresa necesita, <u>en un solo grupo</u></h2>
<p>En Grupo Green reunimos cuatro empresas especializadas para que usted tenga <b>todos sus servicios con un único contrato y un responsable</b> que conoce su edificio. Trabajamos en <b>toda Cataluña</b> y seguimos creciendo: estamos en plena expansión para llegar a nuevas zonas y nuevos clientes.</p></div>
<div class="svo-stats"><div><b data-count="6">+6</b><span>servicios especializados</span></div><div><b data-count="200">+200</b><span>clientes confían en nosotros</span></div><div><b data-count="150">+150</b><span>profesionales en plantilla</span></div><div><b class="svo-cat">4</b><span>provincias: toda Cataluña, y en expansión</span></div></div></div></section>
<section class="svo-list reveal"><div class="wrap"><h2 class="h-big">Servicios que ofrecemos <u>a las empresas</u></h2><div class="svx-grid">{tiles}</div></div></section>
<section class="svo-clients reveal"><div class="wrap"><h2 class="h-big">Más de <u>200 clientes</u> en toda Cataluña</h2><p class="svo-cl-sub">Empresas, hoteles, comunidades y administraciones que confían en Grupo Green.</p></div>
<div class="cl-mq"><div class="cl-track"><ul class="cl-list">{slot}</ul><ul class="cl-list" aria-hidden="true">{slot}</ul></div></div></section>
</main>
'''

def grupo():
    # Página Nosotros: rediseñada desde la propia web (valores y formulario de empleo)
    return open(os.path.join(ROOT, 'view-grupo.html'), encoding='utf-8').read()

MESES = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre']

def blog_months():
    groups = {}
    for p in BLOG: groups.setdefault(p['date'][:7], []).append(p)
    out = ''
    for ym in sorted(groups, reverse=True):
        y, m = ym.split('-')
        out += f'''<section class="press press-month reveal"><div class="wrap"><h2 class="press-mh">{MESES[int(m)-1].capitalize()} de {y}</h2><div class="press-row press-4">{''.join(news_card(p) for p in groups[ym])}</div></div></section>'''
    return out

def actualidad():
    return f'''<main class="view" id="view-actualidad" data-title="Blog · Grupo Green" hidden>
{page_head('Actualidad y noticias', 'Actualidad de la industria, las grandes empresas y los hoteles, y cómo le ayudamos con limpieza, seguridad privada y mantenimiento.', ('hero-14', 'center 40%'), [('Inicio', '#/'), ('Blog', None)])}
{blog_months()}
</main>'''

def post(p):
    body = ''.join(f'<p>{x}</p>' for x in p['body'])
    src = ''.join(f'<li><a href="{esc(u)}" target="_blank" rel="noopener">{esc(t)}</a></li>' for t, u in p.get('sources', []))
    return f'''<main class="view" id="view-{p["id"]}" data-title="{esc(p["title"])} · Grupo Green" hidden>
{page_head(esc(p['title']), fecha(p['date']), (p['img'], p.get('pos', 'center')), [('Inicio', '#/'), ('Blog', '#/actualidad'), ('Artículo', None)])}
<article class="post wrap reveal"><p class="post-lede">{esc(p['excerpt'])}</p>{body}{f'<div class="post-src"><b>Fuentes</b><ul>{src}</ul></div>' if src else ''}<a class="btn-line" href="#/actualidad">Volver al blog</a></article>
</main>'''

def contacto():
    return f'''<main class="view" id="view-contacto" data-title="Contacto · Grupo Green" hidden>
{page_head('Contacto', 'Estamos a su disposición para cualquier consulta o presupuesto.', None, [('Inicio', '#/'), ('Contacto', None)], slides=True)}
{contact_form()}
</main>'''

def legal():
    return f'''<main class="view" id="view-aviso-legal" data-title="Aviso legal · Grupo Green" hidden>
{page_head('Aviso legal y privacidad', 'Información legal de la web de Grupo Green.', None, [('Inicio', '#/'), ('Aviso legal', None)])}
<article class="post wrap"><p><b>Titular:</b> Green Group Serveis Integrals S.L. · CIF B19393933 · {ADDR.replace(' · ', ', ')} · {EMAIL}</p>
<p>Los servicios de seguridad privada los presta Green Seguridad y Vigilancia SL (CIF B44751030; nº de inscripción en el Registro Nacional de Seguridad Privada: RSP 2026/003), con domicilio en Calle La Rasa, 11, Despacho 4, 08221 Terrassa (Barcelona).</p>
<p>Los datos que nos envíe a través de los formularios se usarán solo para responder a su consulta. Puede pedir el acceso, la rectificación o la supresión de sus datos escribiendo a {EMAIL}.</p>
<p><i>Texto provisional: pendiente de revisar con la asesoría de la empresa.</i></p></article>
</main>'''

def footer():
    svc = ''.join(f'<li><a href="#/{r}">{n}</a></li>' for r, n in NAV_SVC)
    ft_tags = {'Green Group': BANNER_TAGS[1], 'Green Seguridad': BANNER_TAGS[0], 'City Serveis': BANNER_TAGS[2], 'Trego Group': BANNER_TAGS[3]}
    comps = ''.join(f'<div class="ft-comp"><a href="#/{c["link"]}">{cname(c)}</a><ul>{"".join(f"<li>{o}</li>" for o in ft_tags.get(c["name"], c["offer"]))}</ul></div>' for c in COMPANIES)
    return f'''<footer class="site-footer"><div class="wrap ft-grid">
<div class="ft-brand"><a class="ft-gg ft-logo" href="#/grupo"><img src="assets/logo-grupo-green.webp" alt="Grupo Green" width="728" height="200" loading="lazy"/></a><p>Seguridad y vigilancia, servicios auxiliares, limpieza e higiene industrial y servicios integrales.</p></div>
<div><p class="ft-h">GRUPO GREEN</p><ul><li><a href="#/grupo">Nosotros</a></li><li><a href="#/actualidad">Blog</a></li><li><a href="#/empleo">Trabaje con nosotros</a></li><li><a href="#/contacto">Contacto</a></li></ul></div>
<div><p class="ft-h">Servicios</p><ul>{svc}</ul></div>
<div><p class="ft-h">Contacto</p><ul class="ft-contact"><li>{ico('phone')}<a href="tel:{PHONE_TEL}">{PHONE}</a></li><li>{ico('mail')}<a href="mailto:{EMAIL}">{EMAIL}</a></li><li>{ico('pin')}<span>{ADDR}</span></li><li>{ico('clock')}<span>Horario de oficina:<br/>de 10.00h a 14.00h</span></li></ul></div>
<div><p class="ft-h">Síganos</p><ul class="ft-social"><li><a href="{INSTAGRAM}" target="_blank" rel="noopener">{ico('insta')} Instagram</a></li><li><a href="{FACEBOOK}" target="_blank" rel="noopener">{ico('fb')} Facebook</a></li></ul></div>
</div><div class="wrap ft-comps"><p class="ft-h">Empresas del grupo</p><div class="ft-comps-grid">{comps}</div></div><div class="wrap ft-bottom"><span>© 2026 Grupo Green · Green Group Serveis Integrals S.L.</span><span><a href="#/aviso-legal">Aviso legal</a><a href="#/aviso-legal">Política de privacidad</a><a href="#/aviso-legal">Uso de cookies</a></span></div></footer>'''

# ---------------------------------------------------------------- montaje
def build():
    css = open(os.path.join(ROOT, 'site.css'), encoding='utf-8').read()
    js = open(os.path.join(ROOT, 'site.js'), encoding='utf-8').read()
    views = home() + servicios() + ''.join(service(s) for s in SERVICES) + ''.join(sector_page(s) for s in SECTORS_FULL) + grupo() + actualidad() + ''.join(post(p) for p in BLOG) + contacto() + legal()
    page = f'''<!DOCTYPE html>
<html lang="es"><head><meta charset="utf-8"/><meta name="viewport" content="width=device-width, initial-scale=1"/>
<title>Grupo Green · Seguridad, servicios auxiliares, eventos, limpieza, jardinería y mantenimiento</title>
<meta name="description" content="Grupo Green: seguridad, servicios auxiliares, eventos, limpieza, jardinería y mantenimiento en Cataluña y el resto de España."/>
<style>
{css}
</style></head><body>
{header()}
{views}
{footer()}
<nav class="m-bar" aria-label="Contacto rápido"><a class="m-bar-call" href="tel:{PHONE_TEL}">{ico('phone')}<span><small>24 h</small>Llámenos</span></a><a class="m-bar-quote" href="#/contacto">Pedir presupuesto</a></nav>
<script>window.GG_SVC={FORM_SVC_JSON};</script>
<script>
{js}
</script></body></html>'''
    os.makedirs(DIST, exist_ok=True)
    if os.path.exists(os.path.join(DIST, 'assets')): shutil.rmtree(os.path.join(DIST, 'assets'))
    shutil.copytree(os.path.join(ROOT, 'assets'), os.path.join(DIST, 'assets'))
    # web adaptable normal (la que hay que publicar en el dominio: cambia sola entre ordenador y móvil)
    open(os.path.join(DIST, 'adaptable.html'), 'w', encoding='utf-8').write(page)
    # vista previa de ordenador: siempre el diseño de ordenador, también al abrirla desde un móvil
    # (la página entera se escala al ancho de la pantalla)
    desk = page
    for q in ('820', '900', '1100'): desk = desk.replace(f'@media (max-width:{q}px)', '@media not all')
    desk = desk.replace('@media (min-width:821px)', '@media all')
    desk = desk.replace('</style>', 'html{-webkit-text-size-adjust:100%;text-size-adjust:100%}html.tactil .hero{height:820px}</style>', 1)
    fit = ("<script>(function(){var d=document.documentElement;function f(){"
           "var t=matchMedia('(pointer:coarse)').matches,ref=t?1440:Math.max(1280,screen.width||1440),w=window.innerWidth;"
           "d.classList.toggle('tactil',t);d.style.zoom=w<ref?String(w/ref):'';}"
           "f();addEventListener('resize',f);})();</script>")
    desk = desk.replace('</head>', fit + '</head>', 1)
    open(os.path.join(DIST, 'index.html'), 'w', encoding='utf-8').write(desk)
    # vista previa de móvil: el diseño de móvil siempre activo, en un marco de 390 px
    m = page.replace('@media (max-width:820px)', '@media all').replace('@media (min-width:821px)', '@media not all')
    m = m.replace('</style>', 'html{background:#24302A}body{max-width:390px;margin:0 auto;overflow-x:clip;box-shadow:0 0 0 1px rgba(47,168,102,.4),0 30px 80px rgba(0,0,0,.5)}'
                  '.site-header,.m-menu,.m-bar{left:max(0px,calc(50% - 195px)) !important;right:max(0px,calc(50% - 195px)) !important;width:auto !important}</style>', 1)
    m = m.replace('<html lang="es">', '<html lang="es" class="mobile-preview">', 1)
    open(os.path.join(DIST, 'movil.html'), 'w', encoding='utf-8').write(m)
    print('ok', len(page) // 1024, 'KB,', 1 + len(SERVICES) + 4 + len(BLOG) + 1, 'páginas')

if __name__ == '__main__':
    build()
