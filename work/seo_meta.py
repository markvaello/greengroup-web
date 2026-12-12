#!/usr/bin/env python3
"""Escribe src/seo.json: por idioma y página -> dirección (slug), título y descripción para Google.

Títulos: «Nombre de la página | GREEN GROUP» en los servicios auxiliares y
«Nombre de la página | GREEN SEGURIDAD» en la parte de seguridad privada.
Descripción: el subtítulo de cada página en la web (salvo Inicio, escrita aparte).
Para añadir un idioma: añade su bloque en SLUG y en TITLES (y sus textos en src/i18n.json)."""
import json, os, re
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
R = ['home', 'servicios', 'controladores', 'auxiliares', 'conserje', 'parking', 'limpieza',
     'seginicio', 'seguridad', 'segservicios', 'segeventos', 'segempresas', 'segcomunidades', 'seghoteles', 'segcontacto', 'nosotros', 'contacto', 'legal', '404']
GS = {'seginicio', 'seguridad', 'segservicios', 'segeventos', 'segempresas', 'segcomunidades', 'seghoteles', 'segcontacto'}
# blog (src/blog.json): índices y una página por entrada
BLOG = json.load(open(os.path.join(ROOT, 'src', 'blog.json'), encoding='utf-8'))['posts']
R = R[:-2] + ['blog', 'segblog'] + [b['id'] for b in BLOG] + R[-2:]
GS |= {'segblog'} | {b['id'] for b in BLOG if b['part'] == 'gs'}

SLUG = {
 'es': dict(servicios='servicios', controladores='controladores-de-acceso', auxiliares='auxiliares-de-servicio',
            conserje='porteria-y-conserjeria', parking='parking', limpieza='limpieza',
            seginicio='seguridad-privada', seguridad='seguridad-privada/vigilantes-de-seguridad', segservicios='seguridad-privada/servicios',
            seghoteles='seguridad-para-hoteles-y-establecimientos', segeventos='seguridad-para-eventos', segempresas='seguridad-para-empresas',
            segcomunidades='seguridad-para-comunidades', segcontacto='contacto-seguridad-privada', nosotros='sobre-nosotros', contacto='contacto', legal='aviso-legal'),
}
TITLES = {
 'es': dict(home='Empresa de Servicios Auxiliares', servicios='Nuestros servicios',
            controladores='Controladores de acceso', auxiliares='Auxiliares de servicio',
            conserje='Portería y conserjería', parking='Gestión de parking', limpieza='Servicio de limpieza',
            seginicio='Empresa de seguridad privada', seguridad='Vigilantes de seguridad', segservicios='Servicios de seguridad privada',
            seghoteles='Seguridad para hoteles y establecimientos', segeventos='Seguridad para eventos',
            segempresas='Seguridad para empresas y comercios', segcomunidades='Seguridad para comunidades',
            segcontacto='Contacto',
            nosotros='Sobre nosotros', contacto='Contacto', legal='Aviso legal, privacidad y cookies',
            **{'404': 'Página no encontrada'}),
}
# descripción de Inicio (las demás salen del subtítulo de cada página)
# descripciones escritas aparte (las demás salen del subtítulo de cada página)
DESC = {
 'es': {'segcontacto': 'Contacta con Green Seguridad: vigilantes de seguridad para eventos, empresas y comunidades. Pide presupuesto sin compromiso.'},
}
HOME_DESC = {
 'es': 'Controladores de acceso, auxiliares de servicio, portería y conserjería, parking y limpieza para empresas, comunidades y eventos. Oficina en Terrassa (Barcelona).',
}
LEDE = {r: r + '_lede' for r in R}
LEDE.update({b['id']: b['id'] + '_lede' for b in BLOG})
LEDE.update(legal='lg_lede', **{'404': 'e404_p'})

SLUG['es'].update(blog='blog', segblog='seguridad-privada/blog',
                  **{b['id']: ('seguridad-privada/blog/' if b['part'] == 'gs' else 'blog/') + b['slug'] for b in BLOG})
TITLES['es'].update(blog='Blog de noticias', segblog='Blog de noticias', **{b['id']: b['title'] for b in BLOG})
DESC['es'].update({b['id']: b['excerpt'] for b in BLOG})
I18N = json.load(open(os.path.join(ROOT, 'src', 'i18n.json'), encoding='utf-8'))
def clean(t):
    t = re.sub(r'<br\s*/?>', ' ', t); t = re.sub(r'<[^>]+>', '', t)
    return re.sub(r'\s+', ' ', t).strip()

out = {}
for L, names in TITLES.items():
    tx = I18N.get(L, I18N['es'])['texts']
    out[L] = {}
    for r in R:
        brand = 'GREEN SEGURIDAD' if r in GS else 'GREEN GROUP'
        desc = HOME_DESC[L] if r == 'home' else DESC.get(L, {}).get(r) or clean(tx.get(LEDE[r]) or I18N['es']['texts'][LEDE[r]])
        out[L][r] = {'title': names[r] + ' | ' + brand, 'desc': desc, 'slug': SLUG[L].get(r, '')}
json.dump(out, open(os.path.join(ROOT, 'src', 'seo.json'), 'w'), ensure_ascii=False, indent=1)
for L in out:
    for r in R:
        t, d = out[L][r]['title'], out[L][r]['desc']
        if len(t) > 70 or len(d) > 200: print('largo', L, r, len(t), len(d))
print('ok', ', '.join(out))
