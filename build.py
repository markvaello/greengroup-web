#!/usr/bin/env python3
"""Build dist/index.html from src/*.  Assets live in dist/assets/ and are
referenced by relative path (published alongside the page as separate files)."""
import json, re, os, sys
ROOT = os.path.dirname(os.path.abspath(__file__))
S = lambda p: open(os.path.join(ROOT, 'src', p), encoding='utf-8').read()

ASSET_EXT = {'hero': 'mp4', 'hero-alt': 'webm'}

def asset(m):
    name = m.group(1)
    fn = f"assets/{name}.{ASSET_EXT.get(name, 'webp')}"
    if not os.path.exists(os.path.join(ROOT, 'dist', fn)):
        sys.exit(f"missing asset {fn}")
    return fn

import subprocess
subprocess.run([sys.executable, os.path.join(ROOT, 'work', 'i18n_sync.py')], check=True)   # textos en español = los de body.html
body = re.sub(r'@@ASSET:([a-z0-9-]+)@@', asset, S('body.html'))
i18n = json.loads(S('i18n.json'))
icons = json.loads(S('icons.json'))
flags = json.loads(S('flags.json'))
cfg = json.loads(S('config.json')) if os.path.exists(os.path.join(ROOT, 'src', 'config.json')) else {}

dump = lambda o: json.dumps(o, ensure_ascii=False, separators=(',', ':')).replace('</', '<\\/')
script = (
    f"window.__GREEN_CONFIG__ = {dump(cfg)};\n"
    f"window.__I18N__ = {dump(i18n)};\n"
    f"window.__I18N_ICONS__ = {dump(icons)};\n"
    f"window.__I18N_FLAGS__ = {dump(flags)};\n"
    + S('app.js')
)
def fixed_layout(css):
    """Tablets/desktops are scaled from a 1470 px design (see head.html), so width breakpoints
    must only ever fire on phones: max-width:N (N>640) -> 640, min-width:N (641..1470) -> 641."""
    def cond(m):
        c = m.group(1)
        c = re.sub(r'max-width:\s*(\d+)px', lambda k: 'max-width:640px' if int(k.group(1)) > 640 else k.group(0), c)
        c = re.sub(r'min-width:\s*(\d+)px', lambda k: 'min-width:641px' if 641 <= int(k.group(1)) <= 1470 else k.group(0), c)
        return '@media' + c + '{'
    css = re.sub(r'@media([^{]*)\{', cond, css)
    # viewport units follow the scaled design (variables set by the head script)
    css = re.sub(r'(?<![\w.-])(\d*\.?\d+)vw\b', lambda m: f'calc({m.group(1)} * var(--vw, 1vw))', css)
    css = re.sub(r'(?<![\w.-])(\d*\.?\d+)vh\b', lambda m: f'calc({m.group(1)} * var(--vh, 1vh))', css)
    # Safari / iOS before 18 only understands the -webkit- spelling of these properties
    css = re.sub(r'(?<![\w-])backdrop-filter:([^;}]+)', r'-webkit-backdrop-filter:\1;backdrop-filter:\1', css)
    css = re.sub(r'(?<![\w-])user-select:([^;}]+)', r'-webkit-user-select:\1;user-select:\1', css)
    return css
def clone_home_hero(css):
    """La portada de seguridad privada (#view-seginicio) usa la misma primera sección que la
    portada de GreenGroup: copia de todas las reglas de '#view-home ... .hero…' para ella."""
    out = []
    def walk(text, wrap):
        i = 0
        while True:
            ob = text.find('{', i)
            if ob < 0: return
            sel = text[i:ob]
            if '}' in sel: sel = sel[sel.rfind('}') + 1:]
            sel_s = re.sub(r'/\*.*?\*/', '', sel, flags=re.S).strip()
            d, j = 1, ob + 1
            while j < len(text) and d:
                if text[j] == '{': d += 1
                elif text[j] == '}': d -= 1
                j += 1
            body = text[ob + 1:j - 1]
            if sel_s.startswith('@media') or sel_s.startswith('@supports'):
                walk(body, sel_s)
            elif not sel_s.startswith('@'):
                parts = [x.strip() for x in sel_s.split(',')]
                hit = [x.replace('#view-home', '#view-seginicio') for x in parts if '#view-home' in x and 'hero' in x]
                if hit:
                    rule = ','.join(hit) + '{' + body + '}'
                    out.append(wrap + '{' + rule + '}' if wrap else rule)
            i = j
    walk(re.sub(r'/\*.*?\*/', '', css, flags=re.S), '')
    return '\n/* copia automática: primera sección de la portada de seguridad privada */\n' + '\n'.join(out) + '\n'

PREFIX = '<!DOCTYPE html>\n<html lang="es">\n<meta charset="utf-8">\n'   # deploy.py lo quita
out = PREFIX + S('preview-keep.html') + S('head.html') + '<style>\n' + fixed_layout(S('fonts.css') + S('style.css') + S('inner-mobile.css') + S('green.css') + clone_home_hero(S('style.css') + S('inner-mobile.css') + S('green.css'))) + '\n</style>\n' + body + '\n<script>\n' + script + '\n</script>\n'
os.makedirs(os.path.join(ROOT, 'dist'), exist_ok=True)
open(os.path.join(ROOT, 'dist', 'index.html'), 'w', encoding='utf-8').write(out)

# sanity: every data-i18n key must exist in es; report keys missing per language
used_t = set(re.findall(r'data-i18n="([^"]+)"', body))
used_a = set(re.findall(r'data-i18n-attr-[a-z-]+="([^"]+)"', body))
probs = []
for lang, d in i18n.items():
    mt = sorted(k for k in used_t if k not in d['texts'])
    ma = sorted(k for k in used_a if k not in d['attrs'])
    if mt or ma: probs.append(f"{lang}: missing texts {mt[:10]}{'…' if len(mt)>10 else ''} attrs {ma[:10]}")
size = os.path.getsize(os.path.join(ROOT, 'dist', 'index.html'))
assets = sum(os.path.getsize(os.path.join(ROOT, 'dist', 'assets', f)) for f in os.listdir(os.path.join(ROOT, 'dist', 'assets')))
print(f"index.html {size/1024:.0f} KB; assets {assets/1024/1024:.2f} MB; keys texts={len(used_t)} attrs={len(used_a)}")
print('\n'.join(probs) if probs else 'i18n: all keys present in all languages')
