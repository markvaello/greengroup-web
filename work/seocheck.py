import sys, os, re, json
from playwright.sync_api import sync_playwright
D=os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))),'deploy')
urls=['/'+os.path.relpath(r,D).replace('index.html','').replace('./','') for r,_,f in [(os.path.join(b,'index.html'),0,0) for b,_,fs in os.walk(D) if 'index.html' in fs]]
urls=sorted(set(u if u.endswith('/') else u for u in urls))
urls=[u.replace('//','/') for u in urls]+['/no-existe/']
W=[int(x) for x in sys.argv[1].split(',')] if len(sys.argv)>1 else [1280,390]
bad=0
with sync_playwright() as p:
    b=p.chromium.launch()
    for w in W:
        ctx=b.new_context(viewport={'width':w,'height':900})
        pg=ctx.new_page(); errs=[]
        pg.on('pageerror', lambda e: errs.append(str(e)))
        pg.on('console', lambda m: errs.append('console:'+m.text) if m.type=='error' else None)
        for u in urls:
            errs.clear()
            pg.goto('http://127.0.0.1:8766'+u); pg.wait_for_timeout(500)
            info=pg.evaluate("""()=>({t:document.title,l:document.documentElement.lang,m:[...document.querySelectorAll('main')].map(x=>x.id+(x.hidden?'(h)':'')).join(','),h1:(document.querySelector('main:not([hidden]) h1')||{}).textContent,can:(document.querySelector('link[rel=canonical]')||{}).href,u:location.pathname,fade:!!document.querySelector('main.route-fade')})""")
            ok = not errs and info['m'] and '(h)' not in info['m'] and info['h1']
            if not ok: bad+=1
            if not ok or w==W[0] and u in('/','/en/','/ar/contact/','/no-existe/'):
                print(w,u,'OK' if ok else 'BAD',info['l'],info['m'],'|',info['t'][:60],'|',(info['h1'] or '')[:40],'|',info['can'],errs[:3])
        ctx.close()
    b.close()
print('pages',len(urls),'bad',bad)
