import sys
from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--autoplay-policy=no-user-gesture-required'])
    for q,vp in (('',(1100,640)),('&touch&q=low',(390,844))):
        pg=b.new_page(viewport={'width':vp[0],'height':vp[1]}); errs=[]; pg.on('pageerror',lambda e:errs.append(str(e)[:300])); pg.on('console',lambda m:errs.append(m.text[:300]) if m.type=='error' else None)
        pg.goto('file:///home/claude/native-sun/dist/index.html?test&pr=.5'+q); pg.wait_for_function('window.__ns',timeout=120000); print('---',vp); print(pg.evaluate(open('/home/claude/native-sun/tools/boom.js').read())); print('errors',errs[:4]); pg.close()
    b.close()
