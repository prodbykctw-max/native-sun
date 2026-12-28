// The opening: the sun is up, the Overcast shuts it off, and one man on a roof still has light in him. Shot list in film/opening.json
import { clamp, smooth } from './core.js'; import { makeCine, track } from './cine.js'; import film from '../film/opening.json';
export function makeOpening({ S, U, V, cam, iris, foes, fx, snd, hero, fwd, right, body, begin, chest, TEST }) {
  const box = document.querySelector('#film'), line = box.querySelector('p'), c = makeCine(film), still = matchMedia('(prefers-reduced-motion: reduce)').matches, act = film.actors.hero, last = V(), down = [0, 0, 0]; let said = '';
  const mark = () => { try { localStorage.setItem('native-sun-opening', '1'); } catch {} }, seen = () => { if (still) return true; try { return !!localStorage.getItem('native-sun-opening'); } catch { return false; } };
  const O = { c, film, seen, focus: V(),
    play() { S.mode = 'film'; S.t = 0; foes.reset(); fx.blast.clear(); iris.reset(); iris.gone = .95; iris.blades.forEach(b => { b.to = b.swing = 1; }); S.charge = 0; U.uCharge.value = 0; S.shake = 0; S.yaw = S.pitch = S.lean = S.bank = 0; S.face = S.py = undefined; S.vel.set(0, 0, 0); S.pos.set(...act.block[0].slice(1, 4)); last.copy(S.pos); foes.spires.forEach(s => { s.g.visible = false; }); down.fill(0); hero.cape.fresh = true; snd.stage(0); box.hidden = false; box.querySelector('#skip').focus({ preventScroll: true }); requestAnimationFrame(() => box.classList.add('on')); c.start(); mark(); },
    end() { if (S.mode !== 'film') return; c.on = false; said = ''; line.classList.remove('on'); box.classList.remove('on'); setTimeout(() => { if (S.mode !== 'film') box.hidden = true; }, TEST ? 0 : 750); foes.spires.forEach(s => { s.g.visible = true; s.g.position.y = 0; }); iris.gone = 0; cam.up.set(0, 1, 0); begin(); },
    tick(dt) {
      if (!c.tick(dt, s => { hero.cape.fresh ||= s.id === 'roof'; if (s.id === 'sky') S.vel.set(0, 0, 0); })) { O.end(); return; }
      const id = c.shot.id, t = c.local, k = id === 'block' ? 0 : id === 'wheel' ? t : 99;
      // the sun, and the thing that shuts it off
      S.open = S.openTo = k < 1.2 ? 1 : 1 - smooth(1.2, 3.1, k); iris.gone = k < .1 ? .95 : .95 * (1 - smooth(.1, 1.4, k)); if (k > 1.1) iris.blades.forEach(b => { b.to = 0; b.swing *= Math.exp(-dt * 2.4); }); if (id === 'spires' || k > 90) iris.blades.forEach(b => { b.swing = 0; });
      c.once('wheel', 1.1, () => snd.boom(.5)); c.once('wheel', 2.6, () => snd.boom(1));
      // three spires come down, one after another
      foes.spires.forEach((s, i) => { const at = [.35, .8, 1.25][i], q = id === 'spires' ? clamp((t - at) / .5) : k > 90 ? 1 : 0; s.g.visible = q > 0 || (k > 90 && id !== 'spires'); s.g.position.y = 260 * (1 - q * q); if (q >= 1 && !down[i]) { down[i] = 1; if (id === 'spires') { fx.blast.crash(V(s.g.position.x, 2, s.g.position.z), 16); S.shake = Math.max(S.shake, .5); } } });
      // him
      const a = track(act[id] || act.block, t); last.copy(S.pos); S.pos.set(a[0], a[1], a[2]); S.yaw = a[3]; const cut = last.distanceTo(S.pos) > 40; if (dt > 0 && !cut) S.vel.subVectors(S.pos, last).divideScalar(dt).clampLength(0, 60); else S.vel.set(0, 0, 0);
      fwd.set(-Math.sin(S.yaw), id === 'star' ? .16 : .38, -Math.cos(S.yaw)).normalize(); right.set(Math.cos(S.yaw), 0, -Math.sin(S.yaw)); chest.copy(S.pos); chest.y += 1.25;
      const lit = id === 'roof' ? 0 : id === 'star' ? smooth(.4, 2.2, t) : k > 90 && id !== 'spires' && id !== 'shade' ? 1 : 0; S.charge = lit * 100; U.uCharge.value = lit;
      c.once('star', .5, () => snd.rise()); c.once('launch', .55, () => { S.shake = .8; fx.blast.sonic(chest, V(0, 1, 0), .8, chest); });
      const ground = id === 'roof' || id === 'star' || (id === 'launch' && t < .55) || k < 90 || id === 'spires' || id === 'shade'; if (cut) hero.cape.fresh = true; body(dt, ground ? 'stand' : id === 'launch' ? 'boost' : t < .9 ? 'fly' : 'hover', cut);
      foes.tick(dt, chest, S.vel, false); c.aim(cam); S.shake = Math.max(0, S.shake - dt * 1.7); const w = S.shake * S.shake * (id === 'spires' ? 2 : .25), q = U.uTime.value * 19; cam.position.x += Math.sin(q) * w; cam.position.y += Math.sin(q * 1.3 + 1) * w;
      if (id === 'block' || id === 'shade') O.focus.set(100, 0, 236); else if (id === 'wheel' || id === 'spires') O.focus.set(32, 60, 150); else O.focus.copy(S.pos);
      const want = c.shot.say && t > (c.shot.sayAt ?? .35) && t < c.shot.dur - .3 ? c.shot.say : ''; if (want !== said) { said = want; if (want) line.textContent = want; line.classList.toggle('on', !!want); } } };
  box.querySelector('#skip').onclick = O.end; addEventListener('keydown', e => { if (S.mode === 'film' && (e.code === 'Escape' || e.code === 'KeyP')) { e.preventDefault(); e.stopImmediatePropagation(); O.end(); } });
  document.addEventListener('visibilitychange', () => { if (S.mode === 'film' && !TEST) snd.pause(document.hidden); });
  return O;
}
