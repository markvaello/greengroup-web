"""Helpers to add/change Spanish source strings and track which keys need
(re)translation into the other six languages."""
import json, os
ROOT = os.path.dirname(os.path.abspath(__file__))
P = os.path.join(ROOT, 'src', 'i18n.json')
C = os.path.join(ROOT, 'work', 'changed_keys.json')

def _load(path, default):
    return json.load(open(path, encoding='utf-8')) if os.path.exists(path) else default

def set_es(kind, entries):
    """kind: 'texts' | 'attrs' | 'titles'; entries: {key: spanish}"""
    d = _load(P, None)
    ch = _load(C, {'texts': [], 'attrs': [], 'titles': []})
    for k, v in entries.items():
        if d['es'][kind].get(k) != v:
            d['es'][kind][k] = v
            if k not in ch[kind]:
                ch[kind].append(k)
    json.dump(d, open(P, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
    json.dump(ch, open(C, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

def set_lang(lang, kind, entries):
    d = _load(P, None)
    d[lang][kind].update(entries)
    json.dump(d, open(P, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
