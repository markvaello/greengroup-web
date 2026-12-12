#!/usr/bin/env python3
"""Genera src/body.html (y los textos en español de src/i18n.json) de la web de Green.
Cada elemento con data-i18n lleva su texto en español dentro; sync de i18n lo hace build_i18n.py."""
import json, html, re, sys
OUT = sys.argv[1]
import os
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.dirname(HERE)
SVG = json.load(open(os.path.join(HERE, 'svg.json')))

def svg(name, cls=None):
    s = SVG[name]
    if cls is not None:
        if re.search(r'class="[^"]*"', s[:200]):
            s = re.sub(r'class="[^"]*"', f'class="{cls}"', s, count=1)
        else:
            s = s.replace('<svg', f'<svg class="{cls}"', 1)
    if 'aria-hidden' not in s[:200]:
        s = s.replace('<svg', '<svg aria-hidden="true"', 1)
    return s

# ------------------------------------------------------------------ datos
TEL = '640 29 70 39'; TEL_H = 'tel:+34640297039'
WA = 'https://wa.me/34640297039?text=Hola%2C%20me%20gustar%C3%ADa%20recibir%20informaci%C3%B3n%20sobre%20vuestros%20servicios'
EMAIL = 'info@greengroupsl.com'
ADDR = 'Pº del Vint i Dos de Juliol, 618, local · 08222 Terrassa (Barcelona)'
HOURS = 'Lunes a viernes, de 10:00 a 14:00'
IG = 'https://www.instagram.com/greengroupsl/'
FB = 'https://www.facebook.com/people/GreenGroup/61574006326306/'
P = '[PENDIENTE]'

KEYS = {}
def T(tag, key, text, cls=None, attrs=''):
    """element with data-i18n; registers text"""
    if key in KEYS and KEYS[key] != text:
        raise SystemExit(f'clave {key} con dos textos distintos:\n{KEYS[key]}\n{text}')
    KEYS[key] = text
    c = f' class="{cls}"' if cls else ''
    a = f' {attrs}' if attrs else ''
    return f'<{tag}{c} data-i18n="{key}"{a}>{text}</{tag}>'

ATTRS = {}
def A(key, text):
    if key in ATTRS and ATTRS[key] != text: raise SystemExit('attr ' + key)
    ATTRS[key] = text
    return key

def img(name, alt_key, alt, extra='', pos=None, lazy=True):
    st = f' style="object-position:{pos}"' if pos else ''
    ld = ' loading="lazy"' if lazy else ''
    return f'<img alt="{html.escape(alt)}" data-i18n-attr-alt="{A(alt_key, alt)}"{ld} src="@@ASSET:{name}@@"{st}{extra}/>'

# ------------------------------------------------------------------ piezas comunes
def btn(href, key, text, cls='btn-brass', ext=False):
    t = ' rel="noopener" target="_blank"' if ext else ''
    return f'<a class="btn {cls}" href="{href}"{t}><span class="btn-label" data-i18n="{key}">{reg(key, text)}</span></a>'
def reg(key, text):
    if key in KEYS and KEYS[key] != text: raise SystemExit('clave ' + key)
    KEYS[key] = text; return text

def crumbs(items):
    out = [f'<a data-i18n="nav_inicio" href="#/">{reg("nav_inicio", "Inicio")}</a>']
    for href, key, text in items:
        out.append('<span data-i18n="bc_sep">/</span>')
        out.append(f'<a data-i18n="{key}" href="{href}">{reg(key, text)}</a>' if href else f'<span data-i18n="{key}">{reg(key, text)}</span>')
    reg('bc_sep', '/')
    return '<p class="breadcrumb">' + ' '.join(out) + '</p>'

def page_head(route, bg, crumb, h1key, h1, lede, lede_m=None, slides=None):
    if slides:
        imgs = ''.join(f'<img alt=""{" class=\"is-on\"" if i == 0 else ""} decoding="async" src="@@ASSET:{n}@@" style="object-position:{p}"/>' for i, (n, p) in enumerate(slides))
        bgh = f'<div aria-hidden="true" class="page-head-bg head-slides" data-interval="5000">{imgs}</div>'
    elif bg:
        n, key, alt, pos = bg
        bgh = f'<div class="page-head-bg">{img(n, key, alt, pos=pos, lazy=False)}</div>'
    else:
        bgh = ''
    ld = (T('p', route + '_lede', lede, 'lede only-desktop') + '\n' + T('p', route + '_lede_m', lede_m, 'lede only-mobile')) if lede_m else T('p', route + '_lede', lede, 'lede')
    return f'''<header class="page-head">
{bgh}
<div class="container page-head-inner">
{crumb}
{T('h1', h1key, h1, 'h-display', 'style="margin-top:20px"')}
{ld}
</div>
</header>'''

def checklist(prefix, items, cls='check-list'):
    return f'<ul class="{cls}">' + '\n'.join(T('li', f'{prefix}{i+1}', t) for i, t in enumerate(items)) + '</ul>'

def tags(prefix, items):
    return '<div class="tag-list">' + '\n'.join(T('span', f'{prefix}{i+1}', t, 'tag') for i, t in enumerate(items)) + '</div>'

def cta(bg, key, h2, p, buttons):
    n, akey, alt, pos = bg
    b = '\n'.join(buttons)
    return f'''<section class="cta-band">
<div class="cta-band-bg">{img(n, akey, alt, pos=pos)}</div>
<div class="container cta-inner">
<div class="reveal">
{T('h2', key + '_h', h2, 'h-1', 'style="margin-top:18px"')}
{T('p', key + '_p', p, 'lede', 'style="margin-top:16px;max-width:52ch;color:var(--ink-text-dim)"')}
</div>
<div class="cta-actions reveal">
{b}
</div>
</div>
</section>'''

def why(prefix, title, items, icons, dark=True):
    cards = ''.join(f'''<div class="value-card reveal">
<div class="std-head"><div class="std-ico" aria-hidden="true">{svg(icons[i % len(icons)], '')}</div>
{T('h3', f'{prefix}_t{i+1}', t)}</div>
{T('p', f'{prefix}_d{i+1}', d)}
</div>''' for i, (t, d) in enumerate(items))
    sec = 'section-dark' if dark else 'section-paper2'
    return f'''<section class="section {sec} why-sec">
<div class="container">
<div class="reveal" style="max-width:700px;margin-bottom:56px">
{T('h2', prefix + '_title', title, 'h-1')}
</div>
<div class="grid-3">{cards}</div>
</div>
</section>'''

def faq(prefix, title, lede, qa, sec='section-paper', sid=None):
    items = '\n'.join(f'''<details class="faq-item">
<summary>{T('span', f'{prefix}_q{i+1}', q)}<span aria-hidden="true" class="faq-icon"></span></summary>
<div class="faq-a">{T('p', f'{prefix}_a{i+1}', a)}</div>
</details>''' for i, (q, a) in enumerate(qa))
    idattr = f' id="{sid}"' if sid else ''
    return f'''<section class="section {sec} faq-section"{idattr}>
<div class="container faq-wrap">
<div class="faq-head reveal">
{T('h2', prefix + '_title', title, 'h-1')}
{T('p', prefix + '_lede', lede, 'lede', 'style="margin-top:18px;color:var(--body-dim)"')}
</div>
<div class="faq-list reveal">
{items}
</div>
</div>
</section>'''

def feature(prefix, h2, paras, list_title, items, photo, sec='section-paper'):
    n, akey, alt, pos = photo
    ps = '\n'.join(T('p', f'{prefix}_p{i+1}', p, 'lede' if i == 0 else 'feat-p', 'style="margin-top:20px;color:var(--body-dim)"') for i, p in enumerate(paras))
    lt = T('h3', prefix + '_lt', list_title, 'list-title') if list_title else ''
    return f'''<section class="section {sec} consj-feature-section svc-feature">
<div class="container">
<div class="consj-feature-grid reveal">
<div>
{T('h2', prefix + '_h2', h2, 'h-2')}
{ps}
</div>
<div>{lt}{checklist(prefix + '_f', items)}</div>
<div class="consj-img-col"><div class="consj-side-photo">{img(n, akey, alt, pos=pos)}</div></div>
</div>
</div>
</section>'''

def tagband(prefix, title, items, extra=''):
    return f'''<section class="section section-navy tag-band">
<div class="container">
<div class="reveal" style="max-width:700px;margin-bottom:36px">
{T('h2', prefix + '_title', title, 'h-1', 'style="color:var(--ink-text)"')}
</div>
<div class="reveal">{tags(prefix + '_tag', items)}</div>
{extra}
</div>
</section>'''

def main(route, title, inner):
    return f'<main class="route-view" data-page-title="{html.escape(title)}" hidden="" id="view-{route}">\n{inner}\n</main>'

CTA_PRES = lambda: btn('#/contacto', 'btn_presupuesto', 'Solicita presupuesto')
CTA_CONT = lambda: btn('#/contacto', 'btn_contactar', 'Contactar', 'btn-ghost-dark')
GS_PRES = lambda: btn('#/segcontacto', 'btn_presupuesto', 'Solicita presupuesto')
GS_CONT = lambda: btn('#/segcontacto', 'btn_contactar', 'Contactar', 'btn-ghost-dark')

# ------------------------------------------------------------------ cabecera
def brands(where):
    gg = f'''<a aria-label="GreenGroup — Inicio" class="brand brand-gg" data-i18n-attr-aria-label="{A('a_brand_gg', 'GreenGroup — Inicio')}" data-route="home" href="#/">
<img alt="GreenGroup" class="brand-logo brand-logo-color" src="@@ASSET:logo-gg@@" width="700" height="146"/><img alt="" aria-hidden="true" class="brand-logo brand-logo-white" src="@@ASSET:logo-gg-white@@" width="700" height="146"/>
<span class="brand-tag" data-i18n="brand_tag_gg">{reg('brand_tag_gg', 'Servicios auxiliares')}</span>
</a>'''
    gs = f'''<a aria-label="Green Seguridad — Seguridad privada" class="brand brand-gs" data-i18n-attr-aria-label="{A('a_brand_gs', 'Green Seguridad — Seguridad privada')}" data-route="seginicio" href="#/seginicio">
<img alt="" aria-hidden="true" class="brand-mark" src="@@ASSET:logo-gs@@" width="399" height="400"/>
<span class="brand-word"><span class="brand-word-main">GREEN</span><span class="brand-word-sub">SEGURIDAD</span><span class="brand-tag" data-i18n="brand_tag_gs">{reg('brand_tag_gs', 'Seguridad privada')}</span></span>
</a>'''
    return gg + '\n' + gs

SVC_GG = [('controladores', 'svc_ctrl', 'Controladores de acceso', 'svc_ctrl_s', 'Control de entradas, credenciales y flujo de personas'),
          ('auxiliares', 'svc_aux', 'Auxiliares de servicio', 'svc_aux_s', 'Atención, rondas de supervisión y apoyo operativo'),
          ('conserje', 'svc_cons', 'Portería y conserjería', 'svc_cons_s', 'Atención diaria en comunidades, oficinas y edificios'),
          ('parking', 'svc_park', 'Parking', 'svc_park_s', 'Control y gestión de aparcamientos'),
          ('limpieza', 'svc_limp', 'Limpieza', 'svc_limp_s', 'Limpieza diaria, por horas o puntual')]
SVC_GS = [('seguridad', 'gs_vig', 'Vigilantes de seguridad', 'gs_vig_s', 'Seguridad privada con vigilantes habilitados'),
          ('segeventos', 'gs_ev', 'Seguridad para eventos', 'gs_ev_s', 'Conciertos, festivales, fiestas y deporte'),
          ('segempresas', 'gs_emp', 'Empresas y comercios', 'gs_emp_s', 'Oficinas, naves, comercios y centros logísticos'),
          ('segcomunidades', 'gs_com', 'Comunidades y urbanizaciones', 'gs_com_s', 'Portales, garajes y zonas comunes'),
          ('seghoteles', 'gs_hot', 'Hoteles y establecimientos', 'gs_hot_s', 'Hoteles, restaurantes, ocio y locales')]
SVC_GS_DD = SVC_GS[1:]   # desplegable «Servicios» de Green Seguridad
GG_ROUTES = 'servicios,' + ','.join(r for r, *_ in SVC_GG)
GS_ROUTES = 'seginicio,segservicios,' + ','.join(r for r, *_ in SVC_GS)
GS_SVC_ROUTES = 'segservicios,' + ','.join(r for r, *_ in SVC_GS_DD)

def dd(items):
    return '\n'.join(f'<li><a data-route="{r}" href="#/{r}">{T("strong", k, t)}{T("small", ks, s)}</a></li>' for r, k, t, ks, s in items)

wa_svg = svg('wa', 'announce-whatsapp-ico')
ann_items = f'''<a class="announce-item announce-link" href="{TEL_H}"><span data-i18n="ann_tel">{reg('ann_tel', 'Teléfono y WhatsApp')}</span>: {TEL}</a><a class="announce-item announce-link" href="mailto:{EMAIL}">{EMAIL}</a><span class="announce-item"><span data-i18n="ann_hours">{reg('ann_hours', 'Horario de oficina: lunes a viernes, de 10:00 a 14:00')}</span></span><a class="announce-item announce-whatsapp" href="{WA}" rel="noopener" target="_blank">{wa_svg}<span>WhatsApp</span></a>'''
header = f'''<a class="skip-link" data-i18n="skip" data-skip-link="" href="#">{reg('skip', 'Ir al contenido')}</a>
<div class="announce-bar">
<div class="announce-viewport">
<div class="announce-track">
<div class="announce-track-group">{ann_items}</div>
<div class="announce-track-group" aria-hidden="true">{ann_items.replace('<a ', '<a tabindex="-1" ')}</div>
</div>
</div>
</div>
<header class="site-header">
<div class="container">
{brands('header')}
<nav aria-label="Principal" data-i18n-attr-aria-label="{A('a_nav', 'Principal')}">
<ul class="nav-desktop nav-gg">
<li><a class="nav-link" data-i18n="nav_inicio" data-route="home" href="#/">Inicio</a></li>
<li class="has-dropdown">
<a class="nav-link" data-route="servicios" data-route-group="{GG_ROUTES}" href="#/servicios"><span data-i18n="nav_servicios">{reg('nav_servicios', 'Servicios')}</span> {svg('caret')}</a>
<ul class="dropdown">
{dd(SVC_GG)}
</ul>
</li>
<li><a class="nav-link" data-i18n="nav_nosotros" data-route="nosotros" href="#/nosotros">{reg('nav_nosotros', 'Nosotros')}</a></li>
<li><a class="nav-link" data-i18n="nav_blog" data-route="blog" data-route-group="BLOGGG" href="#/blog">{reg('nav_blog', 'Blog')}</a></li>
<li><a class="nav-link" data-i18n="nav_contacto" data-route="contacto" href="#/contacto">{reg('nav_contacto', 'Contacto')}</a></li>
<li><a class="nav-link nav-link-2l nav-switch nav-to-gs" data-i18n="nav_to_gs" data-route="seginicio" data-route-group="{GS_ROUTES}" href="#/seginicio">{reg('nav_to_gs', 'Seguridad privada')}</a></li>
</ul>
<ul class="nav-desktop nav-gs">
<li><a class="nav-link" data-i18n="nav_inicio" data-route="seginicio" href="#/seginicio">Inicio</a></li>
<li><a class="nav-link" data-i18n="nav_gs_inicio" data-route="seguridad" href="#/seguridad">{reg('nav_gs_inicio', 'Vigilantes')}</a></li>
<li class="has-dropdown">
<a class="nav-link" data-route="segservicios" data-route-group="{GS_SVC_ROUTES}" href="#/segservicios"><span data-i18n="nav_servicios">Servicios</span> {svg('caret')}</a>
<ul class="dropdown">
{dd(SVC_GS_DD)}
</ul>
</li>
<li><a class="nav-link" data-i18n="nav_blog" data-route="segblog" data-route-group="BLOGGS" href="#/segblog">Blog</a></li>
<li><a class="nav-link" data-i18n="nav_contacto" data-route="segcontacto" href="#/segcontacto">Contacto</a></li>
<li><a class="nav-link nav-link-2l nav-switch nav-to-gg" data-i18n="nav_to_gg" data-route="home" href="#/">{reg('nav_to_gg', 'Servicios auxiliares')}</a></li>
</ul>
</nav>
<div class="header-actions">
<button aria-expanded="false" aria-label="Abrir menú" class="burger" data-i18n-attr-aria-label="{A('a_open', 'Abrir menú')}"><span></span><span></span><span></span></button>
</div>
</div>
</header>'''

def mob_group(gid, key, label, items, first):
    lis = f'<li><a data-i18n="{first[0]}" data-route="{first[2]}" href="#/{first[2]}">{reg(first[0], first[1])}</a></li>\n' if first else ''
    lis += '\n'.join(f'<li><a data-i18n="{k}" data-route="{r}" href="#/{r}">{t}</a></li>' for r, k, t, *_ in items)
    return f'''<li>
<button aria-controls="{gid}" aria-expanded="false" class="mobile-expand">
<span class="mobile-group-label" style="padding:20px 4px 0 4px"><span data-i18n="{key}">{reg(key, label)}</span><span class="mobile-expand-icon" aria-hidden="true">{svg('caret-m')}</span></span>
</button>
<ul class="mobile-sub" id="{gid}">
{lis}
</ul>
</li>'''

social = f'''<a aria-label="Instagram" href="{IG}" rel="noopener" target="_blank"><svg aria-hidden="true" fill="none" viewbox="0 0 24 24" xmlns="http://www.w3.org/2000/svg"><rect height="18" rx="5" stroke="currentColor" stroke-width="1.6" width="18" x="3" y="3"></rect><circle cx="12" cy="12" r="4.2" stroke="currentColor" stroke-width="1.6"></circle><circle cx="17.4" cy="6.6" fill="currentColor" r="1.1"></circle></svg></a>
<a aria-label="Facebook" href="{FB}" rel="noopener" target="_blank">{svg('facebook')}</a>'''

mobile = f'''<div aria-label="Menú" aria-modal="true" class="mobile-menu" data-i18n-attr-aria-label="{A('a_menu', 'Menú')}" role="dialog">
<div class="mobile-menu-top">
{brands('menu')}
<button aria-label="Cerrar menú" class="mobile-close" data-i18n-attr-aria-label="{A('a_close', 'Cerrar menú')}"></button>
</div>
<ul class="mobile-nav">
<li><a data-i18n="nav_inicio" data-route="home" href="#/">Inicio</a></li>
{mob_group('mob-servicios', 'mob_servicios', 'Servicios auxiliares', SVC_GG, ('mob_todos', 'Todos los servicios', 'servicios'))}
{mob_group('mob-seguridad', 'mob_seguridad', 'Seguridad privada', [('seguridad', 'nav_gs_inicio', 'Vigilantes'), ('segservicios', 'mob_gs_servicios', 'Todos los servicios')] + SVC_GS_DD, ('mob_gs_inicio', 'Inicio seguridad privada', 'seginicio'))}
<li><a data-i18n="nav_nosotros" data-route="nosotros" href="#/nosotros">Nosotros</a></li>
<li class="only-gg"><a data-i18n="nav_blog" data-route="blog" href="#/blog">Blog</a></li>
<li class="only-gs"><a data-i18n="nav_blog" data-route="segblog" href="#/segblog">Blog</a></li>
<li class="only-gg"><a data-i18n="nav_contacto" data-route="contacto" href="#/contacto">Contacto</a></li>
<li class="only-gs"><a data-i18n="nav_contacto" data-route="segcontacto" href="#/segcontacto">Contacto</a></li>
</ul>
<div class="mobile-cta-block">
<div class="mm-contact">
<div class="mm-line"><b data-i18n="ann_tel">Teléfono y WhatsApp</b><a href="{TEL_H}">{TEL}</a></div>
<div class="mm-line"><b data-i18n="lbl_email">{reg('lbl_email', 'Email')}</b><a href="mailto:{EMAIL}">{EMAIL}</a></div>
</div>
<div class="mm-btns">
<a class="btn btn-ghost-dark" href="{TEL_H}">{svg('phone')}<span class="btn-label" data-i18n="btn_llamar">{reg('btn_llamar', 'Llamar ahora')}</span></a>
<a class="btn btn-brass" href="{WA}" rel="noopener" target="_blank">{svg('wa', 'btn-ico btn-ico-wa')}<span class="btn-label" data-i18n="btn_wa">{reg('btn_wa', 'Escribir por WhatsApp')}</span></a>
</div>
<div class="mm-social">
{social}
</div>
</div>
</div>'''

# ------------------------------------------------------------------ INICIO
hero_stats = '\n'.join(f'<a class="hero-stat" data-route="{r}" href="#/{r}"><b data-i18n="{k}">{t}</b><span data-i18n="{ks}">{s}</span></a>' for r, k, t, ks, s in SVC_GG[:4])
for r, k, t, ks, s in SVC_GG + SVC_GS: reg(k, t); reg(ks, s)
reg('mob_gs_servicios', 'Todos los servicios')

def svc_card(n, route, tkey, title, dkey, desc, dkey_m, desc_m, photo, extra_cls=''):
    pn, ak, alt, pos = photo
    return f'''<a class="service-card-link reveal{extra_cls}" href="#/{route}">
<div class="service-card">
<div class="card-head"><span class="service-card-num">{n:02d}</span>
{T('h3', tkey, title)}</div>
{T('p', dkey, desc, 'only-desktop')}
{T('p', dkey_m, desc_m, 'only-mobile')}
<div class="service-card-media">
<div class="service-card-img">{img(pn, ak, alt, pos=pos)}</div>
<span class="service-card-cta" data-i18n="btn_ver_servicio">{reg('btn_ver_servicio', 'Ver servicio')}</span>
</div>
</div>
</a>'''

ALT = {
 'malalts': ('alt_malalts', 'Equipo de GreenGroup en la entrada de una fiesta nocturna'),
 'igualada': ('alt_igualada', 'Equipo de GreenGroup en las gradas de un pabellón deportivo'),
 'clotilde': ('alt_clotilde', 'Auxiliar de GreenGroup frente al escenario de un festival al aire libre'),
 'azul': ('alt_azul', 'Personal de GreenGroup en la entrada de un local'),
 'costabreve': ('alt_costabreve', 'Controladores de acceso de GreenGroup en la entrada de un local de ocio'),
 'lasala': ('alt_lasala', 'Auxiliar de GreenGroup en el acceso a una sala de eventos'),
 'hero': ('alt_hero', 'Auxiliar de GreenGroup junto a las gradas de un campo de fútbol'),
 'coche': ('alt_coche', 'Vehículo de empresa de GreenGroup'),
 'gsdos': ('alt_gsdos', 'Vigilantes de seguridad de Green Seguridad en un evento'),
 'gstres': ('alt_gstres', 'Personal de Green Seguridad y GreenGroup en el montaje de un evento'),
 'gsigualada': ('alt_gsigualada', 'Vigilante de seguridad de Green Seguridad en un pabellón deportivo'),
 'gsconfeti': ('alt_gsconfeti', 'Vigilante de seguridad de Green Seguridad junto al escenario de un concierto'),
 'ph': ('alt_ph', 'Foto provisional, pendiente de foto real'),
 'igfest': ('alt_igfest', 'Vigilante de Green Seguridad en un concierto al aire libre'),
 'ignoche': ('alt_ignoche', 'Vigilante de Green Seguridad en el acceso nocturno a un evento'),
 'iglobby': ('alt_iglobby', 'Vigilante de Green Seguridad en el vestíbulo de un equipamiento cultural'),
 'igcasal': ('alt_igcasal', 'Personal de GreenGroup y de Green Seguridad en un equipamiento cultural'),
 'ceo': ('alt_ceo', 'Edmond, CEO de GreenGroup'),
 'conserje1': ('alt_conserje1', 'Auxiliar de GreenGroup en los jardines de una comunidad residencial con piscina'),
 'conserje2': ('alt_conserje2', 'Auxiliar de GreenGroup en los jardines de una urbanización al anochecer'),
 'parking': ('alt_parking', 'Auxiliar de GreenGroup en un aparcamiento, entre dos deportivos'),
 'cycling': ('alt_cycling', 'Personal y vehículo de GreenGroup en un evento ciclista solidario en Barcelona'),
 'hotelarts': ('alt_hotelarts', 'Vehículo y personal de GreenGroup en el Port Olímpic de Barcelona, con el Hotel Arts al fondo'),
}
def ph(k, name, pos='center 50%'): a, t = ALT[k]; return (name, a, t, pos)

home = main('home', 'GREEN GROUP', f'''<section class="hero">
<div aria-hidden="true" class="hero-bg-slides head-slides" data-interval="5000"><img alt="" class="is-on" fetchpriority="high" decoding="async" src="@@ASSET:gg-hotelarts@@" style="object-position:center 45%"/><img alt="" decoding="async" src="@@ASSET:gg-malalts@@" style="object-position:center 45%"/><img alt="" decoding="async" src="@@ASSET:gs-dos@@" style="object-position:center 35%"/><img alt="" decoding="async" src="@@ASSET:gg-costabreve@@" style="object-position:center 40%"/><img alt="" decoding="async" src="@@ASSET:gg-parking@@" style="object-position:center 55%"/><img alt="" decoding="async" src="@@ASSET:gs-igualada@@" style="object-position:center 30%"/><img alt="" decoding="async" src="@@ASSET:gg-conserje-2@@" style="object-position:center 45%"/><img alt="" decoding="async" src="@@ASSET:hero-poster@@" style="object-position:center 40%"/><img alt="" decoding="async" src="@@ASSET:gs-tres@@" style="object-position:center 30%"/><img alt="" decoding="async" src="@@ASSET:gg-cycling@@" style="object-position:center 50%"/><img alt="" decoding="async" src="@@ASSET:gg-clotilde@@" style="object-position:center 30%"/><img alt="" decoding="async" src="@@ASSET:gg-azul@@" style="object-position:center 100%"/><img alt="" decoding="async" src="@@ASSET:gg-conserje-1@@" style="object-position:center 45%"/><img alt="" decoding="async" src="@@ASSET:gg-lasala@@" style="object-position:center 40%"/><img alt="" decoding="async" src="@@ASSET:gg-igualada@@" style="object-position:center 40%"/></div>
<div class="hero-bg-overlay"></div>
<div class="container hero-grid">
<div>
{T('p', 'hero_kicker', 'Bienvenidos a GreenGroup', 'hero-kicker')}
{T('h1', 'hero_h1', 'Soluciones integrales para establecimientos, empresas, eventos y más.', 'h-display')}
{T('p', 'hero_lede', 'Especialistas en <strong class="kw-gold">control de accesos</strong><br class="kw-br"> con personal motivado y en constante formación.', 'lede')}
<div class="hero-actions">
{CTA_PRES()}
{btn('#/servicios', 'btn_servicios', 'Nuestros servicios', 'btn-ghost-dark')}
</div>
</div>
<div class="hero-figure reveal">
{hero_stats}
</div>
</div>
</section>
<section class="section section-gold" id="servicios-preview">
<div class="container">
<div class="reveal" style="max-width:680px;margin-bottom:56px">
{T('h2', 'home_svc_h', 'Soluciones integrales para cada necesidad.', 'h-1')}
{T('p', 'home_svc_p', 'Profesionalidad, confianza y atención personalizada desde el primer día. Servicios de ámbito nacional, especializados en grandes eventos públicos y privados.', 'lede only-desktop', 'style="margin-top:18px"')}
{T('p', 'home_svc_p_m', 'Profesionalidad, confianza y atención personalizada desde el primer día.', 'lede only-mobile', 'style="margin-top:18px"')}
</div>
<div class="grid-4 grid-svc">
{svc_card(1, 'controladores', 'svc_ctrl', 'Controladores de acceso', 'hc_ctrl', 'La primera línea de atención en cualquier instalación: prevenir conflictos, regular el flujo de personas y garantizar que todo funcione correctamente.', 'hc_ctrl_m', 'Control del flujo de personas y prevención de conflictos.', ph('costabreve', 'gg-costabreve', 'center 40%'))}
{svc_card(2, 'auxiliares', 'svc_aux', 'Auxiliares de servicio', 'hc_aux', 'Profesionales polivalentes y discretos para edificios, espacios públicos, oficinas, eventos y comunidades.', 'hc_aux_m', 'Atención y apoyo operativo para todo tipo de instalaciones.', ph('clotilde', 'gg-clotilde', 'center 40%'))}
{svc_card(3, 'conserje', 'svc_cons', 'Portería y conserjería', 'hc_cons', 'Funcionamiento diario y atención personalizada en comunidades de vecinos, edificios de oficinas y espacios públicos.', 'hc_cons_m', 'Atención diaria en comunidades y edificios.', ph('conserje1', 'gg-conserje-1', 'center 45%'))}
{svc_card(4, 'parking', 'svc_park', 'Parking', 'hc_park', 'Control y gestión de aparcamientos para garantizar la organización y el buen uso de las instalaciones.', 'hc_park_m', 'Control y gestión de aparcamientos.', ph('parking', 'gg-parking', 'center 55%'))}
{svc_card(5, 'limpieza', 'svc_limp', 'Limpieza', 'hc_limp', 'Limpieza profesional de oficinas, comunidades, comercios, centros educativos e instalaciones industriales.', 'hc_limp_m', 'Limpieza diaria, por horas o puntual.', ph('ph', 'ph-limpieza-v'))}
{svc_card(6, 'seguridad', 'gs_vig', 'Vigilantes de seguridad', 'hc_gs', 'Los servicios de seguridad privada los presta Green Seguridad, la empresa de seguridad del grupo.', 'hc_gs_m', 'Seguridad privada con Green Seguridad.', ph('gsdos', 'gs-dos', 'center 40%'), ' service-card-gs')}
</div>
</div>
</section>
{why('home_why', '¿Por qué escogernos?', [
  ('Seriedad', 'Ofrecemos un servicio serio, cercano y de calidad, con una visión moderna, flexible y adaptada a las necesidades reales de cada cliente.'),
  ('Experiencia', 'Combinamos la frescura de una empresa joven con más de una década de experiencia de nuestros profesionales.'),
  ('Personal formado', 'Personal seleccionado, motivado, uniformado y en constante formación, con formación específica en todo tipo de eventos.'),
  ('Cobertura 24/7', 'Turnos de mañana, tarde, noche y fines de semana, desde pocas horas hasta coberturas fijas o de larga duración.'),
  ('Supervisión', 'Supervisión constante, seguimiento de calidad y cobertura ante incidencias o bajas.'),
  ('Atención personalizada', 'El cliente es el centro de todo lo que hacemos: adaptamos nuestras soluciones a sus protocolos y necesidades.')],
  ['shield', 'medal', 'person', 'clock', 'eye', 'headset'])}
<section class="section section-paper stats-sec">
<div class="container">
<div class="stats-row reveal">
<div class="stat"><b class="stat-num" data-count="80">80</b>{T('span', 'stat_aux', 'Auxiliares')}</div>
<div class="stat"><b class="stat-num" data-count="120">120</b>{T('span', 'stat_cli', 'Clientes')}</div>
<div class="stat"><b class="stat-num" data-count="540">540</b>{T('span', 'stat_proj', 'Proyectos realizados')}</div>
</div>
<div class="reveal" style="max-width:700px;margin:72px 0 40px">
{T('h2', 'testi_h', 'Lo que dicen nuestros clientes.', 'h-1')}
{T('p', 'testi_p', 'La satisfacción de nuestros clientes es nuestra mejor carta de presentación.', 'lede', 'style="margin-top:16px;color:var(--body-dim)"')}
</div>
<div class="testi-grid reveal">
''' + '\n'.join(f'''<figure class="testi">
<blockquote>{T('p', f'testi_q{i+1}', q)}</blockquote>
<figcaption><b>{org}</b>{T('span', f'testi_r{i+1}', role)}</figcaption>
</figure>''' for i, (q, org, role) in enumerate([
  ('«Desde que contratamos sus auxiliares, la atención en nuestra recepción ha mejorado notablemente. Son puntuales, educados y muy resolutivos.»', 'Ajuntament de Terrassa', 'Turismo'),
  ('«Excelente servicio. Los auxiliares se adaptaron perfectamente a nuestras rutinas y siempre están atentos a cualquier necesidad. Muy recomendables.»', 'Ajuntament de Bossòst', 'Alcalde'),
  ('«Valoramos mucho la discreción y profesionalidad de su equipo. Da tranquilidad contar con personas tan implicadas.»', 'Ajuntament de Les', 'Concejal'),
  ('«Hace tiempo que trabajamos con GreenGroup y estamos muy satisfechos de su compromiso y seriedad.»', 'Ajuntament de Sant Celoni', 'Turismo'),
  ('«Todo ha sido muy fácil. Se adaptaron a nuestras necesidades.»', 'Ajuntament de Sant Climent', 'Turismo'),
  ('«Trato amable y de confianza. Personal muy atento.»', 'Ajuntament de Piera', 'Turismo')])) + f'''
</div>
<div class="greviews reveal">
<div class="greviews-head">
<div class="greviews-score"><b>4,8</b><span class="grev-stars" aria-hidden="true">★★★★★</span>{T('span', 'grev_count', '26 reseñas en Google', 'greviews-count')}</div>
<a class="btn btn-line" data-i18n="grev_link" href="https://www.google.com/maps/place/GreenGroupSL+Terrassa/@41.5690252,2.0215987,17z/data=!4m8!3m7!1s0x12a4939bb32f7281:0x8b673b92be89b6bc!8m2!3d41.5690252!4d2.0215987!9m1!1b1!16s%2Fg%2F11w_xxr97p" rel="noopener" target="_blank">{reg('grev_link', 'Ver todas en Google →')}</a>
</div>
<div class="greviews-viewport"><div class="greviews-track"><div class="greviews-group"><figure class="grev"><div class="grev-stars" aria-label="5 de 5 estrellas">★★★★★</div><blockquote><p>Contrate esta empresa para un evento privado muy importante para mi. Estuvieron a la altura, un servicio muy profesional y con un excelente equipo, gracias por todo, no dudaré en volver a contrataros.</p></blockquote><figcaption><b>Jose N.</b><span>Reseña de Google</span></figcaption></figure><figure class="grev"><div class="grev-stars" aria-label="5 de 5 estrellas">★★★★★</div><blockquote><p>Empresa sería y competente como pocas, buen servicio al cliente, atentos, y con amplios servicios, sin duda volveré a utilizar sus servicios. 100% recomendables</p></blockquote><figcaption><b>Miguel P.</b><span>Reseña de Google</span></figcaption></figure><figure class="grev"><div class="grev-stars" aria-label="5 de 5 estrellas">★★★★★</div><blockquote><p>Sin duda los mejores, trato excelente y súper profesionales. Recomendables 100%</p></blockquote><figcaption><b>Erika M.</b><span>Reseña de Google</span></figcaption></figure><figure class="grev"><div class="grev-stars" aria-label="5 de 5 estrellas">★★★★★</div><blockquote><p>Grandes profesionales del servicio y con evidente experiencia en el sector.</p></blockquote><figcaption><b>Amaquiaveli</b><span>Reseña de Google</span></figcaption></figure><figure class="grev"><div class="grev-stars" aria-label="5 de 5 estrellas">★★★★★</div><blockquote><p>Servicio de mucho respeto y professionalidad! Sin duda lo recomendo</p></blockquote><figcaption><b>Bruno S.</b><span>Reseña de Google</span></figcaption></figure><figure class="grev"><div class="grev-stars" aria-label="5 de 5 estrellas">★★★★★</div><blockquote><p>Una empresa muy profesional, la recomiendo al 100%.</p></blockquote><figcaption><b>Abraham O.</b><span>Reseña de Google</span></figcaption></figure><figure class="grev"><div class="grev-stars" aria-label="5 de 5 estrellas">★★★★★</div><blockquote><p>Un gran equipo! Los mejores profesionales</p></blockquote><figcaption><b>Daniel S.</b><span>Reseña de Google</span></figcaption></figure><figure class="grev"><div class="grev-stars" aria-label="5 de 5 estrellas">★★★★★</div><blockquote><p>Servicio impecable y profesional.</p></blockquote><figcaption><b>Raúl M.</b><span>Reseña de Google</span></figcaption></figure><figure class="grev"><div class="grev-stars" aria-label="5 de 5 estrellas">★★★★★</div><blockquote><p>Muy profesionales! Recomiendo 100%</p></blockquote><figcaption><b>Marc P.</b><span>Reseña de Google</span></figcaption></figure><figure class="grev"><div class="grev-stars" aria-label="5 de 5 estrellas">★★★★★</div><blockquote><p>excelente empresa, excelente personal.</p></blockquote><figcaption><b>Luz V.</b><span>Reseña de Google</span></figcaption></figure><figure class="grev"><div class="grev-stars" aria-label="5 de 5 estrellas">★★★★★</div><blockquote><p>Profesionalidad al máximo exponente....</p></blockquote><figcaption><b>Mascotas La Choza</b><span>Reseña de Google</span></figcaption></figure><figure class="grev"><div class="grev-stars" aria-label="5 de 5 estrellas">★★★★★</div><blockquote><p>espectacular, gracias equipo</p></blockquote><figcaption><b>Jordi D.</b><span>Reseña de Google</span></figcaption></figure><figure class="grev"><div class="grev-stars" aria-label="5 de 5 estrellas">★★★★★</div><blockquote><p>Excelentes profesionales</p></blockquote><figcaption><b>Jean Pierre D.</b><span>Reseña de Google</span></figcaption></figure><figure class="grev"><div class="grev-stars" aria-label="5 de 5 estrellas">★★★★★</div><blockquote><p>Servicio 10/10</p></blockquote><figcaption><b>Tala D.</b><span>Reseña de Google</span></figcaption></figure></div><div aria-hidden="true" class="greviews-group"><figure class="grev"><div class="grev-stars" aria-label="5 de 5 estrellas">★★★★★</div><blockquote><p>Contrate esta empresa para un evento privado muy importante para mi. Estuvieron a la altura, un servicio muy profesional y con un excelente equipo, gracias por todo, no dudaré en volver a contrataros.</p></blockquote><figcaption><b>Jose N.</b><span>Reseña de Google</span></figcaption></figure><figure class="grev"><div class="grev-stars" aria-label="5 de 5 estrellas">★★★★★</div><blockquote><p>Empresa sería y competente como pocas, buen servicio al cliente, atentos, y con amplios servicios, sin duda volveré a utilizar sus servicios. 100% recomendables</p></blockquote><figcaption><b>Miguel P.</b><span>Reseña de Google</span></figcaption></figure><figure class="grev"><div class="grev-stars" aria-label="5 de 5 estrellas">★★★★★</div><blockquote><p>Sin duda los mejores, trato excelente y súper profesionales. Recomendables 100%</p></blockquote><figcaption><b>Erika M.</b><span>Reseña de Google</span></figcaption></figure><figure class="grev"><div class="grev-stars" aria-label="5 de 5 estrellas">★★★★★</div><blockquote><p>Grandes profesionales del servicio y con evidente experiencia en el sector.</p></blockquote><figcaption><b>Amaquiaveli</b><span>Reseña de Google</span></figcaption></figure><figure class="grev"><div class="grev-stars" aria-label="5 de 5 estrellas">★★★★★</div><blockquote><p>Servicio de mucho respeto y professionalidad! Sin duda lo recomendo</p></blockquote><figcaption><b>Bruno S.</b><span>Reseña de Google</span></figcaption></figure><figure class="grev"><div class="grev-stars" aria-label="5 de 5 estrellas">★★★★★</div><blockquote><p>Una empresa muy profesional, la recomiendo al 100%.</p></blockquote><figcaption><b>Abraham O.</b><span>Reseña de Google</span></figcaption></figure><figure class="grev"><div class="grev-stars" aria-label="5 de 5 estrellas">★★★★★</div><blockquote><p>Un gran equipo! Los mejores profesionales</p></blockquote><figcaption><b>Daniel S.</b><span>Reseña de Google</span></figcaption></figure><figure class="grev"><div class="grev-stars" aria-label="5 de 5 estrellas">★★★★★</div><blockquote><p>Servicio impecable y profesional.</p></blockquote><figcaption><b>Raúl M.</b><span>Reseña de Google</span></figcaption></figure><figure class="grev"><div class="grev-stars" aria-label="5 de 5 estrellas">★★★★★</div><blockquote><p>Muy profesionales! Recomiendo 100%</p></blockquote><figcaption><b>Marc P.</b><span>Reseña de Google</span></figcaption></figure><figure class="grev"><div class="grev-stars" aria-label="5 de 5 estrellas">★★★★★</div><blockquote><p>excelente empresa, excelente personal.</p></blockquote><figcaption><b>Luz V.</b><span>Reseña de Google</span></figcaption></figure><figure class="grev"><div class="grev-stars" aria-label="5 de 5 estrellas">★★★★★</div><blockquote><p>Profesionalidad al máximo exponente....</p></blockquote><figcaption><b>Mascotas La Choza</b><span>Reseña de Google</span></figcaption></figure><figure class="grev"><div class="grev-stars" aria-label="5 de 5 estrellas">★★★★★</div><blockquote><p>espectacular, gracias equipo</p></blockquote><figcaption><b>Jordi D.</b><span>Reseña de Google</span></figcaption></figure><figure class="grev"><div class="grev-stars" aria-label="5 de 5 estrellas">★★★★★</div><blockquote><p>Excelentes profesionales</p></blockquote><figcaption><b>Jean Pierre D.</b><span>Reseña de Google</span></figcaption></figure><figure class="grev"><div class="grev-stars" aria-label="5 de 5 estrellas">★★★★★</div><blockquote><p>Servicio 10/10</p></blockquote><figcaption><b>Tala D.</b><span>Reseña de Google</span></figcaption></figure></div></div></div>
</div>
</div>
</section>
<section class="section gs-band">
<div class="container gs-band-grid reveal">
<div class="gs-band-logo"><img alt="Green Seguridad" src="@@ASSET:logo-gs@@" loading="lazy" width="399" height="400"/></div>
<div>
{T('p', 'gsb_kicker', 'Del mismo grupo', 'gs-band-kicker')}
{T('h2', 'gsb_h', '¿Necesitas vigilantes de seguridad?', 'h-1')}
{T('p', 'gsb_p', 'La seguridad privada del grupo la presta Green Seguridad: vigilantes de seguridad para eventos, empresas y comunidades.', 'lede', 'style="margin-top:16px"')}
<div class="cta-actions" style="margin-top:28px">{btn('#/seginicio', 'btn_conocer_gs', 'Conocer Green Seguridad', 'btn-gs')}</div>
</div>
<div class="gs-band-photo">{img('gs-confeti', *ALT['gsconfeti'], pos='center 30%')}</div>
</div>
</section>
{cta(('gg-cycling', *ALT['cycling'], 'center 55%'), 'home_cta', '¿Hablamos de tu próximo servicio?', 'Ya sea para solicitar un presupuesto, ampliar información o concertar una visita, estaremos encantados de atenderte sin compromiso.', [CTA_PRES(), CTA_CONT()])}''')

# ------------------------------------------------------------------ SERVICIOS
def svc_sum(n, route, tkey, title, lede, tag_items, checks, photo, sec, gs=False):
    pn, ak, alt, pos = photo
    extra = T('p', 'svs_gs_note', 'Servicio prestado por Green Seguridad, empresa de seguridad privada del grupo.', 'svc-sum-note') if gs else ''
    return f'''<section class="section section-tight {sec} svc-sum{' svc-sum-gs' if gs else ''}">
<div class="container">
<div class="ctrl-feature-grid reveal">
<div>
<div class="card-head"><span class="service-card-num">{n:02d}</span>
<h2 class="h-2" data-i18n="{tkey}">{title}</h2></div>
{extra}
{T('p', 'svs_' + route, lede, 'lede', 'style="margin-top:16px;color:var(--body-dim)"')}
<div style="margin-top:24px">{tags('svs_' + route + '_tag', tag_items)}</div>
<div class="svc-sum-actions">
<a class="btn btn-ghost-light" href="#/{route}"><span class="btn-label" data-i18n="btn_ver_completo">{reg('btn_ver_completo', 'Ver servicio completo')}</span></a>
<a class="btn btn-line" data-i18n="btn_pres_arrow" href="#/{'segcontacto' if gs else 'contacto'}">{reg('btn_pres_arrow', 'Solicita presupuesto →')}</a>
</div>
</div>
<div>{checklist('svs_' + route + '_f', checks)}</div>
<div class="ctrl-img-col"><a class="ctrl-side-photo svc-sum-photo" href="#/{route}" tabindex="-1">{img(pn, ak, alt, pos=pos)}</a></div>
</div>
</div>
</section>'''

servicios = main('servicios', 'Servicios', page_head('servicios', None, crumbs([(None, 'nav_servicios', 'Servicios')]), 'servicios_h1', 'Soluciones integrales.',
  'Controladores de acceso, auxiliares de servicio, portería y conserjería, parking y limpieza. Actuamos a nivel nacional, siendo Cataluña nuestra principal área de actividad.',
  'Controladores, auxiliares, conserjería, parking y limpieza.',
  slides=[('gg-hotelarts', 'center 45%'), ('gg-cycling', 'center 50%'), ('gg-malalts', 'center 45%'), ('gg-igualada', 'center 40%'), ('hero-poster', 'center 40%')]) + '\n' +
  svc_sum(1, 'controladores', 'svc_ctrl', 'Controladores de acceso', 'Un equipo humano profesional, discreto y capacitado para adaptarse a cada cliente, con una presencia activa y preventiva.', ['Eventos', 'Ocio y espectáculos', 'Oficinas', 'Comunidades'], ['Control de entrada y salida de personas', 'Verificación de credenciales, invitaciones o listas de acceso', 'Supervisión del cumplimiento de normas internas', 'Atención y orientación a visitantes'], ph('costabreve', 'gg-costabreve', 'center 40%'), 'section-paper') + '\n' +
  svc_sum(2, 'auxiliares', 'svc_aux', 'Auxiliares de servicio', 'Un pilar esencial para el buen funcionamiento de edificios, espacios públicos, oficinas, eventos y comunidades.', ['Oficinas', 'Centros educativos', 'Ferias y congresos', 'Centros logísticos'], ['Atención y orientación al público o visitantes', 'Rondas de supervisión y control de instalaciones', 'Gestión de llaves, paquetería y correspondencia', 'Apoyo en eventos, reuniones y montajes logísticos'], ph('clotilde', 'gg-clotilde', 'center 35%'), 'section-paper2') + '\n' +
  svc_sum(3, 'conserje', 'svc_cons', 'Portería y conserjería', 'El primer punto de contacto y referencia en cualquier inmueble: responsabilidad, discreción y trato amable.', ['Comunidades de propietarios', 'Oficinas', 'Centros escolares', 'Complejos residenciales'], ['Supervisión de entradas y salidas', 'Recepción de visitas y atención al público', 'Gestión de llaves, paquetería y correspondencia', 'Comunicación de averías e incidencias'], ph('conserje2', 'gg-conserje-2', 'center 45%'), 'section-paper') + '\n' +
  svc_sum(4, 'parking', 'svc_park', 'Parking', 'Un servicio integral de control y gestión de aparcamientos, con atención y supervisión de calidad.', ['Parkings públicos y privados', 'Centros comerciales', 'Hospitales', 'Universidades'], ['Supervisión de accesos y salidas de vehículos y peatones', 'Control de barreras y sistemas de ticketing', 'Gestión de abonados y reservas', 'Apoyo en eventos con alta afluencia de vehículos'], ph('parking', 'gg-parking', 'center 55%'), 'section-paper2') + '\n' +
  svc_sum(5, 'limpieza', 'svc_limp', 'Limpieza', 'Limpieza diaria, por horas o servicios puntuales, con personal cualificado, productos específicos y maquinaria adaptada.', ['Oficinas', 'Comunidades', 'Comercios', 'Instalaciones industriales'], ['Limpieza de oficinas, portales, escaleras y zonas comunes', 'Tratamiento de suelos: abrillantado, pulido y decapado', 'Limpieza de cristales, escaparates y fachadas', 'Servicios especiales tras obras o mudanzas'], ph('ph', 'ph-limpieza-v'), 'section-paper') + '\n' +
  svc_sum(6, 'seguridad', 'gs_vig', 'Vigilantes de seguridad', 'Vigilantes de seguridad para eventos, empresas y comunidades, con la misma forma de trabajar del grupo.', ['Eventos', 'Empresas', 'Comercios', 'Comunidades'], ['Disuasión y prevención', 'Control de accesos y rondas de vigilancia', 'Actuación ante incidencias', 'Coordinación con controladores y auxiliares'], ph('gsdos', 'gs-dos', 'center 40%'), 'section-paper2', gs=True) + f'''
<section class="section section-dark">
<div class="container">
<div class="reveal" style="max-width:640px;margin-bottom:64px">
{T('h2', 'svs_how_h', '¿Por qué elegirnos?', 'h-1 svc-how-h', 'style="margin-top:18px;color:var(--ink-text)"')}
</div>
<div class="process-grid">''' + ''.join(f'''<div class="process-step reveal">
<span class="step-num">{i+1:02d}</span>
{T('h3', f'svs_how_t{i+1}', t)}
{T('p', f'svs_how_d{i+1}', d)}
</div>''' for i, (t, d) in enumerate([
  ('Personal seleccionado', 'Personal seleccionado, formado y uniformado, con experiencia y formación continua.'),
  ('Flexibilidad horaria', 'Flexibilidad horaria y cobertura 24/7 si se requiere: mañana, tarde, noche o fines de semana.'),
  ('Supervisión constante', 'Supervisión constante, seguimiento de calidad y cobertura ante incidencias o bajas.'),
  ('A medida', 'Adaptación total a los protocolos del cliente, con una atención cercana, profesional y resolutiva.')])) + f'''</div>
</div>
</section>
{cta(('gg-malalts', *ALT['malalts'], 'center 50%'), 'svs_cta', '¿Interesado en alguno de nuestros servicios?', 'Cuéntanos qué necesitas y te preparamos un presupuesto sin compromiso.', [CTA_PRES(), CTA_CONT()])}''')

# ------------------------------------------------------------------ PÁGINAS DE SERVICIO (Green Group)
WHY_ICONS = ['person', 'clock', 'eye', 'sliders', 'headset', 'shield']
def svc_page(route, title, crumb_key, crumb_text, head, h1, lede, lede_m, feat, band, why_items, faq_block, cta_args, extra=''):
    return main(route, title,
        page_head(route, head, crumbs([('#/servicios', 'nav_servicios', 'Servicios'), (None, crumb_key, crumb_text)]), route + '_h1', h1, lede, lede_m) + '\n' +
        feature(*feat) + '\n' + band + '\n' + extra +
        why(route + '_why', '¿Por qué elegirnos?', why_items, WHY_ICONS) + '\n' + faq_block + '\n' + cta(*cta_args))

controladores = svc_page('controladores', 'Controladores de acceso', 'svc_ctrl', 'Controladores de acceso',
  ('gg-malalts', *ALT['malalts'], 'center 45%'), 'Controladores de acceso.',
  'Los controladores de acceso son la primera línea de atención en cualquier instalación: previenen conflictos, regulan el flujo de personas y garantizan que todo funcione correctamente.',
  'La primera línea de atención en cualquier instalación.',
  ('ctrl', 'Una presencia activa y preventiva.', ['GreenGroup es una empresa especializada en la prestación de servicios de controladores de acceso, orientada a garantizar el cumplimiento normativo en todo tipo de instalaciones.', 'Contamos con un equipo humano profesional, discreto y capacitado para adaptarse a las necesidades específicas de cada cliente.'],
   'Funciones principales', ['Control de entrada y salida de personas', 'Verificación de credenciales, invitaciones o listas de acceso', 'Supervisión del cumplimiento de normas internas', 'Realización de rondas de inspección preventiva', 'Atención y orientación a visitantes', 'Detección de comportamientos sospechosos'],
   ph('costabreve', 'gg-costabreve', 'center 40%')),
  tagband('ctrl_amb', 'Ámbitos de actuación.', ['Eventos deportivos y culturales', 'Locales de ocio y espectáculos', 'Edificios públicos y privados', 'Oficinas y centros de negocios', 'Comunidades de vecinos', 'Parkings, polígonos y centros logísticos']),
  [('Personal cualificado', 'Personal cualificado y uniformado.'), ('Formación', 'Formación en normativa de control de acceso y primeros auxilios.'), ('Atención al cliente', 'Atención al cliente profesional y resolutiva.'), ('Supervisión continua', 'Supervisión continua y cobertura ante incidencias o bajas.'), ('Legalidad', 'Cumplimiento de la legislación vigente y de los protocolos del cliente.'), ('Cobertura 24/7', 'Servicio puntual o permanente, de día, de noche y en fin de semana.')],
  faq('ctrl_faq', 'Preguntas frecuentes.', 'Un controlador de accesos aporta tranquilidad, organización y presencia profesional en entornos donde es clave mantener el orden.', [
    ('¿Qué funciones realiza un controlador de acceso?', 'Verifica credenciales o autorizaciones, controla el flujo de visitantes con amabilidad y firmeza, supervisa zonas comunes y actúa ante incidencias, ofrece atención al público con buena presencia y trato cordial, y se coordina con el personal de seguridad o emergencias si es necesario.'),
    ('¿Es lo mismo que un vigilante de seguridad?', 'No. El controlador de acceso no va armado y su función principal es preventiva y de control, no de intervención. No sustituye a un vigilante de seguridad, aunque colabora estrechamente con él si hay uno presente. Si necesitas vigilantes, los presta <a href="#/seguridad">Green Seguridad</a>.'),
    ('¿Están formados vuestros trabajadores?', 'Sí. Todos nuestros controladores reciben formación específica en control de accesos, trato al público, gestión de incidencias y protocolos de actuación.'),
    ('¿Trabajáis en turnos nocturnos o fines de semana?', 'Sí. Ofrecemos servicio 24/7, adaptándonos a las necesidades de cada cliente.'),
    ('¿Se puede contratar solo por horas o días concretos?', 'Sí. Ofrecemos servicio puntual o permanente, desde pocas horas hasta coberturas fijas o de larga duración.')]),
  (('gg-igualada', *ALT['igualada'], 'center 45%'), 'ctrl_cta', '¿Interesado en este servicio?', 'Solicita presupuesto y te preparamos una propuesta adaptada a tu instalación o evento.', [CTA_PRES(), CTA_CONT()]))

auxiliares = svc_page('auxiliares', 'Auxiliares de servicio', 'svc_aux', 'Auxiliares de servicio',
  ('gg-cycling', *ALT['cycling'], 'center 50%'), 'Auxiliares de servicio.',
  'Un pilar esencial para el buen funcionamiento de edificios, espacios públicos, oficinas, eventos y comunidades.',
  'Apoyo esencial para edificios, oficinas, eventos y comunidades.',
  ('aux', 'Eficacia y profesionalidad.', ['En GreenGroup nos especializamos en la prestación de auxiliares de servicio. Nuestro equipo está formado por profesionales polivalentes, discretos y orientados a la atención y el apoyo operativo, garantizando orden, eficiencia y una imagen cuidada en todo momento.', 'Nuestros auxiliares de servicio actúan como un soporte clave para la actividad diaria de empresas e instalaciones, adaptándose a múltiples entornos y necesidades.'],
   'Funciones principales', ['Atención y orientación al público o visitantes', 'Rondas de supervisión y control de instalaciones', 'Gestión de llaves, paquetería y correspondencia', 'Apertura y cierre de espacios comunes', 'Revisión del estado de limpieza y mantenimiento', 'Apoyo en eventos, reuniones y montajes logísticos', 'Comunicación y gestión de incidencias'],
   ph('azul', 'gg-azul', 'center 40%')),
  tagband('aux_amb', '¿Dónde trabajamos?', ['Oficinas corporativas', 'Centros educativos', 'Edificios administrativos y residenciales', 'Hospitales y centros de salud', 'Comercios y grandes superficies', 'Ferias, congresos y eventos culturales', 'Polígonos industriales y centros logísticos']),
  [('Personal seleccionado', 'Personal seleccionado, formado y uniformado.'), ('Flexibilidad horaria', 'Flexibilidad horaria y cobertura 24/7 si se requiere.'), ('Supervisión constante', 'Supervisión constante y seguimiento de calidad.'), ('Protocolos del cliente', 'Adaptación total a los protocolos del cliente.'), ('Atención cercana', 'Atención cercana y profesional, con capacidad resolutiva.'), ('Ámbito nacional', 'Actuamos a nivel nacional, siendo Cataluña nuestra principal área de actividad.')],
  faq('aux_faq', 'Preguntas frecuentes.', 'Un auxiliar de servicios es un profesional polivalente que presta apoyo en tareas de atención, control, mantenimiento básico y gestión operativa.', [
    ('¿Qué funciones realiza un auxiliar de servicio?', 'Control de accesos y atención al visitante, apertura y cierre de instalaciones, supervisión de zonas comunes, gestión de llaves, paquetería o correspondencia, comprobación del estado general de las instalaciones, apoyo logístico o administrativo básico y comunicación de incidencias al personal correspondiente.'),
    ('¿Qué nos diferencia del resto de empresas del sector?', 'Aportamos orden, apoyo operativo y presencia profesional, adaptándonos a las necesidades específicas de cada cliente.'),
    ('¿Qué formación tienen nuestros auxiliares?', 'Cursos específicos de auxiliar de servicios y formación básica en atención al cliente, prevención de riesgos laborales, control de accesos, primeros auxilios (valorado), mantenimiento básico de instalaciones (según el puesto) e informática a nivel usuario.'),
    ('¿Trabajáis en turnos nocturnos o fines de semana?', 'Sí. Ofrecemos servicio 24/7, adaptándonos a las necesidades de cada cliente.'),
    ('¿Se puede contratar solo por horas o días concretos?', 'Sí. Ofrecemos servicio puntual o permanente, desde pocas horas hasta coberturas fijas o de larga duración.')]),
  (('gg-malalts', *ALT['malalts'], 'center 50%'), 'aux_cta', '¿Interesado en este servicio?', 'Solicita presupuesto y te preparamos una propuesta adaptada a tu empresa o instalación.', [CTA_PRES(), CTA_CONT()]))

conserje = svc_page('conserje', 'Portería y conserjería', 'svc_cons', 'Portería y conserjería',
  ('gg-conserje-2', *ALT['conserje2'], 'center 45%'), 'Portería y conserjería.',
  'Servicios de portería y conserjería profesional para garantizar el funcionamiento diario y la atención personalizada en comunidades de vecinos, edificios de oficinas y espacios públicos.',
  'Funcionamiento diario y atención personalizada en cada inmueble.',
  ('cons', 'Amabilidad y profesionalidad.', ['En GreenGroup tenemos una larga experiencia ofreciendo servicios de portería y conserjería. Nuestro equipo humano destaca por su responsabilidad, discreción y trato amable, siendo el primer punto de contacto y referencia en cualquier inmueble.', 'Nuestros porteros y conserjes se encargan de múltiples tareas de gestión, supervisión y apoyo diario.'],
   'Funciones principales', ['Supervisión de entradas y salidas', 'Recepción de visitas y atención al público', 'Gestión de llaves, paquetería y correspondencia', 'Supervisión del estado de las instalaciones comunes', 'Apertura y cierre de puertas, garajes y zonas comunes', 'Comunicación de averías e incidencias', 'Apoyo en tareas básicas de mantenimiento y limpieza', 'Supervisión de entradas de proveedores o empresas externas'],
   ph('conserje1', 'gg-conserje-1', 'center 45%')),
  tagband('cons_amb', '¿Dónde trabajamos?', ['Comunidades de propietarios', 'Oficinas y edificios corporativos', 'Centros escolares', 'Instituciones públicas y privadas', 'Aparcamientos y complejos residenciales', 'Hospitales y centros sanitarios']),
  [('Experiencia', 'Personal con experiencia y formación continua.'), ('Buena presencia', 'Buena presencia y protocolos de actuación adaptados al cliente.'), ('Todos los turnos', 'Cobertura en turnos de mañana, tarde, noche o fines de semana.'), ('Trato cercano', 'Trato cercano y profesional, orientado al bienestar de residentes y visitantes.'), ('Supervisión periódica', 'Supervisión periódica y atención al cliente permanente.'), ('Ámbito nacional', 'Actuamos a nivel nacional, siendo Cataluña nuestra principal área de actividad.')],
  '',
  (('gg-igualada', *ALT['igualada'], 'center 45%'), 'cons_cta', '¿Necesitas portería o conserjería?', 'Cuéntanos el tipo de inmueble y el horario que necesitas cubrir.', [CTA_PRES(), CTA_CONT()]))

parking = svc_page('parking', 'Parking', 'svc_park', 'Parking',
  ('gg-parking', *ALT['parking'], 'center 62%'), 'Mantenimiento y gestión de aparcamientos.',
  'Un servicio integral de control y gestión de aparcamientos, diseñado para garantizar la organización y el buen uso de las instalaciones.',
  'Control y gestión integral de aparcamientos.',
  ('park', 'Atención y supervisión de calidad.', ['Nuestro personal está formado específicamente para entornos de aparcamiento, con conocimientos en atención al cliente, resolución de incidencias y uso de sistemas electrónicos de control.'],
   '¿Qué ofrecemos?', ['Supervisión de accesos y salidas de vehículos y peatones', 'Control de barreras y sistemas de ticketing', 'Atención al usuario', 'Inspección de plazas ocupadas y libres', 'Gestión de abonados y reservas', 'Revisión de las cámaras de la instalación', 'Apoyo en eventos con alta afluencia de vehículos'],
   ph('parking', 'gg-parking', 'center 55%')),
  tagband('park_amb', '¿Dónde prestamos el servicio?', ['Parkings públicos y privados', 'Centros comerciales', 'Oficinas y sedes corporativas', 'Hospitales, universidades y centros educativos']),
  [('Menos incidencias', 'Reducción de incidencias y del uso indebido de plazas.'), ('Mejor experiencia', 'Mejoras en la experiencia del usuario.'), ('Imagen profesional', 'Imagen profesional y organizada de tu aparcamiento.'), ('Servicio flexible', 'Servicio flexible según horarios o necesidades de rotación.'), ('Personal formado', 'Formación específica en atención al cliente y sistemas de control.'), ('Grandes eventos', 'Apoyo en eventos con alta afluencia de vehículos.')],
  '',
  (('gg-cycling', *ALT['cycling'], 'center 60%'), 'park_cta', '¿Interesado en este servicio?', 'Cuéntanos cómo es tu aparcamiento y te preparamos un presupuesto sin compromiso.', [CTA_PRES(), CTA_CONT()]))

limpieza = svc_page('limpieza', 'Limpieza', 'svc_limp', 'Limpieza',
  ('ph-limpieza', *ALT['ph'], 'center 50%'), 'Servicio de limpieza.',
  'Especialistas en limpieza profesional para oficinas, comunidades, comercios, centros educativos, instalaciones industriales y espacios públicos.',
  'Limpieza profesional para todo tipo de espacios.',
  ('limp', 'Limpieza diaria, por horas o puntual.', ['Somos una empresa comprometida con la calidad, la puntualidad y la confianza, y contamos con personal cualificado, productos específicos y maquinaria adaptada a cada tipo de servicio.', 'Nos adaptamos a tus horarios y espacios para garantizar resultados impecables, sin interferir en tu actividad.'],
   'Funciones principales', ['Limpieza diaria, periódica o puntual de todo tipo de instalaciones', 'Limpieza de oficinas, portales, escaleras y zonas comunes', 'Tratamiento de suelos: abrillantado, pulido y decapado', 'Limpieza de cristales, escaparates y fachadas', 'Servicios especiales tras obras o mudanzas'],
   ph('ph', 'ph-limpieza-v')),
  tagband('limp_amb', 'Espacios que limpiamos.', ['Oficinas', 'Comunidades', 'Comercios', 'Centros educativos', 'Instalaciones industriales', 'Espacios públicos']),
  [('Experiencia', 'Experiencia demostrada en el sector.'), ('Personal de confianza', 'Personal de confianza, cualificado y con buena presencia.'), ('Flexibilidad', 'Flexibilidad horaria y adaptabilidad a cada cliente.'), ('Control de calidad', 'Control de calidad y supervisión continua.'), ('Productos responsables', 'Productos eficaces y respetuosos con el medio ambiente.'), ('Sin interrupciones', 'Trabajamos sin interferir en tu actividad.')],
  '',
  (('gg-igualada', *ALT['igualada'], 'center 45%'), 'limp_cta', '¿Interesado en este servicio?', 'Cuéntanos qué espacio necesitas limpiar y con qué frecuencia.', [CTA_PRES(), CTA_CONT()]))

# ------------------------------------------------------------------ GREEN SEGURIDAD
def gs_note():
    return f'''<section class="section section-tight section-dark sp-partner-sec">
<div class="container">
<div class="sp-partner reveal">
{T('h2', 'gs_hab_h', 'Empresa de seguridad privada.', 'h-2', 'style="color:var(--ink-text)"')}
{T('p', 'gs_hab_p', 'Green Seguridad es la empresa de seguridad privada del grupo Green. Sus servicios los prestan vigilantes de seguridad habilitados.', 'lede', 'style="margin-top:18px;color:var(--ink-text-dim)"')}
<ul class="gs-data">
{T('li', 'gs_hab_l1', '<b>Razón social:</b> Green Seguridad y Vigilancia SL')}
{T('li', 'gs_hab_l2', '<b>Nº de habilitación / inscripción en el Registro Nacional de Seguridad Privada:</b> RSP 2026/003')}
</ul>
</div>
</div>
</section>'''

seguridad = main('seguridad', 'Seguridad privada', page_head('seguridad', ('gs-dos', *ALT['gsdos'], 'center 35%'), crumbs([('#/seginicio', 'gs_bc', 'Seguridad privada'), (None, 'nav_gs_inicio', 'Vigilantes')]), 'seg_h1', 'Vigilantes de seguridad para proteger lo que importa.',
  'Green Seguridad, la empresa de seguridad privada del grupo, presta servicios de vigilantes de seguridad para eventos, empresas y comunidades.',
  'Vigilantes de seguridad para eventos, empresas y comunidades.') + '\n' + gs_note() + f'''
<section class="section section-paper">
<div class="container">
<div class="two-col sp-intro reveal">
<div>
{T('h2', 'seg_h2', 'Una presencia que previene.', 'h-2')}
{T('p', 'seg_p', 'La sola presencia de un vigilante disuade y reduce los riesgos. Asignamos el perfil adecuado a cada espacio y lo integramos en la forma de trabajar de cada cliente.', 'lede', 'style="margin-top:20px;color:var(--body-dim)"')}
<div class="sp-photo">{img('gs-igualada', *ALT['gsigualada'], pos='center 30%')}</div>
</div>
<div class="sp-offer">
{T('h3', 'seg_offer', '¿Qué ofrecemos?', 'sp-offer-title')}
<div class="sp-feats">''' + ''.join(f'<div class="sp-feat">{svg(ic, "sp-ico")}<div>{T("h4", f"seg_f{i+1}_t", t)}{T("p", f"seg_f{i+1}_d", d)}</div></div>' for i, (ic, t, d) in enumerate([
  ('eye', 'Disuasión inmediata', 'La presencia visible de un vigilante reduce los riesgos desde el primer momento.'),
  ('bolt', 'Respuesta rápida', 'Actuación ágil ante emergencias e incidencias.'),
  ('shield2', 'Protección continua', 'De instalaciones, personas y bienes durante todo el servicio.'),
  ('route', 'Control de accesos y rondas', 'Adaptados a las necesidades de cada espacio.')])) + f'''</div>
</div>
</div>
</div>
</section>
<section class="section section-paper2 gs-photos">
<div class="container">
<div class="reveal" style="max-width:700px;margin-bottom:40px">
{T('h2', 'seg_ph_h', 'Nuestros vigilantes, en servicio.', 'h-1')}
{T('p', 'seg_ph_p', 'Conciertos, fiestas, equipamientos y recintos deportivos de Cataluña.', 'lede', 'style="margin-top:16px;color:var(--body-dim)"')}
</div>
<div class="gs-mosaic reveal">''' + ''.join(f'<figure class="gs-tile">{img(n, *ALT[k], pos=p)}</figure>' for n, k, p in [('gs-ig-festival', 'igfest', 'center 40%'), ('gs-confeti', 'gsconfeti', 'center 30%'), ('gs-ig-noche', 'ignoche', 'center 50%'), ('gs-igualada', 'gsigualada', 'center 30%'), ('gs-ig-lobby', 'iglobby', 'center 40%'), ('gs-dos', 'gsdos', 'center 35%'), ('gs-ig-casal', 'igcasal', 'center 40%'), ('gs-tres', 'gstres', 'center 30%')]) + f'''</div>
</div>
</section>
<section class="section section-dark sp-how">
<div class="container">
<div class="reveal" style="max-width:640px;margin-bottom:56px">
{T('h2', 'seg_how', 'Cómo trabajamos.', 'h-1', 'style="color:var(--ink-text)"')}
</div>
<div class="sp-steps sp-steps-4">''' + ''.join(f'<div class="process-step sp-step reveal"><span class="step-num">{i+1:02d}</span>{T("h3", f"seg_s{i+1}_t", t)}{T("p", f"seg_s{i+1}_d", d)}</div>' for i, (t, d) in enumerate([
  ('Estudio del servicio', 'Analizamos el espacio, los accesos, los horarios y los riesgos reales.'),
  ('Plan de seguridad', 'Definimos con el cliente el número de vigilantes, los turnos y el protocolo de actuación.'),
  ('Asignación de vigilantes', 'Seleccionamos el perfil adecuado para cada servicio.'),
  ('Supervisión', 'Seguimiento durante todo el servicio y un interlocutor claro para el cliente.')])) + f'''</div>
</div>
</section>
<section class="section section-navy">
<div class="container">
<div class="reveal" style="max-width:640px;margin-bottom:48px">
{T('h2', 'seg_sec_h', '¿Dónde prestamos el servicio?', 'h-1', 'style="color:var(--ink-text)"')}
</div>
<div class="sp-sectors">''' + ''.join(f'<a class="sp-sector reveal" href="#/{r}">{svg(ic, "sp-ico")}{T("h3", k, t)}{T("p", k + "_d", d)}<span class="sp-sector-more" data-i18n="btn_ver_mas">{reg("btn_ver_mas", "Ver más →")}</span></a>' for r, ic, k, t, d in [
  ('segeventos', 'ticket', 'gs_ev', 'Seguridad para eventos', 'Conciertos, festivales, fiestas populares y eventos deportivos.'),
  ('segempresas', 'building', 'gs_emp', 'Empresas y comercios', 'Oficinas, naves industriales, comercios y centros logísticos.'),
  ('segcomunidades', 'key', 'gs_com', 'Comunidades y urbanizaciones', 'Portales, garajes, trasteros y zonas comunes.'),
  ('seghoteles', 'bed', 'gs_hot', 'Hoteles y establecimientos', 'Hoteles, restaurantes, locales de ocio y comercios abiertos al público.')]) + f'''</div>
</div>
</section>
<section class="section section-paper2 diff-sec">
<div class="container">
<div class="reveal" style="max-width:720px;margin-bottom:40px">
{T('h2', 'diff_h', 'Vigilante, controlador o auxiliar: ¿qué necesitas?', 'h-1')}
{T('p', 'diff_p', 'Son perfiles distintos y en el grupo Green los presta cada empresa por separado.', 'lede', 'style="margin-top:16px;color:var(--body-dim)"')}
</div>
<div class="diff-grid reveal">
<div class="diff-card diff-gs">
<img alt="" aria-hidden="true" class="diff-logo" src="@@ASSET:logo-gs@@" loading="lazy" width="399" height="400"/>
{T('h3', 'diff_gs_t', 'Vigilante de seguridad')}
{T('p', 'diff_gs_d', 'Personal de seguridad privada habilitado para la vigilancia y protección de personas, bienes e instalaciones. Lo presta Green Seguridad.')}
</div>
<div class="diff-card diff-gg">
<img alt="" aria-hidden="true" class="diff-logo diff-logo-gg" src="@@ASSET:logo-wing@@" loading="lazy" width="235" height="206"/>
{T('h3', 'diff_gg_t', 'Controlador de acceso o auxiliar de servicio')}
{T('p', 'diff_gg_d', 'Atención, control de accesos y apoyo operativo, con una función preventiva y de control, no de intervención. Lo presta GreenGroup.')}
<a class="btn btn-line" data-i18n="diff_gg_btn" href="#/servicios">{reg('diff_gg_btn', 'Ver servicios auxiliares →')}</a>
</div>
</div>
</div>
</section>
{cta(('gs-confeti', *ALT['gsconfeti'], 'center 35%'), 'seg_cta', '¿Necesitas vigilantes de seguridad?', 'Cuéntanos tu caso y te proponemos un servicio de vigilancia a medida.', [GS_PRES(), GS_CONT()])}''')

def gs_page(route, title, crumb_key, crumb_text, head, h1, lede, lede_m, feat, band, extra, cta_args):
    return main(route, title,
        page_head(route, head, crumbs([('#/seginicio', 'gs_bc', 'Seguridad privada'), ('#/segservicios', 'nav_servicios', 'Servicios'), (None, crumb_key, crumb_text)]), route + '_h1', h1, lede, lede_m) + '\n' +
        feature(*feat) + '\n' + band + '\n' + extra + '\n' + cta(*cta_args))

segeventos = gs_page('segeventos', 'Seguridad para eventos', 'gs_ev', 'Seguridad para eventos',
  ('gs-confeti', *ALT['gsconfeti'], 'center 30%'), 'Seguridad para eventos.',
  'Vigilantes de seguridad para conciertos, festivales, fiestas populares y eventos deportivos, coordinados con la organización de principio a fin.',
  'Vigilantes para conciertos, festivales y eventos deportivos.',
  ('sev', 'Cada evento, bajo control.', ['Estudiamos el recinto, el aforo y los accesos para dimensionar el equipo de vigilantes y definir el protocolo de actuación junto con la organización.', 'Si el evento lo necesita, coordinamos a los vigilantes con los controladores de acceso y auxiliares de GreenGroup, con un único interlocutor.'],
   'Qué hacemos', ['Vigilancia de accesos, perímetros y zonas restringidas', 'Control de aforos', 'Protección de escenarios, zonas técnicas y camerinos', 'Prevención y actuación ante incidencias', 'Coordinación con la organización y los servicios de emergencia', 'Apoyo en la salida ordenada del público'],
   ph('igfest', 'gs-ig-festival', 'center 40%')),
  tagband('sev_amb', 'Eventos en los que trabajamos.', ['Conciertos', 'Festivales', 'Fiestas mayores', 'Eventos deportivos', 'Ferias', 'Eventos privados']),
  f'''<section class="section section-paper2">
<div class="container">
<div class="reveal" style="max-width:640px;margin-bottom:56px">
{T('h2', 'sev_ph_h', 'Antes, durante y después.', 'h-1')}
</div>
<div class="phase-grid">''' + ''.join(f'''<div class="phase-card reveal">
{T('span', f'sev_ph{i+1}_tag', tg, 'phase-tag')}
{T('h3', f'sev_ph{i+1}_t', t, 'h-3', 'style="margin-bottom:12px"')}
{T('p', f'sev_ph{i+1}_d', d, None, 'style="color:var(--body-dim);font-size:15px"')}
</div>''' for i, (tg, t, d) in enumerate([
  ('Antes', 'Planificación', 'Analizamos el aforo, los accesos y el programa del evento para definir el equipo y el protocolo.'),
  ('Durante', 'Vigilancia y control', 'Control de accesos y aforos, prevención y actuación ante incidencias, en coordinación constante con la organización.'),
  ('Después', 'Cierre ordenado', 'Salida ordenada del público y cierre del servicio junto con la organización.')])) + '''</div>
</div>
</section>''',
  (('gs-ig-noche', *ALT['ignoche'], 'center 55%'), 'sev_cta', '¿Organizas un evento?', 'Cuéntanos la fecha, el lugar y el aforo, y te preparamos una propuesta de seguridad.', [GS_PRES(), GS_CONT()]))

segempresas = gs_page('segempresas', 'Seguridad para empresas y comercios', 'gs_emp', 'Empresas y comercios',
  ('gs-ig-lobby', *ALT['iglobby'], 'center 40%'), 'Seguridad para empresas y comercios.',
  'Vigilantes de seguridad para oficinas, naves industriales, comercios y centros logísticos, con servicio fijo o puntual.',
  'Vigilantes para oficinas, naves, comercios y centros logísticos.',
  ('sem', 'Protección de tu actividad.', ['Un vigilante visible disuade, detecta y actúa ante cualquier incidencia. Adaptamos el servicio a los horarios y a la forma de trabajar de cada empresa.'],
   'Qué hacemos', ['Vigilancia y protección de instalaciones', 'Control de accesos de personas y vehículos', 'Rondas de vigilancia', 'Prevención de hurtos en comercios', 'Actuación ante incidencias', 'Servicio diurno, nocturno y en fines de semana'],
   ph('igcasal', 'gs-ig-casal', 'center 35%')),
  tagband('sem_amb', '¿Dónde trabajamos?', ['Oficinas', 'Naves industriales', 'Polígonos', 'Centros logísticos', 'Comercios', 'Centros comerciales']),
  '',
  (('gs-dos', *ALT['gsdos'], 'center 35%'), 'sem_cta', '¿Necesitas vigilantes para tu empresa?', 'Cuéntanos cómo es tu instalación y qué horario necesitas cubrir.', [GS_PRES(), GS_CONT()]))

segcomunidades = gs_page('segcomunidades', 'Seguridad para comunidades y urbanizaciones', 'gs_com', 'Comunidades y urbanizaciones',
  ('ph-comunidades', *ALT['ph'], 'center 50%'), 'Seguridad para comunidades y urbanizaciones.',
  'Vigilantes de seguridad para comunidades de propietarios y urbanizaciones: portales, garajes, trasteros y zonas comunes.',
  'Vigilantes para comunidades y urbanizaciones.',
  ('sco', 'Tranquilidad para los vecinos.', ['Vigilancia adaptada a cada comunidad, en coordinación con la administración de fincas y con el personal de conserjería si lo hay.'],
   'Qué hacemos', ['Vigilancia de portales, garajes, trasteros y zonas comunes', 'Control de accesos', 'Rondas periódicas', 'Actuación ante incidencias', 'Coordinación con conserjes y administradores de fincas'],
   ph('ph', 'ph-comunidades-v')),
  tagband('sco_amb', '¿Dónde trabajamos?', ['Comunidades de propietarios', 'Urbanizaciones', 'Garajes', 'Complejos residenciales']),
  '',
  (('gs-igualada', *ALT['gsigualada'], 'center 30%'), 'sco_cta', '¿Necesitas vigilantes para tu comunidad?', 'Cuéntanos cómo es la comunidad y qué horario necesitáis cubrir.', [GS_PRES(), GS_CONT()]))


seghoteles = gs_page('seghoteles', 'Seguridad para hoteles y establecimientos', 'gs_hot', 'Hoteles y establecimientos',
  ('gs-ig-lobby', *ALT['iglobby'], 'center 40%'), 'Seguridad para hoteles y establecimientos.',
  'Vigilantes de seguridad para hoteles, restaurantes, locales de ocio y establecimientos abiertos al público, con un trato discreto y cercano con los clientes.',
  'Vigilantes para hoteles, restaurantes y locales.',
  ('sho', 'Seguridad que cuida la experiencia.', ['En un hotel o un establecimiento abierto al público, la seguridad tiene que proteger sin molestar. Nuestros vigilantes trabajan con discreción, conocen el espacio y se coordinan con recepción y dirección.', 'Adaptamos el servicio a los horarios del establecimiento: noches, fines de semana, temporada alta o eventos puntuales.'],
   'Qué hacemos', ['Vigilancia de accesos, vestíbulos y zonas comunes', 'Rondas por plantas, parking y zonas técnicas', 'Prevención de hurtos e intrusiones', 'Actuación ante incidencias y emergencias', 'Apoyo en eventos y celebraciones del establecimiento', 'Coordinación con recepción y dirección'],
   ph('ignoche', 'gs-ig-noche', 'center 50%')),
  tagband('sho_amb', '¿Dónde trabajamos?', ['Hoteles', 'Apartamentos turísticos', 'Restaurantes', 'Locales de ocio', 'Comercios', 'Centros culturales']),
  '',
  (('gs-ig-casal', *ALT['igcasal'], 'center 40%'), 'sho_cta', '¿Necesitas vigilantes para tu establecimiento?', 'Cuéntanos cómo es tu hotel o establecimiento y qué horario necesitas cubrir.', [GS_PRES(), GS_CONT()]))

segservicios = main('segservicios', 'Servicios de seguridad privada', page_head('segservicios', None, crumbs([('#/seginicio', 'gs_bc', 'Seguridad privada'), (None, 'nav_servicios', 'Servicios')]), 'segservicios_h1', 'Servicios de seguridad privada.',
  'Vigilantes de seguridad habilitados para eventos, empresas, comunidades, hoteles y establecimientos, en toda Cataluña.',
  'Vigilantes para eventos, empresas, comunidades y hoteles.',
  slides=[('gs-dos', 'center 35%'), ('gs-ig-festival', 'center 40%'), ('gs-igualada', 'center 30%'), ('gs-ig-noche', 'center 50%')]) + '\n' +
  svc_sum(1, 'segeventos', 'gs_ev', 'Seguridad para eventos', 'Vigilantes para conciertos, festivales, fiestas populares y eventos deportivos, coordinados con la organización.', ['Conciertos', 'Festivales', 'Fiestas mayores', 'Deporte'], ['Vigilancia de accesos y perímetros', 'Control de aforos', 'Protección de escenarios y zonas técnicas', 'Actuación ante incidencias'], ph('igfest', 'gs-ig-festival', 'center 40%'), 'section-paper', gs=True) + '\n' +
  svc_sum(2, 'segempresas', 'gs_emp', 'Empresas y comercios', 'Vigilantes para oficinas, naves, comercios y centros logísticos, con servicio fijo o puntual.', ['Oficinas', 'Naves', 'Comercios', 'Logística'], ['Protección de instalaciones', 'Control de accesos de personas y vehículos', 'Rondas de vigilancia', 'Prevención de hurtos'], ph('igcasal', 'gs-ig-casal', 'center 35%'), 'section-paper2', gs=True) + '\n' +
  svc_sum(3, 'segcomunidades', 'gs_com', 'Comunidades y urbanizaciones', 'Vigilancia de portales, garajes, trasteros y zonas comunes, en coordinación con la administración de fincas.', ['Comunidades', 'Urbanizaciones', 'Garajes', 'Residenciales'], ['Vigilancia de zonas comunes', 'Control de accesos', 'Rondas periódicas', 'Coordinación con conserjería'], ph('gsigualada', 'gs-igualada', 'center 30%'), 'section-paper', gs=True) + '\n' +
  svc_sum(4, 'seghoteles', 'gs_hot', 'Hoteles y establecimientos', 'Vigilantes discretos para hoteles, restaurantes, locales de ocio y establecimientos abiertos al público.', ['Hoteles', 'Restaurantes', 'Ocio', 'Comercios'], ['Vigilancia de accesos y vestíbulos', 'Rondas por plantas y parking', 'Prevención de hurtos e intrusiones', 'Coordinación con recepción'], ph('iglobby', 'gs-ig-lobby', 'center 40%'), 'section-paper2', gs=True) + '\n' +
  cta(('gs-pirotecnia', 'alt_gspiro', 'Vigilante de Green Seguridad junto al escenario de un concierto', 'center 40%'), 'sgs_cta', '¿Necesitas vigilantes de seguridad?', 'Cuéntanos tu caso y te preparamos una propuesta a medida, sin compromiso.', [GS_PRES(), GS_CONT()]))

seginicio = main('seginicio', 'Green Seguridad', page_head('seginicio', None, crumbs([(None, 'gs_bc', 'Seguridad privada')]), 'seginicio_h1', 'Seguridad privada con vigilantes habilitados.',
  'Green Seguridad es la empresa de seguridad privada del grupo Green. Protegemos eventos, empresas, comunidades, hoteles y establecimientos en toda Cataluña.',
  'Vigilantes de seguridad habilitados en toda Cataluña.',
  slides=[('gs-pirotecnia', 'center 40%'), ('gs-dos', 'center 35%'), ('gs-ig-festival', 'center 40%'), ('gs-tres', 'center 30%'), ('gs-ig-noche', 'center 50%'), ('gs-igualada', 'center 30%')]) + f"""
<section class="section section-paper">
<div class="container">
<div class="two-col sp-intro reveal">
<div>
{T('h2', 'sgi_h2', 'Tu seguridad, en buenas manos.', 'h-2')}
{T('p', 'sgi_p1', 'Ponemos a tu disposición vigilantes de seguridad habilitados por el Ministerio del Interior, seleccionados para cada servicio y supervisados en todo momento.', 'lede', 'style="margin-top:20px;color:var(--body-dim)"')}
{T('p', 'sgi_p2', 'Estudiamos cada espacio, definimos contigo el plan de seguridad y te damos un único interlocutor durante todo el servicio.', 'lede', 'style="margin-top:14px;color:var(--body-dim)"')}
<div class="cta-actions" style="margin-top:28px">{btn('#/seguridad', 'btn_ver_vig', 'Conoce a nuestros vigilantes')}{btn('#/segservicios', 'btn_ver_svcs', 'Ver servicios', 'btn-ghost-dark')}</div>
</div>
<div class="sp-photo">{img('gs-ig-festival', *ALT['igfest'], pos='center 40%')}</div>
</div>
</div>
</section>
<section class="section section-navy">
<div class="container">
<div class="reveal" style="max-width:640px;margin-bottom:48px">
{T('h2', 'sgi_svc_h', 'Nuestros servicios.', 'h-1', 'style="color:var(--ink-text)"')}
</div>
<div class="sp-sectors sp-sectors-4">""" + ''.join(f'<a class="sp-sector reveal" href="#/{r}">{svg(ic, "sp-ico")}{T("h3", k, t)}{T("p", k + "_d", d)}<span class="sp-sector-more" data-i18n="btn_ver_mas">Ver más →</span></a>' for r, ic, k, t, d in [
  ('segeventos', 'ticket', 'gs_ev', 'Seguridad para eventos', 'Conciertos, festivales, fiestas populares y eventos deportivos.'),
  ('segempresas', 'building', 'gs_emp', 'Empresas y comercios', 'Oficinas, naves industriales, comercios y centros logísticos.'),
  ('segcomunidades', 'key', 'gs_com', 'Comunidades y urbanizaciones', 'Portales, garajes, trasteros y zonas comunes.'),
  ('seghoteles', 'bed', 'gs_hot', 'Hoteles y establecimientos', 'Hoteles, restaurantes, locales de ocio y comercios abiertos al público.')]) + """</div>
</div>
</section>
""" + why('sgi_why', '¿Por qué Green Seguridad?', [
  ('Vigilantes habilitados', 'Todo nuestro personal de seguridad está habilitado por el Ministerio del Interior.'),
  ('Empresa autorizada', 'Inscrita en el Registro Nacional de Seguridad Privada con el nº RSP 2026/003.'),
  ('Servicio a medida', 'Estudiamos cada espacio y adaptamos el número de vigilantes, los turnos y el protocolo.'),
  ('Respuesta rápida', 'Actuación ágil ante incidencias y cobertura de bajas para que el servicio no se detenga.'),
  ('Un solo interlocutor', 'Una persona de contacto que conoce tu servicio y responde cuando lo necesitas.'),
  ('Grupo Green', 'Si lo necesitas, coordinamos vigilantes con controladores y auxiliares de GreenGroup.')], ['shield', 'medal', 'sliders', 'bolt', 'headset', 'people']) + '\n' + gs_note() + '\n' + \
  cta(('gs-dos', *ALT['gsdos'], 'center 35%'), 'sgi_cta', '¿Hablamos de tu seguridad?', 'Cuéntanos qué necesitas y te preparamos una propuesta sin compromiso.', [GS_PRES(), GS_CONT()]))

# ------------------------------------------------------------------ NOSOTROS
def about_block(i, ic, t, d, alt=False):
    return f'''<div class="about-block{' alt' if alt else ''} reveal">
<div class="std-head"><div class="std-ico" aria-hidden="true">{svg(ic, '')}</div>
{T('h3', f'nos_b{i}_t', t)}</div>
{T('p', f'nos_b{i}_d', d)}
</div>'''

nosotros = main('nosotros', 'Nosotros', page_head('nosotros', ('gg-hotelarts', *ALT['hotelarts'], 'center 40%'), crumbs([(None, 'nav_nosotros', 'Nosotros')]), 'nos_h1', '¿Quiénes somos?',
  'Combinamos la frescura de una empresa joven con la experiencia de más de una década de nuestros profesionales en el sector de auxiliares de servicio y controladores de acceso.',
  'Una empresa joven con más de una década de experiencia.') + f'''
<section class="section section-paper">
<div class="container">
<div class="about-grid">
{about_block(1, 'people', 'Nuestro equipo', 'Comprometidos y con formación específica en todo tipo de eventos. Sabemos lo importante que es la presencia, la atención al detalle y la capacidad de reacción, y por eso ofrecemos un servicio serio, cercano y de calidad.')}
{about_block(2, 'compass', 'Nuestra forma de trabajar', 'Trabajamos cada día con una visión moderna, flexible y adaptada a las necesidades reales de nuestros clientes.', True)}
{about_block(3, 'target', 'Nuestro ámbito', 'Servicios de ámbito nacional, especializados en grandes eventos públicos y privados. Cataluña es nuestra principal área de actividad.')}
{about_block(4, 'headset', 'El cliente, en el centro', 'El cliente es el centro de todo lo que hacemos. Adaptamos nuestras soluciones a sus necesidades.', True)}
</div>
<div class="nos-team-photo reveal">{img('gg-malalts', *ALT['malalts'], pos='center 50%')}</div>
</div>
</section>
<section class="section section-paper2 ceo-sec">
<div class="container">
<figure class="ceo-card reveal">
<div class="ceo-photo">{img('ceo-edmond', *ALT['ceo'], pos='center 20%')}</div>
<div class="ceo-body">
{T('p', 'ceo_kicker', 'Nuestro CEO', 'ceo-kicker')}
<blockquote class="ceo-quote">{T('p', 'ceo_quote', '«GreenGroup es garantía de un servicio de calidad.»')}</blockquote>
<figcaption class="ceo-name"><b>Edmond</b>{T('span', 'ceo_role', 'CEO de GreenGroup')}</figcaption>
</div>
</figure>
</div>
</section>
{why('nos_val', 'Nuestros valores.', [
  ('Cercanía', 'Fomentamos relaciones cercanas y de confianza.'),
  ('Responsabilidad', 'Trabajamos de manera ética y sostenible.'),
  ('Transparencia', 'Comunicación abierta y sincera.'),
  ('Compromiso', 'Con el bienestar y la tranquilidad de nuestros clientes.'),
  ('Seriedad', 'Un servicio serio, eficaz y de calidad, año tras año.'),
  ('Formación', 'Personal motivado y en constante formación.')], ['people', 'shield', 'chat', 'check', 'medal', 'checklist'])}
<section class="section section-paper2 group-sec">
<div class="container">
<div class="reveal" style="max-width:720px;margin-bottom:40px">
{T('h2', 'grp_h', 'Dos empresas, un mismo grupo.', 'h-1')}
{T('p', 'grp_p', 'Cada empresa presta sus propios servicios, con la misma forma de trabajar.', 'lede', 'style="margin-top:16px;color:var(--body-dim)"')}
</div>
<div class="diff-grid reveal">
<a class="diff-card diff-gg" href="#/servicios">
<img alt="GreenGroup" class="diff-logo-wide" src="@@ASSET:logo-gg@@" loading="lazy" width="700" height="146"/>
{T('h3', 'grp_gg_t', 'Servicios auxiliares')}
{T('p', 'grp_gg_d', 'Controladores de acceso, auxiliares de servicio, portería y conserjería, parking y limpieza.')}
<span class="btn btn-line" data-i18n="btn_ver_servicios">{reg('btn_ver_servicios', 'Ver servicios →')}</span>
</a>
<a class="diff-card diff-gs" href="#/seginicio">
<img alt="Green Seguridad" class="diff-logo" src="@@ASSET:logo-gs@@" loading="lazy" width="399" height="400"/>
{T('h3', 'grp_gs_t', 'Seguridad privada')}
{T('p', 'grp_gs_d', 'Vigilantes de seguridad para eventos, empresas y comunidades.')}
<span class="btn btn-line" data-i18n="btn_conocer_gs_arrow">{reg('btn_conocer_gs_arrow', 'Conocer Green Seguridad →')}</span>
</a>
</div>
</div>
</section>
<section class="section section-dark jobs-sec" id="trabaja-con-nosotros">
<div class="container jobs-grid reveal">
<div>
{T('h2', 'job_h', 'Trabaja con nosotros.', 'h-1', 'style="color:var(--ink-text)"')}
{T('p', 'job_p', '¿Quieres formar parte de un equipo profesional, comprometido y en crecimiento? Buscamos personas responsables, con buena presencia, actitud proactiva y ganas de trabajar en el sector de los auxiliares de servicio y controladores de accesos.', 'lede', 'style="margin-top:18px"')}
{T('p', 'job_p2', f'Si tienes experiencia o quieres iniciarte en el sector, envíanos tu currículum a <a href="mailto:{EMAIL}">{EMAIL}</a>.', None, 'style="margin-top:18px"')}
<div class="cta-actions" style="margin-top:28px">{btn('mailto:' + EMAIL + '?subject=Curr%C3%ADculum', 'btn_cv', 'Enviar currículum')}</div>
</div>
<div>
{T('h3', 'job_of', 'Ofrecemos', 'list-title')}
{checklist('job_l', ['Incorporación a una empresa seria y en expansión', 'Formación continua y posibilidades de desarrollo', 'Buen ambiente laboral', 'Contrataciones estables según valía'])}
</div>
</div>
</section>
{cta(('gg-clotilde', *ALT['clotilde'], 'center 35%'), 'nos_cta', '¿Quieres saber cómo podemos ayudarte?', 'Cuéntanos tu proyecto y te explicamos cómo trabajamos, sin compromiso.', [btn('#/contacto', 'btn_contactar', 'Contactar'), btn('#/servicios', 'btn_ver_serv', 'Ver servicios', 'btn-ghost-dark')])}''')

# ------------------------------------------------------------------ CONTACTO
CG = [('gg-costabreve', 'cg_t1', 'Ocio nocturno', 'cg_s_ctrl', 'Controladores de acceso'),
      ('gs-confeti', 'cg_t2', 'Conciertos', 'cg_s_gs', 'Green Seguridad'),
      ('gg-igualada', 'cg_t3', 'Eventos deportivos', 'cg_s_aux', 'Auxiliares de servicio'),
      ('gg-azul', 'cg_t4', 'Locales', 'cg_s_ctrl', 'Controladores de acceso'),
      ('gs-dos', 'cg_t5', 'Festivales', 'cg_s_gs', 'Green Seguridad'),
      ('gg-clotilde', 'cg_t6', 'Festivales', 'cg_s_aux', 'Auxiliares de servicio'),
      ('gg-lasala', 'cg_t7', 'Salas de eventos', 'cg_s_ctrl', 'Controladores de acceso'),
      ('gs-igualada', 'cg_t3', 'Eventos deportivos', 'cg_s_gs', 'Green Seguridad'),
      ('gg-malalts', 'cg_t8', 'Fiestas', 'cg_s_ctrl', 'Controladores de acceso'),
      ('hero-poster', 'cg_t9', 'Fútbol', 'cg_s_aux', 'Auxiliares de servicio'),
      ('gs-tres', 'cg_t10', 'Montajes', 'cg_s_gs', 'Green Seguridad'),
      ('gs-ig-festival', 'cg_t2', 'Conciertos', 'cg_s_gs', 'Green Seguridad'),
      ('gs-ig-noche', 'cg_t12', 'Eventos nocturnos', 'cg_s_gs', 'Green Seguridad'),
      ('gs-ig-casal', 'cg_t13', 'Equipamientos culturales', 'cg_s_all', 'Grupo Green'),
      ('gs-ig-lobby', 'cg_t13', 'Equipamientos culturales', 'cg_s_gs', 'Green Seguridad'),
      ('gg-hotelarts', 'cg_t14', 'Port Olímpic, Barcelona', 'cg_s_aux', 'Auxiliares de servicio'),
      ('gg-parking', 'cg_t15', 'Parking', 'cg_s_park', 'Parking'),
      ('gg-conserje-1', 'cg_t16', 'Comunidades', 'cg_s_cons', 'Portería y conserjería'),
      ('gg-cycling', 'cg_t17', 'Eventos solidarios', 'cg_s_aux', 'Auxiliares de servicio'),
      ('gg-conserje-2', 'cg_t18', 'Urbanizaciones', 'cg_s_cons', 'Portería y conserjería'),
      ('gg-coche', 'cg_t11', 'En toda Cataluña', 'cg_s_all', 'Grupo Green')]
cg_items = '\n'.join(f'''<figure class="cg-item">
<img alt="" loading="lazy" src="@@ASSET:{n}@@"/>
<figcaption>{T('span', t, tt, 'cg-title')}{T('span', s, st, 'cg-sub')}</figcaption>
</figure>''' for n, t, tt, s, st in CG)

opts = [('', 'opt_sel', 'Selecciona un servicio'), ('Controladores de acceso', 'svc_ctrl', 'Controladores de acceso'), ('Auxiliares de servicio', 'svc_aux', 'Auxiliares de servicio'), ('Portería y conserjería', 'svc_cons', 'Portería y conserjería'), ('Parking', 'svc_park', 'Parking'), ('Limpieza', 'svc_limp', 'Limpieza'), ('Vigilantes de seguridad', 'opt_gs', 'Vigilantes de seguridad (Green Seguridad)'), ('Trabajo', 'opt_job', 'Quiero trabajar con vosotros'), ('Otro', 'opt_otro', 'Otro')]
options = '\n'.join(f'<option data-i18n="{k}" value="{v}">{reg(k, t)}</option>' for v, k, t in opts)

def field(fid, key, label, inp):
    return f'''<div class="field{' full' if 'textarea' in inp else ''}">
<label data-i18n="{key}" for="{fid}">{reg(key, label)}</label>
{inp}
<span class="field-error"></span>
</div>'''

def slides(cls, items):
    imgs = ''.join(f'<img alt=""{" class=\"is-on\"" if i == 0 else ""} decoding="async" src="@@ASSET:{n}@@" style="object-position:{p}"/>' for i, (n, p) in enumerate(items))
    return f'<div aria-hidden="true" class="page-head-bg head-slides {cls}" data-interval="5000">{imgs}</div>'
cont_head = f'''<header class="page-head">
{slides('only-gg', [('gg-hotelarts', 'center 45%'), ('gg-igualada', 'center 40%'), ('gg-cycling', 'center 50%'), ('gg-malalts', 'center 45%')])}
{slides('only-gs', [('gs-dos', 'center 35%'), ('gs-ig-festival', 'center 45%'), ('gs-confeti', 'center 30%'), ('gs-ig-noche', 'center 55%')])}
<div class="container page-head-inner">
<p class="breadcrumb"><a data-i18n="nav_inicio" href="#/">Inicio</a> <span data-i18n="bc_sep">/</span> <span class="only-gs-i"><a data-i18n="gs_bc" href="#/seginicio">Seguridad privada</a> <span data-i18n="bc_sep">/</span> </span><span data-i18n="nav_contacto">Contacto</span></p>
{T('h1', 'cont_h1', 'Contacta con nosotros.', 'h-display', 'style="margin-top:20px"')}
{T('p', 'contacto_lede', 'Ya sea para solicitar un presupuesto, ampliar información o concertar una visita, estaremos encantados de atenderte sin compromiso.', 'lede only-desktop')}
{T('p', 'contacto_lede_m', 'Presupuestos, información o visitas, sin compromiso.', 'lede only-mobile')}
</div>
</header>'''
contacto = main('contacto', 'Contacto', cont_head + f'''
<section aria-label="Galería" class="section cg-section" data-i18n-attr-aria-label="{A('a_gallery', 'Galería')}">
<div class="container"><div class="reveal cg-head">{T('h2', 'cg_title', 'Donde marcamos la diferencia.', 'h-1', 'style="color:var(--ink-text)"')}</div></div>
<div class="cg-stage" data-circular-gallery="" data-radius="600" data-slots="18" data-speed="0.02">
<div class="cg-ring">
{cg_items}
</div>
</div>
</section>
<section class="section section-tight section-dark">
<div class="container">
<div class="contact-grid reveal">
<div class="contact-info">
<div>{T('h2', 'cont_direct', '¿Prefieres hablar directamente con nosotros?', 'h-3', 'style="margin-top:0;color:var(--ink-text)"')}</div>
<div class="contact-line"><b data-i18n="ann_tel">Teléfono y WhatsApp</b><a href="{TEL_H}">{TEL}</a></div>
<div class="contact-line"><b data-i18n="lbl_email">Email</b><a href="mailto:{EMAIL}">{EMAIL}</a></div>
<div class="contact-line"><b data-i18n="lbl_office">{reg('lbl_office', 'Oficina')}</b><span>{ADDR}</span></div>
<div class="contact-line"><b data-i18n="lbl_hours">{reg('lbl_hours', 'Horario')}</b>{T('span', 'hours_txt', HOURS)}</div>
<div class="direct-contact">
<a class="btn btn-ghost-dark" href="{TEL_H}">{svg('phone')}<span class="btn-label" data-i18n="btn_llamar">Llamar ahora</span></a>
<a class="btn btn-brass" href="{WA}" rel="noopener" target="_blank">{svg('wa', 'btn-ico btn-ico-wa')}<span class="btn-label" data-i18n="btn_wa">Escribir por WhatsApp</span></a>
</div>
</div>
<div class="contact-form-wrap">
{T('h2', 'form_h', 'Cuéntanos qué necesitas', 'h-3', 'style="margin-top:0;margin-bottom:28px;color:var(--ink-text)"')}
<form id="quote-form" novalidate="">
<div class="form-grid">
{field('f-nombre', 'f_nombre', 'Nombre', f'<input data-i18n-attr-placeholder="{A("ph_nombre", "Tu nombre completo")}" id="f-nombre" name="nombre" placeholder="Tu nombre completo" required="" type="text"/>')}
{field('f-empresa', 'f_empresa', 'Empresa o comunidad', f'<input data-i18n-attr-placeholder="{A("ph_empresa", "Nombre de la empresa o comunidad")}" id="f-empresa" name="empresa" placeholder="Nombre de la empresa o comunidad" type="text"/>')}
{field('f-email', 'lbl_email', 'Email', f'<input data-i18n-attr-placeholder="{A("ph_email", "tu@email.com")}" id="f-email" name="email" placeholder="tu@email.com" required="" type="email"/>')}
{field('f-telefono', 'f_tel', 'Teléfono', '<input id="f-telefono" name="telefono" placeholder="600 000 000" required="" type="tel"/>')}
<div class="field">
<label data-i18n="f_servicio" for="f-servicio">{reg('f_servicio', 'Servicio que necesitas')}</label>
<select id="f-servicio" name="servicio" required="">
{options}
</select>
<span class="field-error"></span>
</div>
{field('f-fecha', 'f_fecha', 'Fecha aproximada', '<input id="f-fecha" name="fecha" type="date"/>')}
{field('f-mensaje', 'f_msg', 'Mensaje', f'<textarea data-i18n-attr-placeholder="{A("ph_msg", "Cuéntanos brevemente el tipo de servicio, el lugar y cualquier detalle importante.")}" id="f-mensaje" name="mensaje" placeholder="Cuéntanos brevemente el tipo de servicio, el lugar y cualquier detalle importante." required=""></textarea>')}
<div class="field full field-check">
<div class="check-row"><input id="f-privacidad" name="privacidad" required="" type="checkbox" value="si"/><label data-i18n="consent_lbl" for="f-privacidad">{reg('consent_lbl', 'He leído y acepto la <a href="#/legal">política de privacidad</a>.')}</label></div>
<span class="field-error"></span>
</div>
<div aria-hidden="true" class="hp-field"><label for="f-gotcha">No rellenar</label><input autocomplete="off" id="f-gotcha" name="_gotcha" tabindex="-1" type="text"/></div>
</div>
<div style="margin-top:8px;display:flex;align-items:center;gap:22px;flex-wrap:wrap">
<button class="btn btn-brass" type="submit"><span class="btn-label" data-i18n="btn_enviar">{reg('btn_enviar', 'Enviar solicitud')}</span></button>
<span class="form-note" data-form-mode="demo" data-i18n="form_note_demo">{reg('form_note_demo', 'Formulario de demostración: todavía no envía mensajes. [PENDIENTE: email o sistema de destino]')}</span>
<span class="form-note" data-form-mode="mailto" data-i18n="form_note_mail" hidden="">{reg('form_note_mail', 'Al enviar, se abrirá tu gestor de correo con el mensaje ya redactado.')}</span>
<span class="form-note" data-form-mode="direct" data-i18n="form_note_direct" hidden="">{reg('form_note_direct', 'Tu solicitud nos llegará directamente.')}</span>
</div>
</form>
<div class="form-success" id="form-success-demo">
{T('h3', 'form_demo_t', 'Formulario de demostración', 'h-3')}
{T('p', 'form_demo_p', f'Los datos son correctos, pero esta versión de la web todavía no envía mensajes. Mientras tanto, puedes llamarnos al <a href="{TEL_H}">{TEL}</a> o escribirnos a <a href="mailto:{EMAIL}">{EMAIL}</a>.')}
</div>
<div class="form-success" id="form-success-direct">
{T('h3', 'form_ok_t', 'Solicitud enviada', 'h-3')}
{T('p', 'form_ok_p', f'Gracias. Hemos recibido tu solicitud y nos pondremos en contacto contigo. Si es urgente, llámanos al <a href="{TEL_H}">{TEL}</a>.')}
</div>
<div class="form-success" id="form-success">
{T('h3', 'form_mail_t', 'Tu mensaje está listo para enviarse', 'h-3')}
{T('p', 'form_mail_p', f'Hemos preparado un correo con tus datos. Si no se ha abierto tu gestor de correo, escríbenos a <a href="mailto:{EMAIL}">{EMAIL}</a> o llámanos al <a href="{TEL_H}">{TEL}</a>.')}
</div>
</div>
</div>
</div>
</section>
{faq('cont_faq', 'Preguntas frecuentes.', 'Si no encuentras aquí tu respuesta, llámanos o escríbenos.', [
  ('¿Trabajáis de noche y en fin de semana?', 'Sí. Ofrecemos servicio 24/7, con turnos de mañana, tarde, noche y fines de semana, adaptándonos a las necesidades de cada cliente.'),
  ('¿Se puede contratar un servicio solo por horas o días concretos?', 'Sí. Ofrecemos servicio puntual o permanente, desde pocas horas hasta coberturas fijas o de larga duración.'),
  ('¿Dónde prestáis servicio?', 'Actuamos a nivel nacional, siendo Cataluña nuestra principal área de actividad.'),
  ('¿Un controlador de acceso es lo mismo que un vigilante de seguridad?', 'No. El controlador de acceso tiene una función preventiva y de control, no de intervención, y no sustituye a un vigilante de seguridad. Los vigilantes de seguridad los presta Green Seguridad, la empresa de seguridad privada del grupo.'),
  ('¿Está formado vuestro personal?', 'Sí. Nuestro personal recibe formación específica según el servicio: control de accesos, atención al cliente, gestión de incidencias y prevención de riesgos laborales, entre otras.')], sid='preguntas-frecuentes')}''')

# ------------------------------------------------------------------ LEGAL
legal_items = [
 ('h2', 'lg_h1', '1. Aviso legal'), ('h3', 'lg_h1a', 'Datos identificativos'),
 ('p', 'lg_p1', 'En cumplimiento del artículo 10 de la Ley 34/2002, de servicios de la sociedad de la información y de comercio electrónico (LSSI-CE), se informa de los datos del titular de este sitio web:'),
 ('ul', None, [('lg_li1', f'Titular: {P} (razón social de GreenGroup)'), ('lg_li2', f'CIF: {P}'), ('lg_li3', 'Domicilio: Pº del Vint i Dos de Juliol, 618, local, 08222 Terrassa (Barcelona)'), ('lg_li4', f'Datos registrales: {P}'), ('lg_li5', f'Email: {EMAIL}'), ('lg_li6', f'Teléfono: +34 {TEL}')]),
 ('p', 'lg_p1b', f'Los servicios de seguridad privada que aparecen en esta web los presta Green Seguridad y Vigilancia SL (CIF: {P}; nº de inscripción en el Registro Nacional de Seguridad Privada: RSP 2026/003), empresa de seguridad privada del grupo.'),
 ('h3', 'lg_h1b', 'Condiciones de uso'),
 ('p', 'lg_p2', 'Este sitio web informa sobre los servicios de las empresas del grupo Green. El acceso es gratuito y atribuye la condición de usuario, que acepta estas condiciones. El usuario se compromete a hacer un uso adecuado de los contenidos y a no emplearlos para actividades ilícitas o contrarias a la buena fe.'),
 ('h3', 'lg_h1c', 'Propiedad intelectual e industrial'),
 ('p', 'lg_p3', 'Los textos, fotografías, logotipos, diseño y demás contenidos de este sitio web son titularidad de las empresas del grupo Green o se utilizan con autorización de sus titulares. Queda prohibida su reproducción, distribución o transformación sin autorización expresa. Las marcas y nombres comerciales de terceros que aparecen en la web pertenecen a sus respectivos titulares.'),
 ('h3', 'lg_h1d', 'Responsabilidad'),
 ('p', 'lg_p4', 'El titular procura que la información de este sitio web sea correcta y esté actualizada, pero no se responsabiliza de los errores u omisiones que pudiera contener ni de los daños derivados de interrupciones del servicio ajenas a su control. Los enlaces a sitios de terceros, como redes sociales o WhatsApp, se facilitan como referencia; el titular no es responsable de sus contenidos ni de sus políticas.'),
 ('h3', 'lg_h1e', 'Legislación aplicable'),
 ('p', 'lg_p5', 'Estas condiciones se rigen por la legislación española. Cualquier controversia se someterá a los juzgados y tribunales que correspondan conforme a la normativa aplicable.'),
 ('h2', 'lg_h2', '2. Política de privacidad'), ('h3', 'lg_h2a', 'Responsable del tratamiento'),
 ('p', 'lg_p6', f'{P} (razón social de GreenGroup), con CIF {P} y domicilio en Pº del Vint i Dos de Juliol, 618, local, 08222 Terrassa (Barcelona). Contacto: {EMAIL}.'),
 ('h3', 'lg_h2b', 'Qué datos tratamos'),
 ('p', 'lg_p7', 'Los que nos facilitas a través del formulario de contacto, por teléfono, por correo electrónico o por WhatsApp: nombre, empresa, email, teléfono y la información de tu solicitud (servicio, fecha y mensaje). Si nos envías tu currículum, también los datos que contenga.'),
 ('h3', 'lg_h2c', 'Para qué los usamos'),
 ('p', 'lg_p8', 'Para atender tu solicitud de información o presupuesto, comunicarnos contigo sobre ella y, si contratas nuestros servicios, gestionar la relación comercial. Si tu solicitud es de seguridad privada, la trasladamos a Green Seguridad para que pueda atenderla. No tomamos decisiones automatizadas ni elaboramos perfiles con tus datos.'),
 ('h3', 'lg_h2d', 'Base jurídica'),
 ('p', 'lg_p9', 'Tu consentimiento, que prestas al enviar el formulario marcando la casilla de aceptación (art. 6.1.a del RGPD) y, en su caso, la aplicación de medidas precontractuales a petición tuya (art. 6.1.b del RGPD). Puedes retirar tu consentimiento en cualquier momento, sin que ello afecte a la licitud del tratamiento anterior.'),
 ('h3', 'lg_h2e', 'Cuánto tiempo los conservamos'),
 ('p', 'lg_p10', 'Durante el tiempo necesario para atender tu solicitud y, si llegas a contratar, mientras dure la relación comercial. Después, los conservaremos bloqueados únicamente durante los plazos legalmente exigibles.'),
 ('h3', 'lg_h2f', 'Destinatarios'),
 ('p', 'lg_p11', 'No cedemos tus datos a terceros, salvo obligación legal o lo indicado para las solicitudes de seguridad privada. Pueden acceder a ellos los proveedores que nos prestan servicios técnicos, como el alojamiento web, el correo electrónico o la recepción de formularios, en calidad de encargados del tratamiento y con las garantías que exige la normativa.'),
 ('h3', 'lg_h2g', 'Tus derechos'),
 ('p', 'lg_p12', f'Puedes ejercer tus derechos de acceso, rectificación, supresión, oposición, limitación del tratamiento y portabilidad escribiendo a {EMAIL} e indicando qué derecho deseas ejercer. Si consideras que no hemos atendido correctamente tu solicitud, puedes presentar una reclamación ante la Agencia Española de Protección de Datos (www.aepd.es).'),
 ('h3', 'lg_h2h', 'Seguridad y exactitud de los datos'),
 ('p', 'lg_p13', 'Aplicamos medidas técnicas y organizativas adecuadas para proteger tus datos. Garantizas que los datos que nos facilitas son verdaderos y que, si son de otra persona, cuentas con su autorización. Este sitio web no está dirigido a menores de 14 años.'),
 ('h2', 'lg_h3', '3. Política de cookies'), ('h3', 'lg_h3a', 'Qué son las cookies'),
 ('p', 'lg_p14', 'Las cookies y tecnologías similares, como el almacenamiento local del navegador, son pequeños archivos o datos que una web guarda en tu dispositivo para recordar información sobre tu visita.'),
 ('h3', 'lg_h3b', 'Qué cookies utiliza esta web'),
 ('p', 'lg_p15', '<strong>Técnicas (siempre activas).</strong> Guardamos en el almacenamiento local de tu navegador tu decisión sobre las cookies (green_cookie_consent) y, si en el futuro la web tiene varios idiomas, el idioma elegido (green_lang). Son necesarias para el funcionamiento de la web, no contienen datos personales y no se comparten con nadie.'),
 ('p', 'lg_p16', '<strong>Analíticas (solo si las aceptas).</strong> Si activamos la medición de audiencia, usaremos Google Analytics (Google Ireland Ltd.) para saber, de forma agregada, cuántas personas visitan la web y qué páginas consultan. Instala las cookies _ga y _ga_&lt;ID&gt;, con una duración máxima de dos años. Mientras no las aceptes, no se instalan.'),
 ('h3', 'lg_h3c', 'Cómo gestionarlas'),
 ('p', 'lg_p17', 'Puedes aceptar o rechazar las cookies analíticas en el aviso que aparece en tu primera visita y cambiar tu decisión en cualquier momento desde el enlace «Configurar cookies» del pie de página. También puedes borrar o bloquear las cookies desde la configuración de tu navegador.'),
 ('p', 'lg_upd', '<em>Última actualización: noviembre de 2026.</em>')]
lb = []
for tag, key, val in legal_items:
    if tag == 'ul': lb.append('<ul>' + ''.join(T('li', k, v) for k, v in val) + '</ul>')
    else: lb.append(T(tag, key, val))
legal = main('legal', 'Aviso legal', f'''<header class="page-head">
<div class="container page-head-inner">
{crumbs([(None, 'lg_bc', 'Legal')])}
{T('h1', 'lg_title', 'Aviso legal, privacidad y cookies', 'h-display', 'style="margin-top:20px"')}
{T('p', 'lg_lede', 'Información sobre el titular de este sitio web, el tratamiento de tus datos personales y el uso de cookies.', 'lede')}
</div>
</header>
<section class="section section-paper">
<div class="container" style="max-width:820px">
<div class="legal-body reveal">
''' + '\n'.join(lb) + '''
</div>
</div>
</section>''')

e404 = main('404', 'Página no encontrada', f'''<section class="error-hero">
<div class="container">
{T('p', 'e404_k', 'Error 404', 'eyebrow', 'style="color:var(--brass-bright)"')}
<h1 class="error-code" style="margin-top:20px">404</h1>
{T('h2', 'e404_h', 'Esta página no existe o se ha movido.', 'h-1', 'style="margin-top:20px;color:var(--ink-text)"')}
{T('p', 'e404_p', 'Puede que el enlace esté mal escrito o que la página ya no esté disponible. Vuelve al inicio o consulta directamente nuestros servicios.', 'lede', 'style="margin-top:18px;max-width:52ch;color:var(--ink-text-dim)"')}
<div class="error-links">
{btn('#/', 'btn_volver', 'Volver al inicio')}
{btn('#/servicios', 'btn_ver_serv', 'Ver servicios', 'btn-ghost-dark')}
{btn('#/contacto', 'btn_contactar', 'Contactar', 'btn-ghost-dark')}
</div>
</div>
</section>''')


# ------------------------------------------------------------------ BLOG (datos en src/blog.json)
BLOG = json.load(open(os.path.join(ROOT, 'src', 'blog.json'), encoding='utf-8'))['posts']
BLOG.sort(key=lambda b: b['date'], reverse=True)
MESES = ['enero', 'febrero', 'marzo', 'abril', 'mayo', 'junio', 'julio', 'agosto', 'septiembre', 'octubre', 'noviembre', 'diciembre']
def fecha(d):
    y, m, dd_ = d.split('-'); return f'{int(dd_)} de {MESES[int(m) - 1]} de {y}'
def bposts(part): return [b for b in BLOG if b['part'] == part]
BLOG_INFO = {
 'gg': dict(route='blog', brand='GreenGroup', h1='Blog de GreenGroup', strip_h='Noticias de servicios auxiliares.',
            lede='Cada lunes, una noticia sobre servicios auxiliares, controladores de acceso y el día a día del sector.'),
 'gs': dict(route='segblog', brand='Green Seguridad', h1='Blog de Green Seguridad', strip_h='Noticias de seguridad privada.',
            lede='Cada lunes, una noticia sobre seguridad privada y el trabajo de los vigilantes de seguridad.',
            head=('gs-tres', 'alt_segblog', 'Vigilantes de Green Seguridad', 'center 30%')),
}
def bcard(b, cls='blog-card'):
    k = b['id']
    return f"""<a class="{cls} reveal" data-route="{k}" href="#/{k}">
<div class="blog-card-img">{img(b['img'], 'alt_' + k, b['title'], pos=b.get('pos'))}</div>
<div class="blog-card-body"><time datetime="{b['date']}">{fecha(b['date'])}</time>
{T('h3', k + '_t', b['title'])}
{T('p', k + '_x', b['excerpt'], 'blog-card-x') if cls == 'blog-card' else ''}
</div></a>"""
def blog_index(part):
    i = BLOG_INFO[part]; r = i['route']
    crumb = crumbs(([('#/seginicio', 'gs_bc', 'Seguridad privada')] if part == 'gs' else []) + [(None, 'nav_blog', 'Blog')])
    v = main(r, 'Blog', page_head(r, i.get('head'), crumb, r + '_h1', i['h1'], i['lede'], i['lede']) + f"""
<section class="section section-paper blog-index">
<div class="container">
<div class="blog-grid">
{''.join(bcard(b) for b in bposts(part))}
</div>
</div>
</section>""")
    return v.replace('<main ', '<main data-part="gs" ', 1) if part == 'gs' else v
def blog_post(b):
    k = b['id']; part = b['part']; i = BLOG_INFO[part]
    crumb = crumbs(([('#/seginicio', 'gs_bc', 'Seguridad privada')] if part == 'gs' else []) + [('#/' + i['route'], 'nav_blog', 'Blog'), (None, k + '_bc', fecha(b['date']))])
    paras = '\n'.join(T('p', f'{k}_p{n}', t) for n, t in enumerate(b['body']))
    src = ''.join(f'<li><a href="{html.escape(u)}" rel="noopener" target="_blank">{html.escape(t)}</a></li>' for t, u in b.get('sources', []))
    cta_r = '#/segcontacto' if part == 'gs' else '#/contacto'
    v = main(k, b['title'], page_head(k, (b['img'], 'alt_' + k, b['title'], b.get('pos', 'center 50%')), crumb, k + '_h1', b['title'], b['excerpt'], b['excerpt']) + f"""
<section class="section section-paper blog-post">
<div class="container blog-post-wrap">
<p class="blog-post-date"><time datetime="{b['date']}">{fecha(b['date'])}</time> · {i['brand']}</p>
<div class="blog-post-body reveal">
{paras}
</div>
{('<div class="blog-post-src"><h4 data-i18n="blog_src">' + reg('blog_src', 'Fuentes') + '</h4><ul>' + src + '</ul></div>') if src else ''}
<div class="blog-post-actions">{btn('#/' + i['route'], 'btn_blog_back', 'Volver al blog', 'btn-ghost-dark')}{btn(cta_r, 'btn_presupuesto', 'Solicita presupuesto')}</div>
</div>
</section>""")
    return v.replace('<main ', '<main data-part="gs" ', 1) if part == 'gs' else v
def blog_strip(part):
    i = BLOG_INFO[part]
    return f"""<div class="blog-strip-in only-{part}">
<div class="blog-strip-head">
<div>{T('p', 'blog_k', 'Blog', 'eyebrow')}{T('h2', 'blog_strip_h_' + part, i['strip_h'], 'h-1')}{T('p', 'blog_strip_p_' + part, i['lede'], 'blog-strip-p')}</div>
{btn('#/' + i['route'], 'btn_ver_blog', 'Ver el blog')}
</div>
<div class="blog-strip-list">
{''.join(bcard(b, 'blog-mini') for b in bposts(part)[:3])}
</div>
</div>"""
blog_views = [blog_index('gg'), blog_index('gs')] + [blog_post(b) for b in BLOG]
blog_strip_html = f"""<section aria-label="Blog" class="section blog-strip">
<div class="container">
{blog_strip('gg')}
{blog_strip('gs')}
</div>
</section>"""

# ------------------------------------------------------------------ PIE
def flist(items):
    return '\n'.join(f'<li><a data-i18n="{k}" data-route="{r}" href="#/{r}">{t}</a></li>' for r, k, t, *_ in items)
footer = f'''<footer class="site-footer">
<div class="container">
<div class="footer-top">
<div class="footer-brand">
{brands('footer')}
{T('p', 'ft_txt_gg', 'Controladores de acceso, auxiliares de servicio, portería y conserjería, parking y limpieza para empresas, comunidades y eventos.', 'only-gg')}
{T('p', 'ft_txt_gs', 'Green Seguridad: vigilantes de seguridad para eventos, empresas y comunidades. Empresa de seguridad privada del grupo Green.', 'only-gs')}
<div class="footer-social">
{social}
</div>
</div>
<div class="footer-col">
<h4 data-i18n="mob_servicios">Servicios auxiliares</h4>
<ul>
{flist(SVC_GG)}
</ul>
</div>
<div class="footer-col">
<h4 data-i18n="mob_seguridad">Seguridad privada</h4>
<ul>
{flist(SVC_GS)}
<li><a data-i18n="nav_contacto" data-route="segcontacto" href="#/segcontacto">Contacto</a></li>
<li><a data-i18n="nav_nosotros" data-route="nosotros" href="#/nosotros">Nosotros</a></li>
</ul>
</div>
<div class="footer-col">
<h4 data-i18n="nav_contacto">Contacto</h4>
<ul>
<li><a href="{TEL_H}">{TEL}</a></li>
<li><a href="mailto:{EMAIL}">{EMAIL}</a></li>
<li>{T('span', 'ft_addr', 'Pº del Vint i Dos de Juliol, 618, local<br/>08222 Terrassa (Barcelona)')}</li>
<li class="only-desktop"><a data-i18n="ft_legal" data-route="legal" href="#/legal">{reg('ft_legal', 'Aviso legal · Privacidad · Cookies')}</a></li>
</ul>
<div class="footer-legal only-mobile"><h4 data-i18n="lg_bc">Legal</h4><a class="footer-legal-link" data-route="legal" href="#/legal"><span>Aviso legal</span><span>Privacidad</span><span>Cookies</span></a></div>
</div>
</div>
{T('p', 'ft_partner', f'Los servicios de seguridad privada los presta Green Seguridad y Vigilancia SL, empresa de seguridad privada con nº de habilitación RSP 2026/003. Los servicios auxiliares los presta GreenGroup y no incluyen funciones de vigilancia.', 'footer-partner')}
<div class="footer-bottom">
{T('span', 'ft_copy', f'© 2026 GreenGroup ({P}). Todos los derechos reservados.')}
<span class="footer-bottom-links"><a data-i18n="ft_legal2" data-route="legal" href="#/legal">{reg('ft_legal2', 'Aviso legal — Política de privacidad — Política de cookies')}</a><button class="link-btn" data-cookie-settings="" data-i18n="ck_settings" hidden="" type="button">{reg('ck_settings', 'Configurar cookies')}</button></span>
</div>
</div>
</footer>

<a aria-label="Escribir por WhatsApp" class="wa-float" data-i18n-attr-aria-label="{A('a_wa', 'Escribir por WhatsApp')}" href="{WA}" rel="noopener" target="_blank">{svg('wa', 'wa-float-ico')}</a>
<div aria-labelledby="cookie-title" class="cookie-banner" hidden="" role="region">
<div class="cookie-inner">
<p class="cookie-text"><strong data-i18n="ck_title" id="cookie-title">{reg('ck_title', 'Cookies')}</strong> {T('span', 'ck_text', 'Usamos cookies técnicas necesarias para que la web funcione y, solo si lo aceptas, cookies de análisis para saber cómo se usa y mejorarla. Puedes cambiar tu elección en cualquier momento.')} <a data-i18n="ck_more" href="#/legal">{reg('ck_more', 'Más información')}</a></p>
<div class="cookie-actions"><button class="btn btn-ghost-dark" data-cookie="rejected" type="button"><span class="btn-label" data-i18n="ck_reject">{reg('ck_reject', 'Rechazar')}</span></button><button class="btn btn-brass" data-cookie="accepted" type="button"><span class="btn-label" data-i18n="ck_accept">{reg('ck_accept', 'Aceptar')}</span></button></div>
</div>
</div>'''

body = '\n'.join([header, mobile, home, servicios, controladores, auxiliares, conserje, parking, limpieza, seginicio, seguridad, segservicios, segeventos, segempresas, segcomunidades, seghoteles, nosotros, contacto, legal, e404] + blog_views + [blog_strip_html, footer]) + '\n'
body = body.replace('BLOGGG', ','.join(b['id'] for b in bposts('gg'))).replace('BLOGGS', ','.join(b['id'] for b in bposts('gs')))
open(OUT, 'w', encoding='utf-8').write(body)
TITLES = {r: t for r, t in re.findall(r'data-page-title="([^"]*)" hidden="" id="view-([a-z0-9]+)"', body)[::1] and [(m[1], html.unescape(m[0])) for m in re.findall(r'data-page-title="([^"]*)" hidden="" id="view-([a-z0-9]+)"', body)]}
json.dump({'texts': KEYS, 'attrs': ATTRS, 'titles': TITLES}, open(OUT + '.es.json', 'w'), ensure_ascii=False, indent=1)
print('ok', len(body), 'keys', len(KEYS), 'attrs', len(ATTRS), 'pages', len(TITLES))
