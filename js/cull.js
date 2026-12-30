// The city is drawn block by block: only blocks the camera, the street reflection or the hero's shadow can see are sent to the graphics chip.
import { THREE } from './core.js';
const CELL = 64, F = new THREE.Frustum(), PV = new THREE.Matrix4(), FLIP = new THREE.Box3(), items = [], cells = new Map(); export const stat = { on: 0, all: 0, off: false };
/** take over a standing InstancedMesh: its copies never move, so they are sorted into blocks once. twins share its place list. */
export function add(m, twins = []) { const g = m.geometry; g.computeBoundingSphere(); const s = g.boundingSphere, M = m.instanceMatrix.array, n = m.count, by = new Map(), c = new THREE.Vector3(), T = new THREE.Matrix4();
  for (let i = 0; i < n; i++) { T.fromArray(M, i * 16); c.copy(s.center).applyMatrix4(T); const k = Math.floor(c.x / CELL) + '_' + Math.floor(c.z / CELL); let cell = cells.get(k); if (!cell) cells.set(k, cell = { box: new THREE.Box3(), on: false });
    // the copy's own box, turned and scaled, so tall thin buildings are not measured as giant balls
    if (!g.boundingBox) g.computeBoundingBox(); cell.box.union(g.boundingBox.clone().applyMatrix4(T)); (by.get(cell) || by.set(cell, []).get(cell)).push(i); }
  const at = [m.instanceMatrix, m.instanceColor, ...Object.values(g.attributes).filter(a => a.isInstancedBufferAttribute)].filter(Boolean), order = [...by.values()].flat(), runs = []; let o = 0; for (const [cell, L] of by) { runs.push([cell, o, L.length]); o += L.length; }
  const src = at.map(a => { const w = a.itemSize, d = new a.array.constructor(n * w); order.forEach((i, k) => { for (let j = 0; j < w; j++) d[k * w + j] = a.array[i * w + j]; }); a.setUsage(THREE.DynamicDrawUsage); return [a, d, w]; });
  items.push({ m, twins, src, runs, n, key: null }); stat.all += n; }
/** once per picture, before anything is drawn */
export function update(cam, sun, mirror) { PV.multiplyMatrices(cam.projectionMatrix, cam.matrixWorldInverse); F.setFromProjectionMatrix(PV); let ch = false; sun.updateMatrixWorld(); sun.target.updateMatrixWorld(); sun.shadow.updateMatrices(sun); const SF = sun.shadow.getFrustum();
  for (const c of cells.values()) { let v = stat.off || F.intersectsBox(c.box) || SF.intersectsBox(c.box); if (!v && mirror) { FLIP.copy(c.box); FLIP.min.y = -c.box.max.y; FLIP.max.y = -c.box.min.y; v = F.intersectsBox(FLIP); } if (v !== c.on) { c.on = v; ch = true; } }
  if (!ch) return; stat.on = 0;
  for (const it of items) { let k = 0; for (const [c, o, l] of it.runs) if (c.on) { for (const [a, d, w] of it.src) a.array.set(d.subarray(o * w, (o + l) * w), k * w); k += l; } it.m.count = k; it.m.visible = k > 0; for (const t of it.twins) { t.count = k; t.visible = k > 0; } stat.on += k;
    for (const [a, , w] of it.src) { a.clearUpdateRanges(); if (k) { a.addUpdateRange(0, k * w); a.needsUpdate = true; } } } }
