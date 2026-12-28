#!/usr/bin/env python3
"""Films an opening straight from a three.js game, frame by frame on a held clock, with the game's own sound, and checks it for flashing.
  python3 film.py URL out.mp4 --seconds 22 --start "JS that starts the opening" --step "JS using dt" --draw "JS" [--ready "JS condition"] [--audio "JS condition"] [--size 960x540] [--fps 24] [--phone]
The game needs a test mode where its own loop stands still and step/draw can be called from outside.
Needs: playwright with Chromium, ffmpeg, Pillow, numpy."""
import argparse, base64, io, subprocess, sys, wave, numpy as np
from PIL import Image
from playwright.sync_api import sync_playwright
a = argparse.ArgumentParser(); [a.add_argument(x) for x in ('url', 'out')]; a.add_argument('--seconds', type=float, default=20); a.add_argument('--start', required=True); a.add_argument('--step', required=True); a.add_argument('--draw', default=''); a.add_argument('--ready', default='true'); a.add_argument('--audio', default='true'); a.add_argument('--size', default='960x540'); a.add_argument('--fps', type=int, default=24); a.add_argument('--phone', action='store_true'); a.add_argument('--bench', action='store_true'); A = a.parse_args()
W, H = map(int, A.size.split('x')); N = round(A.seconds * A.fps); SR = 44100
SOUND = """(()=>{const L=%d;window.__clk=0;class C extends OfflineAudioContext{constructor(){super(2,L,44100);window.__ac=this}get currentTime(){return window.__clk}get state(){return 'running'}resume(){return Promise.resolve()}suspend(){return Promise.resolve()}close(){return Promise.resolve()}}window.AudioContext=window.webkitAudioContext=C;let s=7;Math.random=()=>(s=s*16807%%2147483647)/2147483647})()""" % int(SR * (A.seconds + .5))
with sync_playwright() as p:
    b = p.chromium.launch(args=['--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist', '--allow-file-access-from-files']); cx = b.new_context(viewport={'width': W, 'height': H}, has_touch=A.phone); pg = cx.new_page(); errs = []; pg.on('pageerror', lambda e: errs.append(str(e)[:400])); pg.add_init_script(SOUND)
    pg.goto(A.url); pg.wait_for_function(A.ready, timeout=240000); pg.evaluate(f"()=>{{{A.start}}}")
    try: pg.wait_for_function(A.audio, timeout=20000)
    except Exception: print('sound files not all ready')
    pg.add_style_tag(content='*{transition-duration:.01s!important}')
    ff = subprocess.Popen(['ffmpeg', '-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', str(A.fps), '-c:v', 'mjpeg', '-i', '-', '-pix_fmt', 'yuv420p', '-crf', '17', A.out + '.v.mp4'], stdin=subprocess.PIPE); lum = []
    for i in range(N):
        pg.evaluate(f"(dt)=>{{window.__clk={i / A.fps};{A.step};{A.draw}}}", 1 / A.fps); j = pg.screenshot(type='jpeg', quality=93); ff.stdin.write(j); im = np.asarray(Image.open(io.BytesIO(j)).convert('RGB').resize((32, 18)), float) / 255; im = np.where(im <= .04045, im / 12.92, ((im + .055) / 1.055) ** 2.4); lum.append(im @ [.2126, .7152, .0722])
        if i % 96 == 0: print(i, '/', N, flush=True)
    ff.stdin.close(); ff.wait()
    s = pg.evaluate("""async()=>{if(!window.__ac)return null;const r=await window.__ac.startRendering(),n=r.length,o=new Int16Array(n*2);for(let c=0;c<2;c++){const d=r.getChannelData(Math.min(c,r.numberOfChannels-1));for(let i=0;i<n;i++)o[i*2+c]=Math.max(-1,Math.min(1,d[i]))*32767}const u=new Uint8Array(o.buffer);let t='';for(let i=0;i<u.length;i+=32768)t+=String.fromCharCode.apply(null,u.subarray(i,i+32768));return btoa(t)}""")
    if s:
        raw = base64.b64decode(s); w = wave.open(A.out + '.wav', 'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes(raw); w.close(); print('sound rms', round(float(np.sqrt(np.mean(np.frombuffer(raw, np.int16).astype(float) ** 2))), 1))
        subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-i', A.out + '.v.mp4', '-i', A.out + '.wav', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '160k', '-shortest', '-movflags', '+faststart', A.out], check=True)
    b.close()
# a flash is a pair of opposite swings of a tenth or more with the darker side under .8, over a quarter of the picture; more than 3 a second is the limit, 1 is ours
L = np.array(lum).reshape(N, -1); swings = np.zeros((N, L.shape[1]), int)
for c in range(L.shape[1]):
    ref = L[0, c]; d = 0
    for i in range(1, N):
        v = L[i, c]
        if d >= 0 and v > ref: ref = v
        elif d <= 0 and v < ref: ref = v
        elif abs(v - ref) >= .1 and min(v, ref) < .8: swings[i, c] = 1; d = 1 if v > ref else -1; ref = v
worst = max(((swings[i:i + A.fps].sum(0) >= 2).mean() for i in range(max(1, N - A.fps))), default=0)
print('errors', errs, '| most of the picture that flashed within any one second:', f'{worst:.0%}', '(must stay under 25%)'); sys.exit(1 if errs or worst >= .25 else 0)
