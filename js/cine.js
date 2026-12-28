// Plays a shot list: { shots: [{ id, dur, cam: [[t, px,py,pz, lx,ly,lz, fov], ...], hand, say }] }, metres, y up.
// The same file drives the grey block-out in Blender (tools/blockout.py), so what gets approved there is what plays here.
const st = x => x * x * (3 - 2 * x), hash = n => { const s = Math.sin(n * 127.1) * 43758.5453; return s - Math.floor(s); };
/** value of a track [[t, a, b, ...], ...] at t: eased between two keys, a smooth curve through three or more */
export function track(keys, t) {
  const n = keys.length; if (n === 1 || t <= keys[0][0]) return keys[0].slice(1); if (t >= keys[n - 1][0]) return keys[n - 1].slice(1);
  let i = 0; while (t > keys[i + 1][0]) i++; const a = keys[i], b = keys[i + 1], h = b[0] - a[0], u = (t - a[0]) / h, out = [];
  if (n === 2) { const k = st(u); for (let j = 1; j < a.length; j++) out.push(a[j] + (b[j] - a[j]) * k); return out; }
  const p = keys[i - 1], q = keys[i + 2], u2 = u * u, u3 = u2 * u;
  for (let j = 1; j < a.length; j++) { const m0 = p ? (b[j] - p[j]) / (b[0] - p[0]) * h : 0, m1 = q ? (q[j] - a[j]) / (q[0] - a[0]) * h : 0; out.push((2 * u3 - 3 * u2 + 1) * a[j] + (u3 - 2 * u2 + u) * m0 + (3 * u2 - 2 * u3) * b[j] + (u3 - u2) * m1); }
  return out;
}
/** slow drift of a camera on a shoulder: two layers, never a rattle */
export const hand = (t, k) => { const w = (f, s) => { const x = t * f + s * 17, i = Math.floor(x); return (hash(i) + (hash(i + 1) - hash(i)) * st(x - i)) * 2 - 1; }; return [0, 1].map(j => (w(.9, j) * .75 + w(2.7, j + 5) * .25) * k); };
export function makeCine(film) {
  const starts = []; let total = 0; for (const s of film.shots) { starts.push(total); total += s.dur; }
  const c = { t: 0, on: false, total, i: -1, shot: null, u: 0,
    start() { c.t = 0; c.i = -1; c.on = true; c.fired = new Set(); },
    /** moves on by dt. cb(shot, first) runs on each cut */
    tick(dt, cb) { if (!c.on) return false; c.t += dt; if (c.t >= total) { c.on = false; return false; } let i = starts.length - 1; while (c.t < starts[i]) i--; c.local = c.t - starts[i]; c.shot = film.shots[i]; c.u = c.local / c.shot.dur; if (i !== c.i) { c.i = i; cb?.(c.shot); } return true; },
    /** runs once, the first time a shot passes a moment */
    once(id, at, fn) { const k = id + at; if (c.shot?.id === id && c.local >= at && !c.fired.has(k)) { c.fired.add(k); fn(); } },
    /** puts a three.js camera where the shot wants it. With ground(x, z), heights in the shot list are above the ground. shift { x, y, z, yaw } films round something that can be anywhere, like a parked car Upright phones get a wider lens so nobody is cut off */
    aim(cam, shift, ground) { const s = c.shot, v = track(cam.aspect < 1 && s.camTall || s.cam, c.local), [hx, hy] = hand(c.t, (s.hand ?? .35) * .006), d = Math.hypot(v[3] - v[0], v[5] - v[2]); let f = v[6]; if (cam.aspect < 1) f = 2 * Math.atan(Math.tan(f * Math.PI / 360) * (s.tall ?? 1.45)) * 180 / Math.PI; const o = shift || { x: 0, y: 0, z: 0 }, g0 = ground ? ground(v[0], v[2]) : 0, g1 = ground ? ground(v[3], v[5]) : 0; if (o.yaw) { const S = Math.sin(o.yaw), C = Math.cos(o.yaw); for (const i of [0, 3]) { const x = v[i], z = v[i + 2]; v[i] = x * C + z * S; v[i + 2] = z * C - x * S; } } v[1] += g0; v[4] += g1; cam.position.set(v[0] + o.x, v[1] + o.y, v[2] + o.z); const lx = v[3] - v[0], lz = v[5] - v[2], l = Math.hypot(lx, lz) || 1; cam.lookAt(v[3] + o.x - lz / l * hx * d, v[4] + o.y + hy * d, v[5] + o.z + lx / l * hx * d); cam.fov = Math.min(f, 100); cam.updateProjectionMatrix(); } };
  return c;
}
