# Mixes the game's blast sounds from real recordings (all CC0, opengameart.org: rubberduck "25 CC0 bang / firework SFX", Joth "Chunky Explosion", NenadSimic "Muffled Distant Explosion").
# python3 tools/sounds.py <folder with the recordings>   -> src/*.mp3
import sys, subprocess, numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
D = sys.argv[1]; SR = 44100; rg = np.random.default_rng(7)
def rd(f, rate=1.):
    x = np.frombuffer(subprocess.check_output(['ffmpeg', '-v', 'error', '-i', f'{D}/{f}', '-ac', '1', '-ar', str(int(SR / rate)), '-f', 'f32le', '-']), 'f4').astype(float)
    i = np.argmax(abs(x) > .06 * abs(x).max()); return x[max(0, i - 40):] / abs(x).max()
def flt(x, lo=None, hi=None, o=2):
    if lo: x = sosfilt(butter(o, lo, 'high', fs=SR, output='sos'), x)
    if hi: x = sosfilt(butter(o, hi, 'low', fs=SR, output='sos'), x)
    return x
class Mix:
    def __init__(s, sec): s.y = np.zeros(int(sec * SR))
    def put(s, x, t, g, fade=None):
        x = x.copy() * g
        if fade: x *= np.exp(-np.arange(len(x)) / SR / fade)
        i = int(t * SR); n = min(len(x), len(s.y) - i); s.y[i:i + n] += x[:n]; return s
def city(sec, rt, lo=140, hi=2600):   # the street answering back: walls near, then far, then everything
    n = int(sec * SR); t = np.arange(n) / SR; h = flt(rg.standard_normal(n), lo, hi) * np.exp(-t * 6.9 / rt) * np.minimum(1, t / .05) * .05
    for d, g in ((.061, .5), (.104, .38), (.171, .34), (.262, .26), (.39, .2), (.57, .13)): h[int(d * SR):int(d * SR) + 60] += g * np.hanning(60) / 8
    return h / np.sqrt((h * h).sum())
def sub(f0, f1, sec, k): t = np.arange(int(sec * SR)) / SR; f = f1 + (f0 - f1) * np.exp(-t * k); return np.sin(2 * np.pi * np.cumsum(f) / SR) * np.exp(-t * 4.2 / sec) * np.minimum(1, t / .003)
def metal(sec, n, t0, t1):            # torn plates landing: struck-metal partials, thinning out
    m = Mix(sec)
    for _ in range(n):
        t = t0 + (t1 - t0) * rg.random() ** 1.7; f = 260 * 2 ** (rg.random() * 3.1); L = .05 + rg.random() * .28; k = np.arange(int(L * 4 * SR)) / SR; x = sum(np.sin(2 * np.pi * f * r * k + rg.random() * 6) * np.exp(-k / L * (1 + j * .8)) / (1 + j) for j, r in enumerate((1, 1.51, 2.32, 2.93, 4.11)))
        m.put(x, t, (.2 + rg.random() * .8) * (1 - .6 * (t - t0) / (t1 - t0)))
    return m.y / abs(m.y).max()
def rubble(sec, t0, t1, n=240):       # grit and small pieces raining down
    m = Mix(sec)
    for _ in range(n):
        t = t0 + (t1 - t0) * rg.beta(1.6, 3.2); L = .004 + rg.random() * .02; k = int(L * 5 * SR); m.put(flt(rg.standard_normal(k), 500 + rg.random() * 900, 2500 + rg.random() * 5000, 1) * np.exp(-np.arange(k) / SR / L), t, rg.random() ** 2)
    return m.y / abs(m.y).max()
def out(name, y, drive=1.2, peak=.94, end=.25, kb=96):
    y = flt(y, 28); y = np.tanh(y / abs(y).max() * drive); y = y / abs(y).max() * peak; k = int(end * SR); y[-k:] *= np.linspace(1, 0, k) ** 2
    subprocess.run(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(SR), '-ac', '1', '-i', '-', '-c:a', 'libmp3lame', '-b:a', f'{kb}k', f'src/{name}.mp3'], input=y.astype('f4').tobytes(), check=True); y.astype('f4').tofile(f'/tmp/{name}.raw')
def hit(y, ts, d, floor):              # keep the crack in front of the body
    k = np.arange(len(y)) / SR; e = np.full(len(y), floor)
    for t in ts: e = np.maximum(e, np.where(k >= t - .002, floor + (1 - floor) * np.exp(-np.maximum(0, k - t) / d), floor))
    return y * e
wet = lambda y, h, g: y + g * fftconvolve(y, h)[:len(y)]
can1, can2, can4, b6, fw3, fw4, ch, mu = rd('z/cannon_01.ogg'), rd('z/cannon_02.ogg'), rd('z/cannon_04.ogg'), rd('z/bang_06.ogg'), rd('z/fw_03.ogg'), rd('z/fw_04.ogg', .8), rd('chunky.mp3'), rd('muffled.wav')
# a small machine going up, two takes
for i, (a, r) in enumerate(((can4, .82), (can1, .74))):
    m = Mix(2.1); m.put(b6, 0, .8).put(rd('z/cannon_04.ogg' if i == 0 else 'z/cannon_01.ogg', r), 0, 1.).put(flt(ch, 90, 2400), 0, .75, .38).put(sub(120, 42, .7, 14), 0, .55); y = wet(hit(m.y, [0], .045, .36), city(1.6, 1.1), .2); y += .085 * metal(2.1, 16, .16, 1.3) + .05 * rubble(2.1, .1, 1.7, 160); out(f'blast{i + 1}', y, 1.3)
# the big ones: crack, a long body, a second gulp of fire, then the street and the pieces coming down
m = Mix(4.4); m.put(b6, 0, .9).put(rd('z/cannon_04.ogg', .6), 0, 1.1).put(rd('z/cannon_02.ogg', .55), .035, .9).put(ch, 0, 1.25, 1.1).put(rd('chunky.mp3', .72), .16, .85, 1.0).put(mu, 0, .5).put(sub(95, 30, 1.6, 7), 0, .8).put(flt(fw4, 180, 3000), .1, .2)
y = wet(hit(m.y, [0, .17], .075, .4), city(3., 2.4), .26); y += .1 * metal(4.4, 34, .4, 3.) + .075 * rubble(4.4, .3, 3.8, 420); out('blastbig', y, 1.5, end=.7)
# sonic boom: two sharp fronts a tenth of a second apart (nose and tail of the pressure wave), then it rolls off through the city
def nwave(T): n = int(T * SR); w = np.linspace(1, -1, n); r = int(.0012 * SR); w[:r] *= np.linspace(0, 1, r); w = np.concatenate([w, -np.exp(-np.arange(int(.03 * SR)) / SR / .004)]); return w
m = Mix(3.6); T = .115; m.put(nwave(T), .012, 1.2)
for t, g in ((.012, 1.), (.012 + T, .92)): m.put(b6, t, g).put(rd('z/cannon_01.ogg', .85), t, g * .95, .16).put(flt(can4, 700), t, g * .5, .05).put(sub(85, 34, .8, 9), t, .4 * g, .12)
m.put(flt(ch, None, 420), .15, .3, .9); h = city(3., 2.9, 60, 900); d = hit(m.y, [.012, .012 + T], .016, .13); y = d + .3 * np.concatenate([np.zeros(int(.17 * SR)), fftconvolve(d, h)])[:len(d)]; k = np.arange(len(y)) / SR; y += .16 * flt(rg.standard_normal(len(y)), 40, 260) * np.exp(-k / .9) * np.minimum(1, k / .25) * (1 + .5 * np.sin(k * 9 + np.sin(k * 5))); out('sonic', y, 1.1, end=.8)
