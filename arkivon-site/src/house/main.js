// The 3D house on the home page: outside view, open floors, rooms, and the design panel.
import * as THREE from 'three';
import { RoomEnvironment } from 'three/addons/environments/RoomEnvironment.js';
import { build, GROUPS } from './model.js';
import { makeTextures } from './textures.js';
import { ROOMS, OUTSIDE, FIELDS, PAINT, DEPTH, keyOf, defaults, fix, decode, encode, roomSize, extension, show } from './options.js';
import { price, readSkip } from './price.js';

const C = (h) => new THREE.Color(h), lerp = (a, b, k) => a + (b - a) * k, clamp = (v, a, b) => Math.min(b, Math.max(a, v));
const LEVELS = ['Ground floor', 'First floor', 'Loft'];

// A short rest between steps, so the page still answers taps and scrolling during the set-up.
const rest = () => globalThis.scheduler?.yield?.() ?? new Promise((r) => setTimeout(r));

export async function start(root) {
  const $ = (q) => root.querySelector(q), canvas = $('canvas'), still = matchMedia('(prefers-reduced-motion: reduce)').matches;
  const small = () => innerWidth < 861;
  const renderer = new THREE.WebGLRenderer({ canvas, antialias: true, powerPreference: 'high-performance' });
  renderer.shadowMap.enabled = true; renderer.shadowMap.type = THREE.PCFShadowMap; renderer.shadowMap.autoUpdate = false; renderer.toneMapping = THREE.ACESFilmicToneMapping;
  const scene = new THREE.Scene(), camera = new THREE.PerspectiveCamera(35, 1, 0.05, 400), house = new THREE.Group(); scene.add(house);
  await rest(); const pm = new THREE.PMREMGenerator(renderer); scene.environment = pm.fromScene(new RoomEnvironment(), 0.04).texture; pm.dispose();
  const cube = new THREE.WebGLCubeRenderTarget(256, { generateMipmaps: true, minFilter: THREE.LinearMipmapLinearFilter }), eyes = new THREE.CubeCamera(0.1, 60, cube); scene.add(eyes);
  const TX = await makeTextures(rest), groups = Object.fromEntries(GROUPS.map((g) => { const o = new THREE.Group(); house.add(o); return [g, o]; }));

  // ---- what the visitor has chosen
  let mode = 'outside', level = -1, active = null, move = null;
  let S = decode(new URLSearchParams(location.search).get('design')) || fix(defaults()), L, lamps = 1;

  // ---- surfaces
  const std = (color, rough = 0.8, extra = {}) => new THREE.MeshStandardMaterial({ color, roughness: rough, ...extra });
  const mapped = (k, rough, extra = {}) => std('#ffffff', rough, { map: TX[k], ...(TX[`${k}B`] ? { bumpMap: TX[`${k}B`], bumpScale: 1.2 } : {}), ...extra });
  const glass = (o, color = '#dfe9ee') => std(color, 0.04, { transparent: true, opacity: o, metalness: 0.1, envMapIntensity: 1.6, depthWrite: false });
  const light = (color, k) => std(color, 0.6, { emissive: C(color), emissiveIntensity: k });
  const M = {
    core: std('#ddd5c8', 0.95), ceil: std('#6f6b64', 0.95, { emissive: C('#efe0c8') }), trim: std('#f1eee6', 0.5), band: std('#d9d1c2', 0.85), stone: std('#cfc5b3', 0.8), lead: std('#3c4146', 0.6), frames: std('#f1eee6', 0.45), white: std('#f1ede5', 0.9),
    glass: glass(0.16), smoke: glass(0.34, '#4a3f36'), mirror: new THREE.MeshBasicMaterial({ color: '#dfe2e2', envMap: cube.texture }), brass: std('#c39a4e', 0.28, { metalness: 0.95 }), steel: std('#b9bcbe', 0.3, { metalness: 0.9 }), steelD: std('#6d7072', 0.35, { metalness: 0.9 }), black: std('#1b1a19', 0.38), cord: std('#1b1a19', 0.5), cap: std('#c39a4e', 0.28, { metalness: 0.95 }), dark: std('#2b2622', 0.85), screen: std('#0c0d0f', 0.12), none: std('#000'),
    oak: mapped('oak', 0.55), walnut: mapped('walnut', 0.5), marble: mapped('marble', 0.18), ceramic: std('#efe9dd', 0.35), basin: std('#d8d4cb', 0.2), frame: std('#4b3524', 0.5), art: std('#b8a184', 0.9), rug: mapped('fabric', 1, { color: C('#cbbba2') }), mat: mapped('fabric', 1, { color: C('#5a4a38') }),
    sofa: mapped('fabric', 1, { color: C('#a89a86') }), linen: mapped('fabric', 1, { color: C('#e4d9c6') }), cush1: mapped('fabric', 1, { color: C('#8a5a3c') }), cush2: mapped('fabric', 1, { color: C('#6f7b62') }), coat: mapped('fabric', 1, { color: C('#4c4a45') }), book1: std('#8b4a34', 0.8), book2: std('#d3c2a2', 0.8), book3: std('#3d5148', 0.8), fruit: std('#c9772f', 0.6),
    leaf: mapped('foliage', 0.8, { color: C('#6f9455') }), stem: std('#5d5a35', 0.9), hedge: mapped('foliage', 1, { color: C('#46633a') }), tree: mapped('foliage', 1, { color: C('#5d7a42') }), bark: std('#4a3a2b', 1), fence: std('#6a5039', 0.9), pot: std('#a8623f', 0.9), grass: mapped('grass', 1), road: mapped('road', 0.95), paving: mapped('paving', 0.9), roof: mapped('roof', 0.75),
    nbrick: std('#a39382', 0.95, { map: TX['brick.stock'] }), nroof: mapped('roof', 0.85, { color: C('#b9b6b4') }), ndark: std('#1a2028', 0.15), ndoor: std('#2c3a4c', 0.5), nwin: light('#ffc27a', 1), bulb: light('#ffe2b0', 2), shadeL: light('#ffdca8', 0.8), strip: light('#ffd092', 2), fire: light('#ff5a14', 1.4), glow: light('#ffd9a0', 0.8),
    edge: new THREE.MeshBasicMaterial({ color: '#0d0703', transparent: true, alphaMap: TX.edge, opacity: 0.42, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -2, polygonOffsetUnits: -2 }), blob: new THREE.MeshBasicMaterial({ color: '#0d0703', transparent: true, alphaMap: TX.blob, opacity: 0.6, depthWrite: false, polygonOffset: true, polygonOffsetFactor: -4, polygonOffsetUnits: -4 }),
  };
  M.edge.side = M.blob.side = THREE.DoubleSide;
  const LIT = { bulb: 2.6, shadeL: 0.9, strip: 2.4, fire: 1.3, glow: 0.9, nwin: 0.9 }, NOSHADOW = new Set(['glass', 'smoke', 'edge', 'blob', 'strip', 'bulb', 'shadeL', 'grass', 'road', 'ceil', 'cord', 'cap']);
  const finish = (m, { map = null, bump = null, color = '#ffffff', rough = 0.55 }) => { if (!!m.map !== !!map || !!m.bumpMap !== !!bump) m.needsUpdate = true; m.map = map; m.bumpMap = bump; m.bumpScale = 1.2; m.color.set(color); m.roughness = rough; };
  function paintAll() {
    const wood = (key, v) => finish(M[key] ||= std('#fff'), v === 'oak' || v === 'walnut' ? { map: TX[v] } : { color: PAINT[v][1], rough: 0.42 });
    for (const { key, f } of FIELDS) {
      const v = S[key], k = f.k;
      if (k === 'wall') finish(M[key] ||= std('#fff'), { color: PAINT[v][1], bump: TX.plaster, rough: 0.92 }), M[key].bumpScale = 0.35;
      else if (k === 'floor') finish(M[key] ||= std('#fff'), { map: TX[`floor.${v}`], bump: TX[`floor.${v}B`], rough: v === 'tile' || v === 'slate' ? 0.4 : 0.48 });
      else if (['wood', 'isle', 'desk', 'pcol', 'door'].includes(k)) wood(key, v);
      else if (k === 'top') finish(M[key] ||= std('#fff'), v === 'marble' ? { map: TX.marble, rough: 0.16 } : v === 'oak' ? { map: TX.oak, rough: 0.4 } : { color: v === 'quartz' ? '#ddd7cb' : '#232324', rough: 0.2 });
      else if (k === 'tile') finish(M[key] ||= std('#fff'), { map: TX.wallTile, bump: TX.wallTileB, color: PAINT[v][1], rough: 0.18 });
      else if (k === 'brick') finish(M.brick ||= std('#fff'), { map: TX[`brick.${v}`], bump: TX[`brick.${v}B`], rough: 0.95 });
      else if (k === 'frames') M.frames.color.set(PAINT[v][1]);
    }
    M.brick.bumpScale = 3;
  }
  function rebuild() {
    const r = build(S); L = r.L;
    for (const g of Object.values(groups)) { for (const m of g.children) m.geometry.dispose(); g.clear(); }
    for (const p of r.parts) {
      const geo = new THREE.BufferGeometry(); geo.setAttribute('position', new THREE.Float32BufferAttribute(p.p, 3)); geo.setAttribute('normal', new THREE.Float32BufferAttribute(p.n, 3)); geo.setAttribute('uv', new THREE.Float32BufferAttribute(p.u, 2)); geo.setIndex(p.i);
      const m = new THREE.Mesh(geo, M[p.m] || M.none); m.castShadow = !NOSHADOW.has(p.m); m.receiveShadow = !['edge', 'blob', 'glass', 'smoke'].includes(p.m); m.renderOrder = p.m === 'glass' || p.m === 'smoke' ? 3 : p.m === 'edge' || p.m === 'blob' ? 1 : 0; groups[p.g].add(m);
    }
    house.position.set(-L.W / 2, 0, DEPTH / 2); place();
  }
  // What cannot be seen from a view is not drawn.
  const hide = { plan: 'street', living: 'g1 c1 g2 c2', kitchen: 'g1 c1 g2 c2', hall: 'g2 c2', bed: 'g0', dress: 'g0', bath: 'g0', loft: 'g0' };
  const base = (g) => ({ g1: L.F1, c1: L.F1, g2: L.F2, c2: L.F2 }[g] || 0), over = { site: -1, street: -1, g0: 0, c0: 1, g1: 1, c1: 2, g2: 2, c2: 3 };
  let lift = 0; // how far the floors above the open one have risen
  function place(shadows = true) { for (const g of GROUPS) { const up = level >= 0 && over[g] > level ? lift : 0; groups[g].position.y = base(g) + up * (9 + over[g] * 1.5); groups[g].visible = up < 0.98 && !(hide[mode === 'room' && !move ? active : mode] || '').includes(g); } if (shadows) renderer.shadowMap.needsUpdate = true; }

  // ---- light
  const sun = new THREE.DirectionalLight('#fff', 2); sun.castShadow = true; sun.shadow.mapSize.setScalar(small() ? 1024 : 2048); Object.assign(sun.shadow.camera, { left: -15, right: 15, top: 15, bottom: -15, near: 1, far: 70 }); sun.shadow.bias = -0.0006; sun.shadow.normalBias = 0.03; scene.add(sun, sun.target);
  const hemi = new THREE.HemisphereLight('#fff', '#fff', 1); scene.add(hemi);
  const names = ['living', 'hall', 'kitchen', 'bed', 'dress', 'bath', 'loft', 'land'], bulbs = names.map(() => { const p = new THREE.PointLight('#ffd6a6', 0, 9, 1.7); scene.add(p); return p; });
  const key = new THREE.PointLight('#ffdfbb', 0, 13, 1.35); key.castShadow = true; key.shadow.mapSize.set(1024, 1024); key.shadow.camera.near = 0.08; key.shadow.camera.far = 13; key.shadow.bias = -0.003; key.shadow.normalBias = 0.03; key.shadow.radius = 4; scene.add(key);
  const sky = new THREE.Mesh(new THREE.SphereGeometry(200, 32, 20), new THREE.ShaderMaterial({ side: THREE.BackSide, depthWrite: false, uniforms: { a: { value: C('#fff') }, b: { value: C('#fff') }, c: { value: C('#fff') }, s: { value: new THREE.Vector3() }, k: { value: 0 } },
    vertexShader: 'varying vec3 v; void main(){ v = normalize(position); gl_Position = projectionMatrix * modelViewMatrix * vec4(position, 1.); }',
    fragmentShader: 'varying vec3 v; uniform vec3 a,b,c,s; uniform float k; void main(){ vec3 n = normalize(v); float h = max(n.y, 0.); vec3 q = mix(c, b, smoothstep(0., .22, h)); q = mix(q, a, smoothstep(.12, .75, h)); q += c * pow(max(dot(n, s), 0.), 14.) * k; gl_FragColor = vec4(q, 1.);\n#include <tonemapping_fragment>\n#include <colorspace_fragment>\n }' })); scene.add(sky);
  scene.fog = new THREE.Fog('#fff', 40, 130);
  const TIME = [ // time of day: sky, sun, soft light, lamps
    { t: 0, a: '#4a86c5', b: '#9cc3e2', c: '#dbe8ee', sun: '#fff1da', si: 3.6, el: 52, az: -38, h: '#dcebf7', g: '#8d826c', hi: 1.5, l: 0.12, e: 0.5, x: 0.92 },
    { t: 0.45, a: '#456f9f', b: '#b9b9b4', c: '#ffcf9a', sun: '#ffb870', si: 3.2, el: 17, az: -52, h: '#cfd3dc', g: '#7b6850', hi: 1.0, l: 0.55, e: 0.42, x: 0.98 },
    { t: 0.72, a: '#1d3252', b: '#5d5f7c', c: '#e2895a', sun: '#ff9a62', si: 1.0, el: 7, az: -62, h: '#7f8db4', g: '#4a3d33', hi: 0.75, l: 1, e: 0.3, x: 1.08 },
    { t: 1, a: '#070e1b', b: '#101c30', c: '#233350', sun: '#8fa8dc', si: 0.55, el: 38, az: 32, h: '#42527c', g: '#1b1a1c', hi: 0.5, l: 1, e: 0.2, x: 1.14 }];
  let time = 0.72;
  function lights() {
    const i = Math.max(0, TIME.findIndex((q) => q.t >= time) - 1), A = TIME[i], B = TIME[i + 1] || A, k = clamp((time - A.t) / (B.t - A.t || 1), 0, 1), n = (p) => lerp(A[p], B[p], k), c = (p) => C(A[p]).lerp(C(B[p]), k);
    const el = (n('el') * Math.PI) / 180, az = (n('az') * Math.PI) / 180, dir = new THREE.Vector3(Math.sin(az) * Math.cos(el), Math.sin(el), Math.cos(az) * Math.cos(el));
    sun.position.copy(dir).multiplyScalar(34); sun.color.copy(c('sun')); sun.intensity = n('si'); hemi.color.copy(c('h')); hemi.groundColor.copy(c('g')); const inside = mode === 'room'; hemi.intensity = n('hi') * (inside ? 0.62 : 1); lamps = n('l'); scene.environmentIntensity = n('e') * (inside ? 0.85 : 1); renderer.toneMappingExposure = n('x'); M.grass.color.set(mode === 'plan' ? '#5d5a4c' : '#c3c9b0'); M.ceil.emissiveIntensity = lerp(0.42, 0.3, lamps) + (time > 0.9 ? 0.04 : 0);
    sky.material.uniforms.a.value.copy(c('a')); sky.material.uniforms.b.value.copy(c('b')); sky.material.uniforms.c.value.copy(c('c')); sky.material.uniforms.s.value.copy(dir); sky.material.uniforms.k.value = n('si') > 0.6 ? 0.5 : 0; scene.fog.color.copy(c('c')).lerp(c('b'), 0.5);
    for (const [m, v] of Object.entries(LIT)) M[m].emissiveIntensity = v * (m === 'fire' ? 1 : 0.15 + 0.85 * lamps);
    const O = house.position; names.forEach((id, j) => { const r = L.rooms[id], b = bulbs[j], y = L.floorY[id] + (over_(id) ? 9 : 0); b.position.set((r.x0 + r.x1) / 2 + O.x, y + r.h - 0.55, O.z - (r.d0 + r.d1) / 2); b.intensity = over_(id) || id === active ? 0 : (id === 'kitchen' || id === 'loft' ? 13 : 8) * lamps * (mode === 'outside' ? 1.5 : 1); });
    const kid = active || (mode === 'plan' ? ['living', 'bed', 'loft'][level] : null); if (kid) { const r = L.rooms[kid]; key.position.set((r.x0 + r.x1) / 2 + O.x, L.floorY[kid] + r.h - 0.62, O.z - (r.d0 + r.d1) / 2); key.intensity = (inside ? 11 : 6) * (0.25 + 0.75 * lamps) * clamp((r.x1 - r.x0) * (r.d1 - r.d0) / 20, 0.55, 1.7); } else key.intensity = 0;
    renderer.shadowMap.needsUpdate = true; glassy = true;
    const mins = Math.round((13 + time * 8.5) * 12) * 5, hh = Math.floor(mins / 60); $('.h-time output').textContent = `${hh > 12 ? hh - 12 : hh}:${String(mins % 60).padStart(2, '0')} pm`;
  }
  const over_ = (id) => level >= 0 && mode === 'plan' && { living: 0, hall: 0, kitchen: 0, bed: 1, land: 1, dress: 1, bath: 1, loft: 2 }[id] > level;

  // ---- camera. Always a target point, two angles and a distance.
  let cam = { x: 0, y: 3, d: 4.5, yaw: -0.5, pitch: 0.12, dist: 30, fov: 34 }, w = 1, h = 1, off = [0, 0], offNow = [0, 0];
  const fit = (wide, high, fov) => { const f = Math.tan((fov * Math.PI) / 360), aw = small() ? w : w - Math.abs(off[0]) * 2, ah = h - Math.abs(off[1]) * 2; return Math.max((high * h) / ah / (2 * f), (wide * w) / aw / (2 * f * (w / h))); };
  const outside = () => { const p = w < h, home = root.dataset.in === 'no'; if (home) return { x: L.W / 2, y: 4.4, d: 2.5, yaw: p ? -0.42 : -0.5, pitch: 0.05, dist: p ? (L.W + 3.6) / (2 * Math.tan((34 * Math.PI) / 360) * (w / h)) : 11.6 / (2 * Math.tan((34 * Math.PI) / 360)) + 5, fov: 34 }; return { x: L.W / 2, y: p ? 4.1 : 3.9, d: 2.5, yaw: p ? -0.42 : -0.52, pitch: 0.075, dist: p ? fit(L.W + 4.4, 12, 34) : fit(L.W + 9, 12.2, 34), fov: 34 }; };
  const plan = (n) => { const len = n === 0 ? Math.max(DEPTH, L.KD) : DEPTH, p = w < h, pitch = p ? 1.25 : 1.12; return { x: L.W / 2, y: [0, L.F1, L.F2][n] + 0.6, d: len / 2 + (n === 2 ? 0.2 : 0), yaw: 0, pitch, dist: fit(L.W + 1.6, (len + 1) * Math.sin(pitch) + 2.4, 32) + 1.5, fov: 32 }; };
  function eye(id) {
    const r = L.rooms[id], W = L.W, y = L.floorY[id];
    const [e, t] = { living: [[r.x1 - 0.62, 1.52, r.d1 - 0.42], [0.2, 1.12, 1.75]], hall: [[r.x0 + 0.42, 1.55, 0.5], [W - 0.55, 1.12, 3.7]], kitchen: [[W - 0.55, 1.6, r.d0 + 0.5], [1.0, 0.98, r.d1 - 1.5]], bed: [[0.5, 1.55, 0.5], [r.x1 - 0.4, 1.1, 2.95]], dress: [[r.x1 / 2 + 0.25, 1.55, r.d0 + 0.25], [r.x1 / 2 - 0.45, 1.05, DEPTH - 0.4]], bath: [[L.X1 + 0.5, 1.55, r.d0 + 0.3], [r.x0 + 0.62, 0.98, DEPTH - 1.2]], loft: [[W - 1.25, 1.55, r.d1 - 0.45], [1.0, 1.0, r.d0 + 1.35]] }[id];
    return look([e[0], y + e[1], e[2]], [t[0], y + t[1], t[2]], w < h ? 74 : 60);
  }
  function look(e, t, fov) { const X = e[0] - t[0], Y = e[1] - t[1], Z = t[2] - e[2], dist = Math.hypot(X, Y, Z); return { x: t[0], y: t[1], d: t[2], yaw: Math.atan2(X, Z), pitch: Math.asin(Y / dist), dist, fov }; }
  const spot = (c) => { const k = Math.cos(c.pitch) * c.dist; return [c.x + Math.sin(c.yaw) * k, c.y + Math.sin(c.pitch) * c.dist, c.d - Math.cos(c.yaw) * k]; };
  function aim() {
    const [x, y, d] = spot(cam), O = house.position; camera.position.set(x + O.x, y, O.z - d); camera.lookAt(cam.x + O.x, cam.y, O.z - cam.d); camera.fov = cam.fov; camera.aspect = w / h;
    camera.setViewOffset(w, h, offNow[0], offNow[1], w, h); camera.updateProjectionMatrix(); sky.position.copy(camera.position);
  }
  function fly(to, { time: ms = 1500, lift: up = null, done } = {}) {
    let dy = to.yaw - cam.yaw; dy -= Math.round(dy / (2 * Math.PI)) * 2 * Math.PI; const from = { ...cam }, o0 = [...offNow], l0 = lift; to = { ...to, yaw: cam.yaw + dy };
    move = { t0: performance.now(), ms: still ? 1 : ms, step(k) { const e = k < 0.5 ? 4 * k ** 3 : 1 - (-2 * k + 2) ** 3 / 2; for (const q in to) cam[q] = q === 'dist' ? from[q] * (to[q] / from[q]) ** e : lerp(from[q], to[q], e); offNow = [lerp(o0[0], off[0], e), lerp(o0[1], off[1], e)]; if (up !== null) { lift = lerp(l0, up, e); place(k === 1); } }, done };
    draw();
  }

  // ---- drawing only when something changes
  let glassy = false; function reflect() { if (active !== 'bed' && active !== 'bath') return; const [x, y, d] = spot(cam), r = L.rooms[active]; M.mirror.visible = false; eyes.position.set(lerp(x, (r.x0 + r.x1) / 2, 0.5) + house.position.x, y, house.position.z - lerp(d, (r.d0 + r.d1) / 2, 0.5)); eyes.update(renderer, scene); M.mirror.visible = true; }
  let queued = true, shown = true, dirty = false; const draw = () => { if (!queued && shown) { queued = true; requestAnimationFrame(frame); } };
  function frame(now) {
    queued = false;
    if (dirty) { dirty = false; rebuild(); lights(); }
    if (move) { const k = clamp((now - move.t0) / move.ms, 0, 1); move.step(k); if (k === 1) { const f = move.done; move = null; f?.(); } }
    aim(); if (glassy && !move) { glassy = false; reflect(); } renderer.render(scene, camera); dots(); if (move) draw();
  }
  new IntersectionObserver(([e]) => { shown = e.isIntersecting; draw(); }).observe(root);
  function resize() {
    w = root.clientWidth; h = $('.h-stage').clientHeight; renderer.setPixelRatio(Math.min(devicePixelRatio, small() ? 1.75 : 2)); renderer.setSize(w, h, false);
    if (!L || move) return draw(); inset(); offNow = [...off]; if (mode === 'outside') cam = outside(); else if (mode === 'plan') cam = plan(level); else cam.fov = w < h ? 74 : 60; draw();
  }
  function inset() { if (root.dataset.in === 'no') { off = small() ? [0, Math.round(h * 0.17)] : [-Math.round(w * 0.2), 0]; return; } const p = $('.h-panel'), open = root.dataset.panel === 'open' && !p.hidden; off = !open ? [0, 0] : small() ? [0, Math.round(p.offsetHeight / 2)] : [Math.round(p.offsetWidth / 2), 0]; }

  // ---- labels on the picture
  const box = $('.h-dots'), tag = (text, no, fn) => { const b = document.createElement('button'); b.type = 'button'; b.className = 'h-dot'; b.innerHTML = `<i>${no}</i><span>${text}</span>`; b.addEventListener('click', fn); box.append(b); return b; };
  const floorTags = LEVELS.map((n, i) => tag(n, ['G', '1', '2'][i], () => openLevel(i))), roomTags = ROOMS.map((r) => tag(r.name, r.no, () => openRoom(r.id)));
  const V = new THREE.Vector3(); function put(b, x, y, d, on) { if (on) { V.set(x + house.position.x, y, house.position.z - d).project(camera); on = V.z < 1 && Math.abs(V.x) < 1.05 && Math.abs(V.y) < 1.05; } b.hidden = !on; if (on) b.style.transform = `translate(${((V.x + 1) / 2) * w}px,${((1 - V.y) / 2) * h}px) translate(-50%,-50%)`; }
  function dots() {
    const sideways = Math.sin(cam.yaw) < 0 ? L.W + 0.3 : -0.3; floorTags.forEach((b, i) => put(b, small() ? L.W * 0.8 : sideways, [1.6, L.F1 + 1.4, L.F2 + 1.3][i], -0.4, mode === 'outside' && root.dataset.in === 'yes' && !move && Math.cos(cam.yaw) > -0.2));
    ROOMS.forEach((r, i) => { const q = L.rooms[r.id]; put(roomTags[i], (q.x0 + q.x1) / 2 - (r.id === 'hall' ? 0.45 : 0), L.floorY[r.id] + 0.9, (q.d0 + q.d1) / 2, mode === 'plan' && r.level === level && !move); });
  }

  // ---- moving between views
  const tabs = [...root.querySelectorAll('.h-tabs button')], enter = () => { if (root.dataset.in === 'yes') return; root.dataset.in = 'yes'; document.documentElement.classList.add('in-house'); size(); window.scrollTo({ top: root.getBoundingClientRect().top + scrollY - (document.querySelector('.top')?.offsetHeight || 0), behavior: 'instant' }); if (!history.state?.house) history.pushState({ house: 1 }, ''); };
  const size = () => { w = root.clientWidth; h = $('.h-stage').clientHeight; renderer.setSize(w, h, false); };
  const mark = () => { root.dataset.mode = mode; tabs.forEach((b, i) => b.setAttribute('aria-pressed', String(i === 0 ? mode === 'outside' : level === i - 1))); };
  function openLevel(n) { enter(); const was = level, from = mode; if (from === 'room') { lift = 0; } mode = 'plan'; active = null; if (from !== 'plan') lift = 0; if (from === 'plan' && n > was) lift = 1; level = n; panel(null); mark(); place(); lights(); inset(); fly(plan(n), { lift: 1, time: 1700 }); say(`${LEVELS[n]}. Choose a room.`); }
  function openRoom(id) { enter(); const r = ROOMS.find((q) => q.id === id), hop = mode === 'room'; level = r.level; mode = 'room'; active = id; lift = hop ? 0 : lift; mark(); panel(r); inset(); place(); lights(); fly(eye(id), { time: hop ? 1100 : 1700, done: () => { lift = 0; lights(); place(); draw(); } }); say(`${r.name}. Drag to look round.`); }
  function openOutside() { enter(); const from = mode; mode = 'outside'; active = null; panel(OUTSIDE); mark(); inset(); lights(); fly(outside(), { lift: 0, time: 1700, done: () => { level = -1; mark(); lights(); draw(); } }); if (from === 'room') lift = 0; say('Outside. Choose a floor.'); }
  function leave() { root.dataset.in = 'no'; document.documentElement.classList.remove('in-house'); size(); mode = 'outside'; active = null; panel(null); mark(); inset(); lights(); fly(outside(), { lift: 0, time: 1200, done: () => { level = -1; mark(); lights(); draw(); } }); }
  const say = (t) => { $('.h-say').textContent = t; };
  tabs.forEach((b, i) => b.addEventListener('click', () => (i ? openLevel(i - 1) : openOutside())));
  $('.h-enter').addEventListener('click', () => openLevel(0)); $('.h-exit').addEventListener('click', () => history.back()); addEventListener('popstate', () => { if (root.dataset.in === 'yes') leave(); });
  addEventListener('keydown', (e) => { if (root.dataset.in !== 'yes') return; if (e.key === 'Escape') mode === 'room' ? openLevel(level) : history.back(); });

  // ---- touch and mouse
  const P = new Map(); let gone = 0, pinch = 0;
  const turn = (dx, dy) => {
    if (move) return; const k = mode === 'room' ? (cam.fov / 60) * 0.0042 : 0.006;
    if (mode === 'room') { const e = spot(cam); cam.yaw += dx * k; cam.pitch = clamp(cam.pitch - dy * k * -1, -0.95, 0.95); const c = Math.cos(cam.pitch) * cam.dist; cam.x = e[0] - Math.sin(cam.yaw) * c; cam.y = e[1] - Math.sin(cam.pitch) * cam.dist; cam.d = e[2] + Math.cos(cam.yaw) * c; } else { cam.yaw -= dx * k; cam.pitch = clamp(cam.pitch + dy * k * 0.7, mode === 'plan' ? 0.62 : 0.03, mode === 'plan' ? 1.5 : 0.75); } draw();
  };
  const zoom = (k) => { if (move) return; if (mode === 'room') cam.fov = clamp(cam.fov * k, 32, 84); else { const m = mode === 'plan' ? plan(level).dist : outside().dist; cam.dist = clamp(cam.dist * k, m * 0.45, m * 1.25); } draw(); };
  canvas.addEventListener('pointerdown', (e) => { P.set(e.pointerId, [e.clientX, e.clientY]); gone = 0; canvas.setPointerCapture(e.pointerId); });
  canvas.addEventListener('pointermove', (e) => {
    const p = P.get(e.pointerId); if (!p) { canvas.style.cursor = mode === 'room' ? 'grab' : pick(e) ? 'pointer' : 'grab'; return; }
    const dx = e.clientX - p[0], dy = e.clientY - p[1]; P.set(e.pointerId, [e.clientX, e.clientY]); gone += Math.abs(dx) + Math.abs(dy);
    if (P.size === 2) { const [a, b] = [...P.values()], q = Math.hypot(a[0] - b[0], a[1] - b[1]); if (pinch) zoom(pinch / q); pinch = q; } else turn(dx, root.dataset.in === 'yes' ? dy : 0);
  });
  const up = (e) => { const had = P.delete(e.pointerId); pinch = 0; if (had && e.type === 'pointerup' && gone < 7 && !move) { const r = pick(e); if (r) r(); } }; canvas.addEventListener('pointerup', up); canvas.addEventListener('pointercancel', up);
  canvas.addEventListener('wheel', (e) => { if (root.dataset.in !== 'yes') return; e.preventDefault(); zoom(Math.exp(clamp(e.deltaY, -80, 80) * 0.0014)); }, { passive: false });
  const ray = new THREE.Raycaster(), mouse = new THREE.Vector2();
  function pick(e) { // what is under the pointer
    if (move) return null; const b = canvas.getBoundingClientRect(); mouse.set(((e.clientX - b.left) / b.width) * 2 - 1, 1 - ((e.clientY - b.top) / b.height) * 2); ray.setFromCamera(mouse, camera); const o = ray.ray.origin, v = ray.ray.direction, O = house.position;
    if (mode === 'outside') { const q = new THREE.Box3(new THREE.Vector3(O.x - 0.3, 0, O.z - DEPTH - 0.3), new THREE.Vector3(O.x + L.W + 0.3, L.F2 + L.ridge, O.z + 0.3)), hit = ray.ray.intersectBox(q, new THREE.Vector3()); return hit ? () => openLevel(hit.y < L.F1 ? 0 : hit.y < L.F2 ? 1 : 2) : null; }
    const fy = mode === 'plan' ? [0, L.F1, L.F2][level] + 0.4 : L.floorY[active], k = (fy - o.y) / v.y; if (!(k > 0) || k > 60) return null; const x = o.x + v.x * k - O.x, d = O.z - (o.z + v.z * k);
    if (mode === 'plan') { const r = ROOMS.find((q) => q.level === level && x > L.rooms[q.id].x0 && x < L.rooms[q.id].x1 && d > L.rooms[q.id].d0 && d < L.rooms[q.id].d1); return r ? () => openRoom(r.id) : null; }
    const r = L.rooms[active], X = clamp(x, r.x0 + 0.45, r.x1 - 0.45), Y = clamp(d, r.d0 + 0.45, r.d1 - 0.45), e0 = spot(cam); return () => { const dx = X - e0[0], dd = Y - e0[2]; fly({ ...cam, x: cam.x + dx, d: cam.d + dd }, { time: 700 }); };
  }

  // ---- the panel
  const list = $('.h-fields'), ex = $('.h-ext'), need = $('.h-need'), skip = readSkip(new URLSearchParams(location.search).get('skip')); let current = null, drawn = '';
  const el = (n, cls, text) => { const e = document.createElement(n); if (cls) e.className = cls; if (text) e.textContent = text; return e; };
  function set(k, v, f) { S[k] = v; fix(S); if (f.type === 'swatch') { if (f.k === 'handle') dirty = true; else paintAll(); glassy = true; } else dirty = true; if (f.type === 'range' && mode === 'room') recentre(); refresh(); draw(); if (f.k === 'panel' || f.type !== 'swatch') renderer.shadowMap.needsUpdate = true; }
  function recentre() { const before = spot(cam), y = cam.y; dirty = false; rebuild(); lights(); const r = L.rooms[active], nx = clamp(before[0], r.x0 + 0.35, r.x1 - 0.35), nd = clamp(before[2], r.d0 + 0.35, r.d1 - 0.35); cam.x += nx - before[0]; cam.d += nd - before[2]; if (active !== 'living' && active !== 'hall' && active !== 'kitchen') { const e = eye(active), p = spot(e); cam.y += p[1] - spot(cam)[1]; } else cam.y = y; }
  function panel(r) {
    current = r; const p = $('.h-panel'); p.hidden = !r; if (!r) { root.dataset.panel = 'none'; return; }
    root.dataset.panel ||= 'open'; if (root.dataset.panel === 'none') root.dataset.panel = 'open'; $('.h-panel h2').textContent = r.name; $('.h-tag').textContent = r.tag; list.textContent = ''; list.scrollTop = 0; $('.h-step').hidden = r === OUTSIDE;
    for (const f of r.fields) {
      const k = keyOf(r, f), row = el('fieldset', `f-${f.type}`), id = `h-${k.replace('.', '-')}`; row.dataset.key = k;
      if (f.type === 'range') { const lab = el('label'); lab.htmlFor = id; lab.append(el('span', '', f.label), el('output')); const i = el('input'); Object.assign(i, { type: 'range', id, min: f.min, max: f.max, step: f.step }); i.addEventListener('input', () => set(k, +(+i.value).toFixed(2), f)); row.append(lab, i); } else if (f.type === 'toggle') { const lab = el('label'), i = el('input'); Object.assign(i, { type: 'checkbox', id, role: 'switch' }); i.addEventListener('change', () => set(k, i.checked, f)); lab.append(el('span', '', f.label), i); row.append(lab); if (f.note) row.append(el('p', 'h-note', f.note)); } else {
        const leg = el('legend'); leg.append(el('span', '', f.label), el('output')); row.append(leg); const g = el('div', 'opts');
        for (const [v, name, colour] of f.opts) { const lab = el('label'), i = el('input'); Object.assign(i, { type: 'radio', name: id, value: v }); i.addEventListener('change', () => set(k, v, f)); lab.append(i); if (f.type === 'swatch') { const s = el('i'); s.style.background = colour; if (v === 'oak' || v === 'walnut' || v === 'herring') s.dataset.wood = v; if (v === 'none') s.dataset.none = ''; lab.append(s, el('span', 'sr', name)); lab.title = name; } else lab.append(el('span', '', name)); g.append(lab); } row.append(g); }
      list.append(row);
    }
    if (r.id === 'kitchen') list.prepend(ex); if (need) list.prepend(need);
    refresh();
  }
  function refresh() {
    const code = encode(S), url = new URL(location.href); if (code === encode(fix(defaults()))) url.searchParams.delete('design'); else url.searchParams.set('design', code); const left = [...skip].join('.'); if (left) url.searchParams.set('skip', left); else url.searchParams.delete('skip'); history.replaceState(history.state, '', url);
    for (const a of root.querySelectorAll('.h-send')) a.href = `/contact/?design=${code}${left ? `&skip=${left}` : ''}${current ? `&room=${current.id}` : ''}${current?.service ? `&service=${encodeURIComponent(current.service)}` : ''}#quote`;
    if (!current) return; for (const f of current.fields) { const k = keyOf(current, f), row = list.querySelector(`[data-key="${k}"]`), v = S[k], o = row.querySelector('output'); if (o) o.textContent = show(f, v); if (f.type === 'range') { row.querySelector('input').value = v; row.querySelector('input').setAttribute('aria-valuetext', `${v.toFixed(1)} metres`); } else if (f.type === 'toggle') { row.querySelector('input').checked = v; const n = row.querySelector('.h-note'); if (n) n.hidden = !v; } else row.querySelector(`input[value="${v}"]`).checked = true; }
    const q = current === OUTSIDE ? null : roomSize(current.id, S), e = extension(S); $('.h-size').textContent = q ? `${q[0].toFixed(1)} × ${q[1].toFixed(1)} m, ${(q[0] * q[1]).toFixed(1)} m²` : `${S.W.toFixed(1)} m wide`; ex.hidden = !(current.id === 'kitchen' && e > 0.05); ex.textContent = `The kitchen goes ${e.toFixed(1)} m past the back of the original house. An extension needs Building Regs approval, and may need planning permission.`; costs();
  }
  function costs() { // the guide price, and one line for each piece in the room
    if (!need) return; const p = price(current.id, S, skip), ul = $('.h-lines'), sign = p.lines.map((l) => l.key + l.name).join(); $('.h-price output').textContent = p.text; need.querySelector('.h-not').textContent = `Not in this price: ${p.not.map((x) => x[0].toLowerCase() + x.slice(1)).join(', ')}.`;
    if (sign !== drawn) { drawn = sign; ul.textContent = ''; for (const l of p.lines) { const li = el('li'), lab = el('label'), i = el('input'); i.type = 'checkbox'; i.addEventListener('change', () => { if (i.checked) skip.delete(l.key); else skip.add(l.key); refresh(); }); lab.append(i, el('span', '', l.name), el('b')); li.append(lab); ul.append(li); } }
    p.lines.forEach((l, i) => { const li = ul.children[i]; li.querySelector('input').checked = l.on; li.querySelector('b').textContent = l.text; });
  }
  const next = (n) => { const i = ROOMS.indexOf(current); if (i >= 0) openRoom(ROOMS[(i + n + ROOMS.length) % ROOMS.length].id); };
  $('.h-prev').addEventListener('click', () => next(-1)); $('.h-next').addEventListener('click', () => next(1)); $('.h-up').addEventListener('click', () => (current === OUTSIDE ? openLevel(0) : openLevel(level)));
  $('.h-reset').addEventListener('click', () => { const d = defaults(); for (const f of current.fields) S[keyOf(current, f)] = d[keyOf(current, f)]; for (const k of [...skip]) if (k.startsWith(`${current.id}-`)) skip.delete(k); fix(S); paintAll(); if (mode === 'room') recentre(); else dirty = true; refresh(); draw(); });
  $('.h-fold').addEventListener('click', (e) => { const open = root.dataset.panel !== 'open'; root.dataset.panel = open ? 'open' : 'closed'; e.currentTarget.setAttribute('aria-expanded', String(open)); inset(); fly({ ...cam }, { time: 350 }); });
  $('.h-time input').addEventListener('input', (e) => { time = +e.target.value / 100; lights(); draw(); });

  // ---- first picture
  paintAll(); await rest(); rebuild(); await rest(); mark(); panel(null); refresh(); lights(); resize(); new ResizeObserver(resize).observe($('.h-stage'));
  const go = new URLSearchParams(location.search).get('room'); await renderer.compileAsync(scene, camera); await rest(); frame(performance.now()); root.dataset.ready = 'yes';
  if (new URLSearchParams(location.search).get('design')) $('.h-enter .go').textContent = 'Open the saved design';
  if (ROOMS.some((r) => r.id === go)) openRoom(go); else if (go === 'out') openOutside(); else if (!still) { const to = { ...cam }; cam.yaw += 0.22; draw(); setTimeout(() => { if (root.dataset.in === 'no' && !move) fly(to, { time: 4200 }); }, 700); }
  root.house = { turn: (a) => { cam.yaw += a; draw(); }, look: (e, t, f) => { cam = look(e, t, f); off = offNow = [0, 0]; aim(); glassy = true; draw(); }, rooms: () => L, openRoom, openLevel, openOutside, set: (k, v) => { const q = FIELDS.find((x) => x.key === k); set(k, v, q.f); }, time: (v) => { time = v; lights(); draw(); }, state: () => ({ mode, level, active, moving: !!move, cam: { ...cam }, S }), info: () => renderer.info.render };
}
