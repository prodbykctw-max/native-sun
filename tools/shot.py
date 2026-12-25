# python3 tools/shot.py WxH[t] name:js|name:js ...   js may use n = window.__ns and go(seconds)
import sys,time
from playwright.sync_api import sync_playwright
wh=sys.argv[1]; touch=wh.endswith('t'); w,h=map(int,wh.rstrip('t').split('x'))
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); pg=b.new_page(viewport={'width':w,'height':h}); errs=[]
    pg.on('pageerror',lambda e:errs.append(str(e)[:900])); pg.on('console',lambda m:errs.append((m.text[:120]+' ... '+m.text[m.text.find('ERROR:'):][:500])) if m.type in('error','warning') else None)
    t=time.time(); pg.goto('file:///home/claude/native-sun/dist/index.html?test&pr=1'+('&touch&q=low' if touch else ''))
    try: pg.wait_for_function('window.__ns',timeout=120000)
    except Exception as e: errs.append('NOT READY')
    print('ready',round(time.time()-t,1))
    if not any('NOT READY' in e for e in errs):
        pg.evaluate("window.n=__ns;"+open("/home/claude/native-sun/tools/bot.js").read()+" window.go=(s,f)=>{for(let i=0;i<s*30;i++){f&&f(i/30);n.step(1/30)}}")
        for a in sys.argv[2:]:
            nm,js=a.split(':',1); r=pg.evaluate('()=>{'+js+'}'); pg.evaluate('n.draw()'); pg.wait_for_timeout(750 if 'say' in nm else 60); pg.screenshot(path=f'out/{nm}.jpg',type='jpeg',quality=88); print(nm,r,round(time.time()-t,1))
        print(pg.evaluate('JSON.stringify(n.info())'))
    for e in [e for e in dict.fromkeys(errs) if 'ReadPixels' not in e][:8]: print('ERR',e)
    b.close()
