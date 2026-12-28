#!/usr/bin/env python3
"""Grey block-out of a shot list in Blender. No graphics card needed.
  python3 blockout.py film.json --boxes boxes.json [--glb hero=hero.glb] --out out/ [--film] [--size 960x540]
film.json  the shot list (metres, y up, the three.js way). boxes.json  [[x0,x1,y0,y1,z0,z1], ...]
Writes out/keys/<nn>_<shot>_<a|b|c>.png (start, middle, end of every shot), out/board.jpg, out/blockout.blend, and with --film out/blockout.mp4.
Needs: pip install bpy (Blender 5.x as a module), Pillow, ffmpeg."""
import bpy, json, math, os, sys, argparse, subprocess
from mathutils import Vector, Matrix
ap = argparse.ArgumentParser(); ap.add_argument('film'); ap.add_argument('--boxes'); ap.add_argument('--glb', action='append', default=[]); ap.add_argument('--out', default='out'); ap.add_argument('--film', dest='movie', action='store_true'); ap.add_argument('--size', default='960x540'); ap.add_argument('--near', type=float, default=700, help='leave out boxes further than this from every camera')
A = ap.parse_args(); F = json.load(open(A.film)); OUT = os.path.abspath(A.out); os.makedirs(OUT + '/keys', exist_ok=True); W, H = map(int, A.size.split('x')); FPS = F.get('fps', 24)
B = lambda x, y, z: Vector((x, -z, y))          # three.js (y up) to Blender (z up)
# ---- the same curve the game uses (js/cine.js), so both show the same move
def track(K, t):
    n = len(K)
    if n == 1 or t <= K[0][0]: return K[0][1:]
    if t >= K[-1][0]: return K[-1][1:]
    i = 0
    while t > K[i + 1][0]: i += 1
    a, b = K[i], K[i + 1]; h = b[0] - a[0]; u = (t - a[0]) / h
    if n == 2: k = u * u * (3 - 2 * u); return [p + (q - p) * k for p, q in zip(a[1:], b[1:])]
    p = K[i - 1] if i else None; q = K[i + 2] if i + 2 < n else None; u2, u3 = u * u, u * u * u; o = []
    for j in range(1, len(a)):
        m0 = (b[j] - p[j]) / (b[0] - p[0]) * h if p else 0; m1 = (q[j] - a[j]) / (q[0] - a[0]) * h if q else 0
        o.append((2 * u3 - 3 * u2 + 1) * a[j] + (u3 - 2 * u2 + u) * m0 + (3 * u2 - 2 * u3) * b[j] + (u3 - u2) * m1)
    return o
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
def mat(name, c, r=.8):
    m = bpy.data.materials.new(name); m.use_nodes = True; b = next(n for n in m.node_tree.nodes if n.type == 'BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value = (*c, 1); b.inputs['Roughness'].default_value = r; m.diffuse_color = (*c, 1); return m
SET, WHO, KEY = mat('set', (.62, .64, .67)), mat('who', (.30, .19, .12)), mat('key', (.10, .10, .13))
def mesh(name, v, f, m): me = bpy.data.meshes.new(name); me.from_pydata(v, [], f); me.materials.append(m); o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o
def box(v, f, x0, x1, y0, y1, z0, z1): i = len(v); v += [B(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]; f += [tuple(i + k for k in q) for q in ((0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3))]
cams = [k for s in F['shots'] for k in s['cam']]
if A.boxes:
    v, f = [], []
    for b in json.load(open(A.boxes)):
        cx, cz = (b[0] + b[1]) / 2, (b[4] + b[5]) / 2
        if min(math.hypot(cx - c[1], cz - c[3]) for c in cams) < A.near: box(v, f, *b)
    mesh('set', v, f, SET)
v, f = [], []; g = 4000; box(v, f, -g, g, -1, 0, -g, g); mesh('ground', v, f, SET)
# ---- extra solids named in the shot list: {"kind":"spire|box|ring", ...}
for i, p in enumerate(F.get('props', [])):
    if p['kind'] == 'spire': bpy.ops.mesh.primitive_cone_add(vertices=10, radius1=p['r'], radius2=p['r'] * .25, depth=p['h'], location=B(p['x'], p.get('y', 0) + p['h'] / 2, p['z'])); o = bpy.context.object; o.data.materials.append(KEY)
    elif p['kind'] == 'box': v, f = [], []; box(v, f, *p['box']); o = mesh(p.get('name', 'prop'), v, f, KEY)
    o.name = p.get('name', f'prop{i}')
    if 'from' in p:   # only there from this shot on
        t0 = 0
        for s in F['shots']:
            if s['id'] == p['from']: break
            t0 += s['dur']
        fr = int((t0 + p.get('at', 0)) * FPS) + 1
        for q, h in ((1, True), (fr, False)): o.hide_render = h; o.keyframe_insert('hide_render', frame=q)
# ---- people: a real model if there is one, a jointed grey figure if not
def figure(name):
    root = bpy.data.objects.new(name, None); sc.collection.objects.link(root); v, f = [], []
    for b in ((-.16, .16, .95, 1.48, -.1, .1), (-.1, .1, 1.55, 1.78, -.11, .1), (-.17, -.03, 0, .95, -.08, .08), (.03, .17, 0, .95, -.08, .08), (-.17, -.03, 0, .08, -.24, 0), (.03, .17, 0, .08, -.24, 0), (-.28, -.18, .8, 1.45, -.06, .06), (.18, .28, .8, 1.45, -.06, .06)): box(v, f, *b)
    o = mesh(name + '_body', v, f, WHO); o.parent = root; return root
def car(name):
    root = bpy.data.objects.new(name, None); sc.collection.objects.link(root); v, f = [], []
    for b in ((-.93, .93, .28, .95, -2.4, 2.4), (-.78, .78, .95, 1.45, -1.5, .9)): box(v, f, *b)
    for x in (-.95, .75):
        for z in (-1.75, 1.05): box(v, f, x, x + .2, 0, .68, z, z + .68)
    o = mesh(name + '_body', v, f, WHO if name != 'patrol' else KEY); o.parent = root; return root
GLB = dict(x.split('=', 1) for x in A.glb); people = {}
for name in F.get('actors', {}):
    if name in GLB:
        before = set(bpy.data.objects); bpy.ops.import_scene.gltf(filepath=os.path.abspath(GLB[name])); new = [o for o in bpy.data.objects if o not in before]; root = bpy.data.objects.new(name, None); sc.collection.objects.link(root)
        for o in new:
            if o.parent is None: o.parent = root
            if o.type == 'MESH': o.data.materials.clear(); o.data.materials.append(WHO)
        root['flip'] = 1
    else: root = (car if F.get('kinds', {}).get(name) == 'car' else figure)(name)
    people[name] = root
cd = bpy.data.cameras.new('cam'); cam = bpy.data.objects.new('cam', cd); sc.collection.objects.link(cam); sc.camera = cam; cd.sensor_fit = 'VERTICAL'; cd.sensor_height = 24; cd.clip_end = 6000; cd.clip_start = .1; cam.rotation_mode = 'QUATERNION'
SUN = Vector(F.get('sun', (.3, .8, .4))); L = bpy.data.lights.new('sun', 'SUN'); L.energy = 3.2; L.angle = .02; lo = bpy.data.objects.new('sun', L); sc.collection.objects.link(lo); d = B(*SUN).normalized(); lo.rotation_euler = d.to_track_quat('Z', 'Y').to_euler()
ring = None
if F.get('ring'):   # something hung in front of the sun: it stays in that direction from wherever the camera is
    R = F['ring']; bpy.ops.mesh.primitive_torus_add(major_radius=math.tan(R['radius']) * 1000, minor_radius=9, major_segments=64); ring = bpy.context.object; ring.data.materials.append(KEY); bpy.ops.mesh.primitive_cylinder_add(radius=math.tan(R['radius']) * 780, depth=6, vertices=48); disc = bpy.context.object; disc.data.materials.append(KEY); disc.parent = ring; ring.rotation_mode = 'QUATERNION'; ring.rotation_quaternion = d.to_track_quat('Z', 'Y')
    for o in (ring, disc): o.visible_shadow = False
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; bg = next(n for n in w.node_tree.nodes if n.type == 'BACKGROUND'); bg.inputs[0].default_value = (.60, .64, .70, 1); bg.inputs[1].default_value = .75
def pose(t):
    t0 = 0
    for s in F['shots']:
        if t < t0 + s['dur'] or s is F['shots'][-1]: break
        t0 += s['dur']
    t -= t0; c = track(s['camTall'] if H > W and 'camTall' in s else s['cam'], t); p, l = B(*c[:3]), B(*c[3:6]); cam.location = p; cam.rotation_quaternion = (l - p).to_track_quat('-Z', 'Y'); f = math.radians(c[6]) / 2
    if H > W: f = math.atan(math.tan(f) * s.get('tall', 1.45))
    cd.lens = 12 / math.tan(f)
    for n, r in people.items():
        T = F['actors'][n]; k = T.get(s['id']) or next(iter(T.values())); a = track(k, t); r.location = B(*a[:3]); r.rotation_euler = (0, 0, a[3] + (math.pi if r.get('flip') else 0))
    if ring: ring.location = p + d * 1000
    return s
def key(fr):
    for o in [cam, *people.values(), *([ring] if ring else [])]: o.keyframe_insert('location', frame=fr)
    cam.keyframe_insert('rotation_quaternion', frame=fr); cd.keyframe_insert('lens', frame=fr); [r.keyframe_insert('rotation_euler', frame=fr) for r in people.values()]
total = sum(s['dur'] for s in F['shots']); N = round(total * FPS); sc.render.fps = FPS; sc.frame_start = 1; sc.frame_end = N
for i in range(N): pose(i / FPS); key(i + 1)
sc.render.resolution_x, sc.render.resolution_y = W, H; sc.render.engine = 'CYCLES'; sc.cycles.device = 'CPU'; sc.cycles.samples = 12; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 2; sc.view_settings.view_transform = 'Standard'; sc.render.use_persistent_data = True
bpy.ops.wm.save_as_mainfile(filepath=OUT + '/blockout.blend')
def shoot(fr, path): sc.frame_set(fr); sc.render.filepath = path; bpy.ops.render.render(write_still=True)
t0 = 0; shots = []
for i, s in enumerate(F['shots']):
    for n, u in (('a', .06), ('b', .5), ('c', .94)): p = f"{OUT}/keys/{i + 1:02d}_{s['id']}_{n}.png"; shoot(min(N, int((t0 + s['dur'] * u) * FPS) + 1), p); shots.append((p, f"{i + 1}. {s['id']}  {t0 + s['dur'] * u:.1f}s"))
    t0 += s['dur']
from PIL import Image, ImageDraw
tw = 480; th = round(tw * H / W); board = Image.new('RGB', (tw * 3 + 32, (th + 30) * len(F['shots']) + 8), '#f3efe8'); dr = ImageDraw.Draw(board)
for i, (p, l) in enumerate(shots): x, y = 8 + i % 3 * (tw + 8), 8 + i // 3 * (th + 30); board.paste(Image.open(p).convert('RGB').resize((tw, th)), (x, y)); dr.text((x + 4, y + th + 6), l, fill='#222')
board.save(OUT + '/board.jpg', quality=88); print('board', OUT + '/board.jpg', len(shots), 'key frames,', round(total, 1), 's')
if A.movie:
    os.makedirs(OUT + '/f', exist_ok=True); sc.cycles.samples = 4
    for fr in range(1, N + 1):
        p = f'{OUT}/f/{fr:05d}.png'
        if not os.path.exists(p): shoot(fr, p)   # carries on where it stopped
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-framerate', str(FPS), '-i', OUT + '/f/%05d.png', '-pix_fmt', 'yuv420p', '-crf', '18', OUT + '/blockout.mp4'], check=True); print('film', OUT + '/blockout.mp4')
