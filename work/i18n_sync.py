#!/usr/bin/env python3
"""Textos en español: src/body.html es la fuente. Este script copia a src/i18n.json (idioma 'es')
el contenido de cada elemento con data-i18n, los atributos data-i18n-attr-* y los títulos de página,
más los textos que solo usa el JavaScript (src/i18n_extra.json). Los demás idiomas, si se añaden, no se tocan.
Lo ejecuta build.py automáticamente."""
import json, os, sys
from bs4 import BeautifulSoup
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = lambda *a: os.path.join(ROOT, 'src', *a)
soup = BeautifulSoup(open(P('body.html'), encoding='utf-8').read(), 'html.parser')
texts, attrs, titles, warn = {}, {}, {}, []
for el in soup.select('[data-i18n]'):
    k = el['data-i18n']; v = el.decode_contents().strip()
    if k in texts and texts[k] != v: warn.append(f'clave {k}: textos distintos')
    texts.setdefault(k, v)
for attr in ('alt', 'placeholder', 'title', 'aria-label'):
    for el in soup.select('[data-i18n-attr-%s]' % attr):
        attrs.setdefault(el['data-i18n-attr-' + attr], el.get(attr, ''))
for m in soup.select('main.route-view[id^="view-"]'):
    titles[m['id'][5:]] = m.get('data-page-title', '')
extra = json.load(open(P('i18n_extra.json'), encoding='utf-8'))
for k, v in extra.get('texts', {}).items(): texts.setdefault(k, v)
for k, v in extra.get('titles', {}).items(): titles.setdefault(k, v)
d = json.load(open(P('i18n.json'), encoding='utf-8')) if os.path.exists(P('i18n.json')) else {}
d['es'] = {'texts': texts, 'attrs': attrs, 'titles': titles}
json.dump(d, open(P('i18n.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
for w in warn: print('AVISO', w, file=sys.stderr)
