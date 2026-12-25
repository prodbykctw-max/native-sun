from playwright.sync_api import sync_playwright
with sync_playwright() as p:
    b=p.chromium.launch(args=['--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']); c=b.new_context(viewport={'width':393,'height':760},has_touch=True,is_mobile=True); g=c.new_page(); g.goto('file:///home/claude/native-sun/dist/index.html?test&pr=.5&touch&q=low'); g.wait_for_function('window.__ns'); s=c.new_cdp_session(g)
    t=lambda k,pts:s.send('Input.dispatchTouchEvent',{'type':k,'touchPoints':[{'x':x,'y':y,'id':i} for i,(x,y) in pts]})
    go=lambda n:g.evaluate('n=>{for(let i=0;i<n*30;i++)__ns.step(1/30)}',n); q=lambda e:g.evaluate('()=>{const n=__ns,S=n.S;return '+e+'}')
    g.touchscreen.tap(100,690) if False else g.locator('.go').tap(); go(.3); print('started',q('S.mode'))
    z=q('S.pos.z'); t('touchStart',[(1,(120,520))]); t('touchMove',[(1,(120,460))]); go(1); print('stick flies',round(z-q('S.pos.z'),1),'stick sits under thumb',g.evaluate("document.querySelector('#stick').style.left"))
    y=q('S.yaw'); t('touchStart',[(1,(120,460)),(2,(300,330))]); t('touchMove',[(1,(120,460)),(2,(240,330))]); go(.2); print('look while flying',round(q('S.yaw')-y,2)); t('touchEnd',[]); go(1.2); print('stops',round(q('S.vel.length()'),2))
    m=g.locator('#mark').bounding_box(); t('touchStart',[(1,(m['x']+17,m['y']+17))]); t('touchEnd',[]); y=q('S.yaw'); go(1); print('star tap turns him',round(q('S.yaw')-y,2),m)
    for bname,e in (('beam','n.beamState()'),('shield','S.shield>.8'),('boost','S.vel.length()>55')):
        r=g.locator('#b-'+bname).bounding_box(); t('touchStart',[(1,(r['x']+30,r['y']+30))]); go(1); print(bname,q(e)); t('touchEnd',[]); go(.6)
    for sel in ('#b-beam','#b-shield','#b-boost','#b-flare','#stick','#meter','#goal'):
        r=g.locator(sel).bounding_box(); assert r['x']>=0 and r['y']>=0 and r['x']+r['width']<=393 and r['y']+r['height']<=760,(sel,r)
    print('nothing cut off'); b.close()
