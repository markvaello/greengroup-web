#!/usr/bin/env python3
"""usage: shot.py out.png route [lang] [width] [full]"""
import sys, time
from playwright.sync_api import sync_playwright
out, route = sys.argv[1], sys.argv[2]
lang = sys.argv[3] if len(sys.argv) > 3 else 'es'
width = int(sys.argv[4]) if len(sys.argv) > 4 else 1400
full = (sys.argv[5] == 'full') if len(sys.argv) > 5 else True
URL = 'http://127.0.0.1:8765/index.html'
with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={'width': width, 'height': 900})
    errs = []
    pg.on('console', lambda m: errs.append(m.text) if m.type == 'error' else None)
    pg.on('pageerror', lambda e: errs.append(str(e)))
    pg.add_init_script(f"try{{localStorage.setItem('green_lang','{lang}');localStorage.setItem('green_cookie_consent','rejected')}}catch(e){{}}")
    pg.goto(URL + '#/' + (route if route != 'home' else ''))
    pg.mouse.move(width - 5, 880)
    time.sleep(1.2)
    # force lazy images to load
    pg.evaluate("document.querySelectorAll('img[loading=lazy]').forEach(i=>i.loading='eager')")
    time.sleep(0.8)
    pg.screenshot(path=out, full_page=full)
    if errs: print('ERRORS:', errs)
    b.close()
