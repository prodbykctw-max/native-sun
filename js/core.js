// Shared pieces: numbers everything reads, noise, and the one-time map of which height is in shade at every spot of the city.
import * as THREE from 'three';
export { THREE };
export const Q = new URLSearchParams(location.search), TEST = Q.has('test');
export const TOUCH = matchMedia('(pointer: coarse)').matches || Q.has('touch');
const weak = (() => { try { const g = document.createElement('canvas').getContext('webgl'), e = g.getExtension('WEBGL_debug_renderer_info'), n = e ? g.getParameter(e.UNMASKED_RENDERER_WEBGL) : ''; g.getExtension('WEBGL_lose_context')?.loseContext(); return /Intel|UHD|Iris|Vega \d|Radeon\(TM\) Graphics/i.test(n) && !/Arc/i.test(n); } catch { return false; } })();
export const HI = Q.get('q') ? Q.get('q') === 'high' : !TOUCH && !weak;
export const NO = k => (Q.get('no') || '').split(',').includes(k);   // ?no=maps,rooms,mirror,skin turns one off for side-by-side pictures
export const clamp = (x, a = 0, b = 1) => Math.min(b, Math.max(a, x)), lerp = (a, b, t) => a + (b - a) * t, damp = (a, b, k, dt) => lerp(a, b, 1 - Math.exp(-k * dt)), smooth = (a, b, x) => { x = clamp((x - a) / (b - a)); return x * x * (3 - 2 * x); };
export function rng(s) { return () => { s |= 0; s = s + 0x6D2B79F5 | 0; let t = Math.imul(s ^ s >>> 15, 1 | s); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }
export const V = (x = 0, y = 0, z = 0) => new THREE.Vector3(x, y, z);
export const SUN = V(.10, .40, -.91).normalize();
export const FAR = { n: 512, size: 1024, h: null, s: null, tex: null };
const noi = (() => { const n = 256, d = new Uint8Array(n * n), r = rng(1234); for (let i = 0; i < d.length; i++) d[i] = r() * 256; const t = new THREE.DataTexture(d, n, n, THREE.RedFormat); t.wrapS = t.wrapT = THREE.RepeatWrapping; t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true; return t; })();
const arr = d => { const t = new THREE.DataArrayTexture(d || new Uint8Array(16).fill(127), d ? 512 : 1, d ? 512 : 1, 4); t.format = THREE.RGBAFormat; t.wrapS = t.wrapT = THREE.RepeatWrapping; t.magFilter = THREE.LinearFilter; t.minFilter = d ? THREE.LinearMipmapLinearFilter : THREE.LinearFilter; t.generateMipmaps = !!d; t.anisotropy = 8; t.needsUpdate = true; return t; };
/** scanned brick, concrete, asphalt and pavers, stacked: colour in one, bumps (rg) and roughness (b) in the other */
export async function loadScans(a, n) { const px = async l => { const o = new Uint8Array(512 * 512 * 16), c = document.createElement('canvas'); c.width = c.height = 512; const g = c.getContext('2d', { willReadFrequently: true }); for (let i = 0; i < 4; i++) { const im = new Image(); im.src = l[i]; await im.decode(); g.setTransform(1, 0, 0, -1, 0, 512); g.drawImage(im, 0, 0); o.set(g.getImageData(0, 0, 512, 512).data, i * 512 * 512 * 4); } return arr(o); }; U.tSA.value = await px(a); U.tSN.value = await px(n); }
export const SCAN = `precision highp sampler2DArray; uniform sampler2DArray tSA, tSN; vec3 scA(vec2 p, float l){ return texture(tSA, vec3(p, l)).rgb * 2.; } vec3 scN(vec2 p, float l){ vec3 t = texture(tSN, vec3(p, l)).rgb; return vec3(t.rg * 2. - 1., t.b); }`;
export const U = { tSA: { value: arr() }, tSN: { value: arr() }, tRef: { value: null }, uRefM: { value: new THREE.Matrix4() }, uRefK: { value: 0 }, tNoi: { value: noi }, uTime: { value: 0 }, uSun: { value: SUN }, uSunCol: { value: new THREE.Color() }, uOpen: { value: 0 }, tFar: { value: null }, uFree: { value: [new THREE.Vector4(), new THREE.Vector4(), new THREE.Vector4()] }, uCharge: { value: 1 } };
export const NOISE = `
uniform sampler2D tNoi;
float h1(vec2 p){ p = fract(p * vec2(123.34, 456.21)); p += dot(p, p + 45.32); return fract(p.x * p.y); }
float vn(vec2 p){ vec2 i = floor(p), f = p - i; f = f * f * (3. - 2. * f); return textureLod(tNoi, (i + f + .5) / 256., 0.).r; }
float fbm(vec2 p){ float a = .5, s = 0.; for (int i = 0; i < 4; i++) { s += a * vn(p); p = mat2(1.6, 1.2, -1.2, 1.6) * p + 7.3; a *= .5; } return s * 1.03; }`;
export const FARGL = `uniform sampler2D tFar; float farLit(vec3 p){ vec2 u = p.xz / 1024. + .5; vec2 e = min(u, 1. - u); float k = smoothstep(0., .03, min(e.x, e.y)); float s = texture2D(tFar, u).r; return mix(1., smoothstep(s - 1.2, s + 1.2, p.y), k); }`;
/** boxes: {x0,x1,y,z0,z1}. Fills FAR.h (roof heights) and FAR.s (below this height the sun is blocked) */
export function bakeFar(boxes) {
  const { n, size } = FAR, c = size / n, H = FAR.h = new Float32Array(n * n), S = FAR.s = new Float32Array(n * n); let top = 0;
  for (const b of boxes) { const i0 = Math.max(0, Math.round((b.x0 + size / 2) / c)), i1 = Math.min(n, Math.round((b.x1 + size / 2) / c)), j0 = Math.max(0, Math.round((b.z0 + size / 2) / c)), j1 = Math.min(n, Math.round((b.z1 + size / 2) / c)); for (let j = j0; j < j1; j++) for (let i = i0; i < i1; i++) if (b.y > H[j * n + i]) H[j * n + i] = b.y; top = Math.max(top, b.y); }
  const l = Math.hypot(SUN.x, SUN.z), dx = SUN.x / l, dz = SUN.z / l, tan = SUN.y / l * c;
  for (let j = 0; j < n; j++) for (let i = 0; i < n; i++) { let m = 0; for (let t = 2; t * tan < top - m; t++) { const x = (i + dx * t + .5) | 0, z = (j + dz * t + .5) | 0; if (x < 0 || z < 0 || x >= n || z >= n) break; const h = H[z * n + x] - t * tan; if (h > m) m = h; } S[j * n + i] = m; }
  const t = FAR.tex = new THREE.DataTexture(S, n, n, THREE.RedFormat, THREE.FloatType);
  const half = new Uint16Array(n * n); for (let i = 0; i < half.length; i++) half[i] = THREE.DataUtils.toHalfFloat(S[i]); t.image.data = half; t.type = THREE.HalfFloatType; t.minFilter = t.magFilter = THREE.LinearFilter; t.needsUpdate = true; U.tFar.value = t;
}
const at = (a, x, z) => { const { n, size } = FAR, i = Math.floor((x + size / 2) / size * n), j = Math.floor((z + size / 2) / size * n); return i < 0 || j < 0 || i >= n || j >= n ? 0 : a[j * n + i]; };
export const inSun = p => p.y > at(FAR.s, p.x, p.z);
/** standard material + baked city shade + optional extra shader code. f: { vHead, vMain, head, color, rough, emis, normal } */
export function mat(params, f = {}, Kind = THREE.MeshStandardMaterial) {
  const m = new Kind(params), key = JSON.stringify(f);
  m.onBeforeCompile = s => { Object.assign(s.uniforms, U, f.uniforms || {});
    s.vertexShader = 'varying vec3 vWP;\n' + (f.vHead || '') + s.vertexShader.replace('#include <project_vertex>', `#include <project_vertex>\nvec4 wp_ = vec4(transformed, 1.);\n#ifdef USE_INSTANCING\nwp_ = instanceMatrix * wp_;\n#endif\nvWP = (modelMatrix * wp_).xyz;\n` + (f.vMain || ''));
    s.fragmentShader = 'varying vec3 vWP; uniform float uTime, uOpen, uCharge; uniform vec3 uSun, uSunCol; uniform vec4 uFree[3];\n' + FARGL + NOISE + (f.head || '') + '\n' + s.fragmentShader
      .replace('#include <lights_fragment_begin>', THREE.ShaderChunk.lights_fragment_begin.replace('getDirectionalLightInfo( directionalLight, directLight );', 'getDirectionalLightInfo( directionalLight, directLight ); directLight.color *= farLit(vWP + uSun * 1.2);'))
      .replace('#include <color_fragment>', '#include <color_fragment>\n' + (f.color || '')).replace('#include <roughnessmap_fragment>', '#include <roughnessmap_fragment>\n' + (f.rough || '')).replace('#include <metalnessmap_fragment>', '#include <metalnessmap_fragment>\n' + (f.metal || '')).replace('#include <normal_fragment_maps>', '#include <normal_fragment_maps>\n' + (f.normal || '')).replace('#include <emissivemap_fragment>', '#include <emissivemap_fragment>\n' + (f.emis || '')).replace('#include <lights_fragment_end>', '#include <lights_fragment_end>\n' + (f.lend || '')).replace('#include <opaque_fragment>', (f.out || '') + '\n#include <opaque_fragment>'); };
  m.customProgramCacheKey = () => key; return m;
}
export function canvas(w, h, draw) { const c = document.createElement('canvas'); c.width = w; c.height = h; draw(c.getContext('2d'), w, h); const t = new THREE.CanvasTexture(c); t.colorSpace = THREE.SRGBColorSpace; t.anisotropy = 8; return t; }
