#!/usr/bin/env python3
"""Build dist/movil.html: the same site forced into its phone layout (390 px wide frame),
so it can be reviewed and commented on from a desktop. Run after build.py."""
import os, re
ROOT = os.path.dirname(os.path.abspath(__file__))
page = open(os.path.join(ROOT, 'dist', 'index.html'), encoding='utf-8').read()
W, H = 390, 844

# 1) replace the desktop scaling script with a fixed phone-frame setup
start = page.index('<script>\n/* Fixed design width')
end = page.index('</script>', start) + len('</script>')
setup = f"""<script>
/* Mobile preview: phone layout in a {W} px frame */
(function(){{
  var de=document.documentElement;
  de.classList.add('mobile-preview');
  de.style.setProperty('--vw','{W/100}px'); de.style.setProperty('--vh','{H/100}px');
  window.__sz=1; window.__mp=true;
  window.__k=function(){{return 1;}};
  window.__vz=function(){{return 1;}};
}})();
</script>"""
page = page[:start] + setup + page[end:]

# 2) phone breakpoints always on, desktop-only blocks always off
page = page.replace('@media (max-width:640px)', '@media all').replace('@media (max-width:560px)', '@media all')
page = page.replace('@media (min-width:641px)', '@media not all')

# 3) frame + keep fixed layers inside the frame
frame = f"""
<style>
html.mobile-preview{{background:#2b3a42}}
html.mobile-preview body{{max-width:{W}px;margin:0 auto;min-height:100vh;overflow-x:hidden;overflow-x:clip;box-shadow:0 0 0 1px rgba(0,208,132,.35),0 30px 80px rgba(0,0,0,.6)}}
html.mobile-preview .cookie-banner,html.mobile-preview .mobile-menu,html.mobile-preview .cg-lightbox,html.mobile-preview .pi-modal{{left:max(0px,calc(50% - {W//2}px)) !important;right:max(0px,calc(50% - {W//2}px)) !important;width:auto !important}}
html.mobile-preview .mobile-menu:not(.open){{visibility:hidden}}
html.mobile-preview .wa-float{{right:max(18px,calc(50% - {W//2}px + 18px))}}
</style>
"""
page = page.replace('</style>\n', '</style>\n' + frame, 1)

# 4) scripts that measure the window: use the frame instead
page = page.replace("var vwc = window.innerWidth / ((window.__vz && window.__vz()) || 1);", f"var vwc = {W};")
page = page.replace("var vwc = window.innerWidth / vz, vhc = (window.innerHeight || document.documentElement.clientHeight) / vz;",
                    f"var vwc = {W}, vhc = window.innerHeight, mpL = document.body.getBoundingClientRect().left;")
page = page.replace("pop.style.setProperty('--px', (vwc / 2 - gr.left / k) + 'px');",
                    "pop.style.setProperty('--px', (vwc / 2 - (gr.left - mpL) / k) + 'px');")
page = page.replace('<title>GREEN GROUP</title>', '<title>GREEN GROUP — Vista móvil</title>')
open(os.path.join(ROOT, 'dist', 'movil.html'), 'w', encoding='utf-8').write(page)
print('dist/movil.html', round(len(page)/1024), 'KB')
