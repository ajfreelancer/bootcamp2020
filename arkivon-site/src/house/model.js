// Builds the whole house from the visitor's choices. Sizes are in metres.
// x runs left to right, y up, d from the front door (0) to the garden.
import * as THREE from 'three';
import { RoundedBoxGeometry } from 'three/addons/geometries/RoundedBoxGeometry.js';
import { DEPTH as D } from './options.js';

const T = 0.3, t = 0.12, SLAB = 0.3; // outside wall, inside wall, floor build-up
export const GROUPS = ['site', 'street', 'g0', 'c0', 'g1', 'c1', 'g2', 'c2'];
const GRAIN = /wood|oak|walnut|\.isle|\.desk|\.top|door|\.pcol/;
const FACES = [[0, 1], [0, -1], [1, 1], [1, -1], [2, 1], [2, -1]];

class Builder {
  constructor() { this.b = new Map(); this.shapes = new Map(); }
  bucket(g, m) { const k = `${g}|${m}`; let b = this.b.get(k); if (!b) this.b.set(k, b = { g, m, p: [], n: [], u: [], i: [] }); return b; }
  // Box in its own axes, then moved by a matrix if there is one.
  raw(g, m, x0, x1, y0, y1, z0, z1, M, grain) {
    if (x1 - x0 < 1e-4 || y1 - y0 < 1e-4 || z1 - z0 < 1e-4) return;
    const b = this.bucket(g, m), lo = [x0, y0, z0], hi = [x1, y1, z1], woody = GRAIN.test(m), v = new THREE.Vector3(), n = new THREE.Vector3();
    const len = [x1 - x0, y1 - y0, z1 - z0], along = grain ?? len.indexOf(Math.max(...len));
    const ou = woody ? Math.abs(Math.sin(x0 * 91.7 + y0 * 37.3 + z0 * 53.9)) * 3 : 0, flip = M && M.determinant() < 0;
    for (const [ax, sg] of FACES) {
      const o = [0, 1, 2].filter((k) => k !== ax); let [a, c] = ax === 0 ? [2, 1] : ax === 1 ? [0, 2] : [0, 1];
      if (woody) { c = o.includes(along) ? along : o[1]; a = o[0] === c ? o[1] : o[0]; }
      const s = b.p.length / 3, q = [[0, 0], [1, 0], [1, 1], [0, 1]];
      for (const [i, j] of q) {
        const P = [0, 0, 0]; P[ax] = sg > 0 ? hi[ax] : lo[ax]; P[o[0]] = i ? hi[o[0]] : lo[o[0]]; P[o[1]] = j ? hi[o[1]] : lo[o[1]];
        v.set(...P); n.set(0, 0, 0).setComponent(ax, sg); if (M) { v.applyMatrix4(M); n.transformDirection(M); }
        b.p.push(v.x, v.y, v.z); b.n.push(n.x, n.y, n.z); b.u.push(P[a] + ou, P[c] + ou * 1.7);
      }
      const ccw = (ax === 1 ? sg < 0 : sg > 0) !== !!flip;
      b.i.push(...(ccw ? [s, s + 1, s + 2, s, s + 2, s + 3] : [s, s + 2, s + 1, s, s + 3, s + 2]));
    }
  }
  box(g, m, x0, x1, y0, y1, d0, d1, grain) { this.raw(g, m, x0, x1, y0, y1, -d1, -d0, null, grain); }
  // Ready-made shape (rounded box, cylinder, ball) placed with a matrix.
  add(g, m, geo, M) {
    const b = this.bucket(g, m), s = b.p.length / 3, v = new THREE.Vector3(), N = new THREE.Matrix3().getNormalMatrix(M), P = geo.attributes.position, Q = geo.attributes.normal, U = geo.attributes.uv;
    for (let i = 0; i < P.count; i++) {
      v.fromBufferAttribute(P, i).applyMatrix4(M); b.p.push(v.x, v.y, v.z);
      v.fromBufferAttribute(Q, i).applyMatrix3(N).normalize(); b.n.push(v.x, v.y, v.z); b.u.push(U.getX(i), U.getY(i));
    }
    if (geo.index) for (let i = 0; i < geo.index.count; i++) b.i.push(s + geo.index.getX(i)); else for (let i = 0; i < P.count; i++) b.i.push(s + i);
  }
  shape(key, make) { let g = this.shapes.get(key); if (!g) this.shapes.set(key, g = make()); return g; }
  soft(g, m, x0, x1, y0, y1, d0, d1, r = 0.06, tilt = 0) {
    const w = x1 - x0, h = y1 - y0, e = d1 - d0, geo = this.shape(`r${w.toFixed(3)},${h.toFixed(3)},${e.toFixed(3)},${r}`, () => new RoundedBoxGeometry(w, h, e, 3, Math.min(r, w / 2.01, h / 2.01, e / 2.01)));
    this.add(g, m, geo, new THREE.Matrix4().makeRotationFromEuler(new THREE.Euler(tilt, 0, 0)).setPosition((x0 + x1) / 2, (y0 + y1) / 2, -(d0 + d1) / 2));
  }
  cyl(g, m, x, d, y0, y1, r, r2 = r, seg = 20, sx = 1, sd = 1) {
    const h = y1 - y0, geo = this.shape(`c${r},${r2},${h.toFixed(3)},${seg}`, () => new THREE.CylinderGeometry(r2, r, h, seg));
    this.add(g, m, geo, new THREE.Matrix4().makeScale(sx, 1, sd).setPosition(x, (y0 + y1) / 2, -d));
  }
  ball(g, m, x, y, d, r, sy = 1, detail = 14) { this.add(g, m, this.shape(`b${detail}`, () => new THREE.SphereGeometry(1, detail, Math.round(detail * 0.7))), new THREE.Matrix4().makeScale(r, r * sy, r).setPosition(x, y, -d)); }
  tube(g, m, pts, r) { this.add(g, m, new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts.map(([x, y, d]) => new THREE.Vector3(x, y, -d))), 14, r, 7), new THREE.Matrix4()); }
  tri(b, P, n, U) {
    const e1 = P[1].clone().sub(P[0]), e2 = P[2].clone().sub(P[0]), order = e1.cross(e2).dot(n) > 0 ? [0, 1, 2] : [0, 2, 1], s = b.p.length / 3;
    for (const k of order) { b.p.push(P[k].x, P[k].y, P[k].z); b.n.push(n.x, n.y, n.z); b.u.push(...U[k]); } b.i.push(s, s + 1, s + 2);
  }
  // Flat shape drawn in (d, y) and given a thickness along x: gables, stair sides, sloping glass.
  poly(g, m, pts, x0, x1) {
    const b = this.bucket(g, m), c = pts.map((p) => new THREE.Vector2(...p)), V = (x, [d, y]) => new THREE.Vector3(x, y, -d);
    for (const f of THREE.ShapeUtils.triangulateShape(c, [])) for (const [x, s] of [[x0, -1], [x1, 1]]) this.tri(b, f.map((k) => V(x, pts[k])), new THREE.Vector3(s, 0, 0), f.map((k) => [-pts[k][0], pts[k][1]]));
    const area = THREE.ShapeUtils.area(c);
    pts.forEach((a, i) => {
      const e = pts[(i + 1) % pts.length], n = new THREE.Vector3(0, -(e[0] - a[0]), -(e[1] - a[1])).multiplyScalar(area > 0 ? 1 : -1).normalize(), L = Math.hypot(e[0] - a[0], e[1] - a[1]);
      this.tri(b, [V(x0, a), V(x1, a), V(x1, e)], n, [[x0, 0], [x1, 0], [x1, L]]); this.tri(b, [V(x0, a), V(x1, e), V(x0, e)], n, [[x0, 0], [x1, L], [x0, L]]);
    });
  }
  // Sloping board from (d, y) to (d, y). Returns its matrix: x across, y along the slope, z out of it.
  slope(dA, yA, dB, yB) {
    const L = Math.hypot(dB - dA, yB - yA), S = new THREE.Vector3(0, (yB - yA) / L, -(dB - dA) / L), N = new THREE.Vector3(1, 0, 0).cross(S); if (N.y < 0) N.negate();
    return [new THREE.Matrix4().makeBasis(new THREE.Vector3(1, 0, 0), S, N).setPosition(0, yA, -dA), L];
  }
  // Dark soft edge or patch: a flat piece with the shading picture on it.
  shade(g, m, A, Bv, C, E, n) { const b = this.bucket(g, m), U = [[0, 1], [1, 1], [1, 0], [0, 0]], P = [A, Bv, C, E].map((p) => new THREE.Vector3(p[0], p[1], -p[2])), N = new THREE.Vector3(...n); this.tri(b, [P[0], P[1], P[2]], N, [U[0], U[1], U[2]]); this.tri(b, [P[0], P[2], P[3]], N, [U[0], U[2], U[3]]); }
  blob(g, x0, x1, d0, d1, y = 0) { const e = 0.24; this.shade(g, 'blob', [x0 - e, y + 0.006, d0 - e], [x1 + e, y + 0.006, d0 - e], [x1 + e, y + 0.006, d1 + e], [x0 - e, y + 0.006, d1 + e], [0, 1, 0]); }
}

// One side of a room. a = along the wall, y = up, o = out from the wall into the room.
const side = (B, g, r, s) => {
  const at = { l: (a0, a1, o0, o1) => [r.x0 + o0, r.x0 + o1, a0, a1], r: (a0, a1, o0, o1) => [r.x1 - o1, r.x1 - o0, a0, a1], f: (a0, a1, o0, o1) => [a0, a1, r.d0 + o0, r.d0 + o1], b: (a0, a1, o0, o1) => [a0, a1, r.d1 - o1, r.d1 - o0] }[s];
  const lr = s === 'l' || s === 'r';
  return {
    s, g, a0: lr ? r.d0 : r.x0, a1: lr ? r.d1 : r.x1, h: r.h, holes: (r.holes?.[s] || []).slice().sort((p, q) => p.a0 - q.a0),
    box(m, a0, a1, y0, y1, o0, o1, dir) { const [x0, x1, d0, d1] = at(a0, a1, o0, o1); B.box(g, m, x0, x1, y0, y1, d0, d1, dir === 'y' ? 1 : dir === 'a' ? (lr ? 2 : 0) : undefined); },
    pt(a, y, o) { const [x0, , d0] = at(a, a, o, o); return [lr ? x0 : a, y, lr ? a : d0]; },
    n: { l: [1, 0, 0], r: [-1, 0, 0], f: [0, 0, -1], b: [0, 0, 1] }[s],
  };
};
const pieces = (F, y0, y1, fn) => { // the parts of a strip that are not cut by a door or window
  let a = F.a0;
  for (const h of F.holes) { if (h.y0 >= y1 || h.y1 <= y0) continue; if (h.a0 > a) fn(a, h.a0); a = Math.max(a, h.a1); }
  if (F.a1 > a) fn(a, F.a1);
};
function wall(F, m, o0, o1, y0 = 0, y1 = F.h, a0 = F.a0, a1 = F.a1) {
  let a = a0;
  for (const h of F.holes) { F.box(m, a, h.a0, y0, y1, o0, o1); F.box(m, h.a0, h.a1, y0, Math.min(h.y0, y1), o0, o1); F.box(m, h.a0, h.a1, Math.max(h.y1, y0), y1, o0, o1); a = h.a1; }
  F.box(m, a, a1, y0, y1, o0, o1);
}
// Paint, floor, ceiling, skirting, panelling and corner shading for one room.
function shell(B, g, c, id, r, { tile = 0, pan = 'none', pcol = 'trim', skirt = 'trim', floor = true, ceil = true, bare = '' } = {}) {
  const F = {};
  for (const s of 'lrfb') {
    const f = F[s] = side(B, g, r, s);
    wall(f, `${id}.wall`, 0, 0.006); if (tile) wall({ ...f, h: tile }, `${id}.tile`, 0.006, 0.02, 0, tile);
    if (tile && tile < r.h - 0.1) pieces(f, tile, tile + 0.03, (a, e) => f.box('brass', a, e, tile, tile + 0.018, 0, 0.026));
    const ph = bare === s ? 0 : pan === 'half' ? 1.02 : pan === 'full' ? r.h - 0.02 : 0, sk = tile ? 0 : 0.15;
    if (sk) pieces(f, 0, sk, (a, e) => { f.box(ph ? pcol : skirt, a, e, 0, sk - 0.02, 0, 0.022, 'a'); f.box(ph ? pcol : skirt, a, e, sk - 0.02, sk, 0, 0.014, 'a'); });
    if (ph) panels(f, pcol, ph, sk);
    f.box(skirt, f.a0, f.a1, r.h - 0.07, r.h, 0, 0.05, 'a'); // coving
    pieces(f, 0.02, 0.3, (a, e) => { B.shade(g, 'edge', f.pt(a, 0.004, 0.026), f.pt(e, 0.004, 0.026), f.pt(e, 0.42, 0.026), f.pt(a, 0.42, 0.026), f.n); });
    B.shade(g, 'edge', f.pt(f.a0, 0.005, 0), f.pt(f.a1, 0.005, 0), f.pt(f.a1, 0.005, 0.55), f.pt(f.a0, 0.005, 0.55), [0, 1, 0]);
    B.shade(g, 'edge', f.pt(f.a0, r.h - 0.072, 0.012), f.pt(f.a1, r.h - 0.072, 0.012), f.pt(f.a1, r.h - 0.45, 0.012), f.pt(f.a0, r.h - 0.45, 0.012), f.n);
    B.shade(c, 'edge', f.pt(f.a0, r.h - 0.004, 0), f.pt(f.a1, r.h - 0.004, 0), f.pt(f.a1, r.h - 0.004, 0.6), f.pt(f.a0, r.h - 0.004, 0.6), [0, -1, 0]);
  }
  if (floor) B.box(g, `${id}.floor`, r.x0, r.x1, -0.02, 0, r.d0, r.d1);
  if (ceil) B.box(c, 'ceil', r.x0, r.x1, r.h, r.h + 0.02, r.d0, r.d1);
  return F;
}
function panels(F, m, ph, sk) { // framed panels between the openings
  const rail = 0.075, o = 0.02;
  const cut = (y0, y1) => pieces(F, y0 + 0.01, y1 - 0.01, (a, e) => F.box(m, a, e, y0, y1, 0.006, o, 'a'));
  const dado = 0.98, tall = ph > 1.2;
  pieces(F, 0.2, dado, (a, e) => F.box(m, a, e, sk, Math.min(ph, dado), 0.004, 0.009));
  if (tall) wallPart(F, m, dado, ph);
  cut(sk, sk + rail); cut(dado - rail, dado); pieces(F, dado, dado + 0.04, (a, e) => F.box(m, a, e, dado, dado + 0.035, 0.004, 0.036, 'a'));
  if (tall) cut(ph - rail, ph);
  const posts = (y0, y1) => pieces(F, y0, y1, (a, e) => { const n = Math.max(1, Math.round((e - a) / 0.62)), w = (e - a - rail) / n; for (let i = 0; i <= n; i++) F.box(m, a + i * w, a + i * w + rail, y0, y1, 0.006, o, 'y'); });
  posts(sk + rail, dado - rail); if (tall) posts(dado + 0.035, ph - rail);
}
function wallPart(F, m, y0, y1) { let a = F.a0; for (const h of F.holes) { F.box(m, a, h.a0, y0, y1, 0.004, 0.009); F.box(m, h.a0, h.a1, Math.max(h.y1, y0), y1, 0.004, 0.009); a = h.a1; } F.box(m, a, F.a1, y0, y1, 0.004, 0.009); }

// One cupboard door or drawer front. o = the face it sits on.
function front(F, m, a0, a1, y0, y1, o, style = 'shaker', handle = 'none', at = 'r') {
  const g = 0.002, A = a0 + g, E = a1 - g, L = y0 + g, H = y1 - g, w = E - A, h = H - L, r = Math.min(0.07, w * 0.22, h * 0.3), d = h < w * 0.9 ? 'a' : 'y';
  if (style === 'shaker') {
    F.box(m, A, E, L, H, o, o + 0.011, d); F.box(m, A, A + r, L, H, o, o + 0.021, 'y'); F.box(m, E - r, E, L, H, o, o + 0.021, 'y'); F.box(m, A + r, E - r, L, L + r, o, o + 0.021, 'a'); F.box(m, A + r, E - r, H - r, H, o, o + 0.021, 'a');
  } else if (style === 'fluted') {
    F.box(m, A, E, L, H, o, o + 0.01, 'y'); const n = Math.max(3, Math.round(w / 0.034)), p = w / n; for (let i = 0; i < n; i++) F.box(m, A + i * p + 0.005, A + (i + 1) * p - 0.005, L, H, o + 0.01, o + 0.023, 'y');
  } else F.box(m, A, E, L, H, o, o + 0.021, d);
  if (handle === 'none') return;
  const hm = handle, z = o + 0.021;
  if (at === 'top') { const c = (A + E) / 2, l = Math.min(0.16, w * 0.3); F.box(hm, c - l / 2, c + l / 2, H - 0.05, H - 0.04, z + 0.018, z + 0.029); for (const s of [-1, 1]) F.box(hm, c + s * l * 0.42 - 0.005, c + s * l * 0.42 + 0.005, H - 0.05, H - 0.04, z, z + 0.02); } else {
    const c = at === 'r' ? E - 0.04 : A + 0.04, l = Math.min(0.24, h * 0.3), mid = h > 1.6 ? L + 1.0 : h > 1 ? L + h / 2 : at.length && y0 > 1.2 ? L + 0.06 + l / 2 : H - 0.06 - l / 2;
    F.box(hm, c - 0.005, c + 0.005, mid - l / 2, mid + l / 2, z + 0.018, z + 0.029); for (const s of [-1, 1]) F.box(hm, c - 0.005, c + 0.005, mid + s * l * 0.42 - 0.005, mid + s * l * 0.42 + 0.005, z, z + 0.02);
  }
}
const doors = (F, m, a0, a1, y0, y1, o, want, style, handle) => { const n = Math.max(1, Math.round((a1 - a0) / want)), w = (a1 - a0) / n; for (let i = 0; i < n; i++) front(F, m, a0 + i * w, a0 + (i + 1) * w, y0, y1, o, style, handle, n === 1 || i % 2 === 0 ? 'r' : 'l'); };
const drawers = (F, m, a0, a1, y0, y1, o, n, style, handle) => { const h = (y1 - y0) / n; for (let i = 0; i < n; i++) front(F, m, a0, a1, y0 + i * h, y0 + (i + 1) * h, o, style, handle, 'top'); };

const BOOKS = ['book1', 'book2', 'book3', 'linen', 'dark'];
function books(F, a0, a1, y, o0, o1, seed) { let a = a0, i = 0; while (a < a1 - 0.03) { const k = Math.abs(Math.sin(seed * 12.9 + i * 78.2)), w = 0.022 + k * 0.026, h = 0.18 + ((k * 7) % 1) * 0.1; F.box(BOOKS[Math.floor(k * 97) % 5], a, Math.min(a1, a + w - 0.002), y, y + h, o0, o1 - ((k * 13) % 1) * 0.04); a += w; i++; } }
function dress(B, F, a0, a1, y, o, seed) { // a few things on a shelf
  const k = [0, 2, 1, 0, 4, 2, 3, 0, 1, 2][Math.floor(Math.abs(Math.sin(seed * 9.1) * 1000) % 10)], w = a1 - a0, [x, , d] = F.pt((a0 + a1) / 2, y, o / 2 + 0.02);
  if (k === 0) books(F, a0 + 0.04, a0 + w * 0.62, y, 0.05, o - 0.04, seed); else if (k === 1) { B.cyl(F.g, 'ceramic', x, d, y, y + 0.2, 0.05, 0.03); B.ball(F.g, 'ceramic', x, y + 0.1, d, 0.075, 1); }
  else if (k === 2) { books(F, a0 + w * 0.42, a1 - 0.04, y, 0.05, o - 0.04, seed); B.cyl(F.g, 'brass', F.pt(a0 + 0.12, y, o / 2)[0], F.pt(a0 + 0.12, y, o / 2)[2], y, y + 0.12, 0.045); } else if (k === 4) { F.box('oak', a0 + 0.06, a0 + w * 0.62, y, y + 0.13, 0.05, o - 0.05); F.box('linen', a0 + 0.09, a0 + w * 0.55, y + 0.13, y + 0.17, 0.07, o - 0.07); } else { B.cyl(F.g, 'dark', x, d, y, y + 0.1, 0.07, 0.09); B.ball(F.g, 'leaf', x, y + 0.2, d, 0.12, 0.9, 8); }
}
function shelves(B, F, m, a0, a1, y0, y1, depth, n, seed, light = true) {
  const h = (y1 - y0) / n; F.box(m, a0, a1, y0, y1, 0.01, 0.025, 'y');
  for (const a of [a0, a1 - 0.025]) F.box(m, a, a + 0.025, y0, y1, 0, depth, 'y');
  for (let i = 0; i <= n; i++) { const y = Math.min(y1 - 0.028, y0 + i * h); F.box(m, a0, a1, y, y + 0.028, 0.01, depth, 'a'); if (light && i) F.box('strip', a0 + 0.04, a1 - 0.04, y - 0.007, y, 0.05, 0.065); if (i < n) dress(B, F, a0 + 0.03, a1 - 0.03, y + 0.028, depth, seed + i * 3.3 + a0); }
}
// Windows, inside and out. The glass sits in the thickness of the outside wall.
function win(F, w, { bars = 1, sash = true, shutters = false, sill = 'stone', trim = true, thick = T, lining = true } = {}) {
  const m = 'frames', { a0, a1, y0, y1 } = w, o = -thick * 0.55, f = 0.055;
  F.box(m, a0, a0 + f, y0, y1, o - 0.04, o + 0.04); F.box(m, a1 - f, a1, y0, y1, o - 0.04, o + 0.04); F.box(m, a0, a1, y0, y0 + f, o - 0.04, o + 0.04); F.box(m, a0, a1, y1 - f, y1, o - 0.04, o + 0.04);
  if (sash) F.box(m, a0, a1, (y0 + y1) / 2 - 0.025, (y0 + y1) / 2 + 0.025, o - 0.03, o + 0.045);
  for (let i = 1; i <= bars; i++) { const c = a0 + ((a1 - a0) * i) / (bars + 1); F.box(m, c - 0.014, c + 0.014, y0, y1, o - 0.02, o + 0.02); }
  F.box('glass', a0 + f, a1 - f, y0 + f, y1 - f, o - 0.004, o + 0.004); if (lining) line(F, w, thick, y0 > 0.02);
  if (sill) { F.box('stone', a0 - 0.1, a1 + 0.1, y0 - 0.09, y0, -thick - 0.07, -thick + 0.08); F.box('stone', a0 - 0.12, a1 + 0.12, y1, y1 + 0.2, -thick - 0.02, -thick + 0.05); }
  if (trim) { F.box('trim', a0 - 0.08, a1 + 0.08, y0 - 0.035, y0, -thick * 0.4, 0.06, 'a'); for (const a of [a0 - 0.07, a1]) F.box('trim', a, a + 0.07, y0, y1 + 0.07, 0, 0.022, 'y'); F.box('trim', a0, a1, y1, y1 + 0.07, 0, 0.022, 'a'); }
  if (shutters) {
    const n = 2, W = (a1 - a0) / n, z0 = -0.05, z1 = -0.02;
    for (let i = 0; i < n; i++) { const p = a0 + i * W + 0.004, q = p + W - 0.008; for (const [u, v, y, h] of [[p, p + 0.045, y0, y1], [q - 0.045, q, y0, y1], [p, q, y0, y0 + 0.08], [p, q, y1 - 0.08, y1], [p, q, (y0 + y1) / 2 - 0.035, (y0 + y1) / 2 + 0.035]]) F.box('trim', u, v, y, h, z0, z1); for (let y = y0 + 0.1; y < y1 - 0.1; y += 0.075) if (Math.abs(y - (y0 + y1) / 2) > 0.06) F.box('trim', p + 0.045, q - 0.045, y, y + 0.011, z0 - 0.018, z1 + 0.018); }
  }
}
const line = (F, w, thick, base) => { const p = -thick * 0.55 + 0.03; for (const [a, b] of [[w.a0, w.a0 + 0.012], [w.a1 - 0.012, w.a1]]) F.box('trim', a, b, w.y0, w.y1, p, 0.002, 'y'); F.box('trim', w.a0, w.a1, w.y1 - 0.012, w.y1, p, 0.002, 'a'); if (base) F.box('trim', w.a0, w.a1, w.y0, w.y0 + 0.012, p, 0.002, 'a'); };
function doorway(F, w, { leaf = 'trim', hinge = 1, open = true } = {}) { // lining, architrave and an open door
  for (const a of [w.a0 - 0.07, w.a1]) F.box('trim', a, a + 0.07, 0, w.y1 + 0.07, 0, 0.024, 'y'); F.box('trim', w.a0, w.a1, w.y1, w.y1 + 0.07, 0, 0.024, 'a');
  for (const a of [w.a0, w.a1 - 0.025]) F.box('trim', a, a + 0.025, 0, w.y1, -t - 0.001, 0.001, 'y'); F.box('trim', w.a0, w.a1, w.y1 - 0.025, w.y1, -t - 0.001, 0.001, 'a');
  if (!open) return;
  const W = w.a1 - w.a0 - 0.06, a = hinge > 0 ? w.a1 - 0.065 : w.a0 + 0.03; F.box(leaf, a, a + 0.035, 0.01, w.y1 - 0.03, 0.03, 0.03 + W, 'y');
  for (const [y0, y1] of [[0.12, 0.86], [1.0, w.y1 - 0.15]]) for (const [o0, o1] of [[0.13, 0.03 + W - 0.1]]) { F.box(leaf, a - 0.006, a, y0, y1, o0, o1, 'y'); F.box(leaf, a + 0.035, a + 0.041, y0, y1, o0, o1, 'y'); }
  F.box('brass', a - 0.045, a + 0.08, 0.98, 1.0, W - 0.04, W - 0.02);
}

function stairs(B, g, x0, x1, d0, rise, s, { under = false } = {}) {
  const n = Math.ceil(rise / 0.193), r = rise / n, go = 0.225, end = d0 + (n - 1) * go, slope = r / go, W = 'hall.wood', st = 'hall.pcol';
  for (let i = 0; i < n; i++) { const d = d0 + i * go; B.box(g, 'trim', x0 + 0.03, x1, i * r, (i + 1) * r - 0.03, d, d + 0.02); if (i < n - 1) { B.box(g, W, x0 - 0.02, x1, (i + 1) * r - 0.034, (i + 1) * r, d - 0.025, d + go + 0.02, 0); } }
  const top = (d) => (d - d0) * slope + r; // line of the nosings
  if (under) B.poly(g, st, [[d0, 0], [d0, r * 0.9], [end, top(end) - 0.05], [end, 0]], x0 + 0.012, x0 + 0.03);
  else B.poly(g, 'trim', [[d0, 0], [d0, r * 0.9], [end, top(end) - 0.05], [end + 0.05, rise], [end + 0.05, rise - 0.3], [d0 + 0.32, 0]], x0 + 0.012, x0 + 0.03);
  if (!under) B.poly(g, 'trim', [[d0 + 0.32, 0], [end + 0.05, rise - 0.3], [end + 0.05, rise - 0.28], [d0 + 0.3, 0]], x0 + 0.02, x1);
  if (under && s['hall.drawers']) { // pull-out fronts that follow the slope
    const F = side(B, g, { x0: 0, x1: x0 + 0.03 - 0.018, d0: 0, d1: 9, h: 3 }, 'r'), cols = 4, a = d0 + 0.75, w = (end - 0.02 - a) / cols;
    const L = { ...F, box: (m, a0, a1, y0, y1, o0, o1, dir) => B.box(g, m, x0 + 0.012 - o1, x0 + 0.012 - o0, y0, y1, a0, a1, dir === 'y' ? 1 : 2) };
    for (let i = 0; i < cols; i++) { const p = a + i * w, h = top(p) - 0.3; if (h > 0.7) { front(L, st, p, p + w, 0.06, h * 0.45, 0, 'shaker', 'brass', 'top'); front(L, st, p, p + w, h * 0.45, h, 0, 'shaker', 'brass', 'top'); } else front(L, st, p, p + w, 0.06, h, 0, 'shaker', 'brass', 'top'); }
  }
  const x = x0 + 0.02, rail = 0.9, post = (d, y, h) => { B.box(g, 'trim', x - 0.045, x + 0.045, y, y + h, d - 0.045, d + 0.045); B.box(g, W, x - 0.055, x + 0.055, y + h, y + h + 0.03, d - 0.055, d + 0.055); };
  const lim = end - 0.05; post(d0 + 0.02, 0, 1.22);
  const [M, L] = B.slope(d0 + 0.02, top(d0 + 0.02) + rail, lim, top(lim) + rail); B.raw(g, W, x - 0.032, x + 0.032, 0, L, -0.025, 0.025, M, 1);
  if (s['hall.bal'] === 'glass') B.poly(g, 'glass', [[d0 + 0.1, top(d0 + 0.1) + 0.04], [d0 + 0.1, top(d0 + 0.1) + rail - 0.06], [lim, top(lim) + rail - 0.06], [lim, top(lim) + 0.04]], x - 0.006, x + 0.006);
  else { const slat = s['hall.bal'] === 'oak', k = slat ? 3 : 2, w = slat ? 0.018 : 0.016; for (let i = 0; i < n - 1; i++) for (let j = 0; j < k; j++) { const d = d0 + (i + (j + 0.5) / k) * go; if (d > d0 + 0.09 && d < lim) B.box(g, slat ? 'oak' : 'trim', x - w, x + w, (i + 1) * r, top(d) + rail - 0.02, d - w, d + w); } }
  return { end, n, r };
}
function guard(B, g, s, x0, x1, d0, d1) { // balustrade round the stair opening
  const W = 'hall.wood', lr = d1 - d0 > x1 - x0, L = lr ? d1 - d0 : x1 - x0, at = (a, b, y0, y1, m, w) => (lr ? B.box(g, m, x0 - w, x0 + w, y0, y1, d0 + a, d0 + b) : B.box(g, m, x0 + a, x0 + b, y0, y1, d0 - w, d0 + w));
  at(0, L, 0.9, 0.95, W, 0.032); at(0, L, 0, 0.06, 'trim', 0.03); for (const a of [0, L]) { at(a - 0.045, a + 0.045, 0, 1.0, 'trim', 0.045); at(a - 0.055, a + 0.055, 1.0, 1.03, W, 0.055); }
  if (s['hall.bal'] === 'glass') at(0.06, L - 0.06, 0.08, 0.87, 'glass', 0.006); else { const oak = s['hall.bal'] === 'oak', p = oak ? 0.075 : 0.11, w = oak ? 0.018 : 0.016; for (let a = p; a < L - 0.05; a += p) at(a - w, a + w, 0.06, 0.9, oak ? 'oak' : 'trim', w); }
}
const lamp = (B, g, x, d, y, r = 0.1, drop = 0.9, h = 0) => { B.cyl(g, 'cord', x, d, y + r * 0.6, h || y + drop, 0.006, 0.006, 6); B.ball(g, 'bulb', x, y, d, r * 0.62, 1, 24); B.cyl(g, 'cap', x, d, y + r * 0.35, y + r * 0.95, r * 0.5, r * 0.28); };
function sofa(B, g, x0, x1, d0, d1, back) { // back: which side the back is on
  const m = 'sofa', h = 0.42; B.blob(g, x0, x1, d0, d1); B.soft(g, m, x0, x1, 0.1, h - 0.08, d0, d1, 0.05);
  if (back === 'r') { const a = 0.22, n = Math.round((d1 - d0 - 0.4) / 0.85), w = (d1 - d0 - 0.4) / n; B.soft(g, m, x1 - a, x1, 0.12, 0.84, d0, d1, 0.08); for (const e of [d0, d1 - 0.2]) B.soft(g, m, x0, x1, 0.12, 0.62, e, e + 0.2, 0.08); for (let i = 0; i < n; i++) { const p = d0 + 0.2 + i * w; B.soft(g, m, x0 + 0.02, x1 - a, h - 0.1, h + 0.07, p + 0.01, p + w - 0.01, 0.06); B.soft(g, m, x1 - a - 0.17, x1 - a + 0.02, h + 0.05, 0.88, p + 0.02, p + w - 0.02, 0.08); } for (const [p, c] of [[d0 + 0.45, 'cush1'], [d1 - 0.5, 'cush2'], [d1 - 0.85, 'linen']]) B.soft(g, c, x1 - a - 0.3, x1 - a - 0.14, h + 0.08, h + 0.46, p - 0.2, p + 0.2, 0.07); }
  for (const x of [x0 + 0.08, x1 - 0.08]) for (const d of [d0 + 0.08, d1 - 0.08]) B.cyl(g, 'oak', x, d, 0, 0.12, 0.02);
}
function chair(B, g, x, d, face, m = 'linen') { // face: +1 looks towards larger x, -1 the other way
  const w = 0.23; for (const i of [-1, 1]) for (const j of [-1, 1]) B.cyl(g, 'oak', x + i * w * 0.85, d + j * w * 0.85, 0, 0.45, 0.013, 0.017, 8);
  B.soft(g, m, x - w, x + w, 0.43, 0.5, d - w, d + w, 0.03); B.soft(g, m, face > 0 ? x - w - 0.02 : x + w - 0.04, face > 0 ? x - w + 0.04 : x + w + 0.02, 0.5, 0.86, d - w, d + w, 0.03);
}
const plant = (B, g, x, d, s = 1) => { B.blob(g, x - 0.15 * s, x + 0.15 * s, d - 0.15 * s, d + 0.15 * s); B.cyl(g, 'ceramic', x, d, 0, 0.34 * s, 0.13 * s, 0.17 * s); for (let i = 0; i < 9; i++) { const a = i * 2.4, r = (0.08 + (i % 3) * 0.09) * s, y = (0.62 + i * 0.085) * s; B.tube(g, 'stem', [[x, 0.3 * s, d], [x + Math.cos(a) * r * 0.4, y * 0.8, d + Math.sin(a) * r * 0.4], [x + Math.cos(a) * r, y, d + Math.sin(a) * r]], 0.008 * s); B.ball(g, 'leaf', x + Math.cos(a) * r, y, d + Math.sin(a) * r, 0.13 * s, 0.5, 8); } };

export function layout(s) { // where every room is
  const W = s.W, F1 = s.hG + SLAB, F2 = F1 + s.h1 + SLAB, KD = s.livL + t + s.kitL, X1 = W - 2.2 - t, B1 = s.bedL, R = { W, D, F1, F2, KD, X1, ext: Math.max(0, KD - D), ridge: 3.55 };
  R.rooms = {
    living: { x0: 0, x1: s.livW, d0: 0, d1: s.livL, h: s.hG }, hall: { x0: s.livW + t, x1: W, d0: 0, d1: s.livL, h: s.hG }, kitchen: { x0: 0, x1: W, d0: s.livL + t, d1: KD, h: s.hG },
    bed: { x0: 0, x1: X1, d0: 0, d1: B1, h: s.h1 }, land: { x0: X1 + t, x1: W, d0: 0, d1: B1, h: s.h1 }, dress: { x0: 0, x1: s.dresW, d0: B1 + t, d1: D, h: s.h1 }, bath: { x0: s.dresW + t, x1: W, d0: B1 + t, d1: D, h: s.h1 },
    loft: { x0: 0, x1: W, d0: 1.25, d1: D - 0.9, h: s.hL },
  };
  R.floorY = { living: 0, hall: 0, kitchen: 0, bed: F1, land: F1, dress: F1, bath: F1, loft: F2 };
  return R;
}

export function build(s) {
  const B = new Builder(), L = layout(s), { W, KD, X1, ext, ridge } = L, R = L.rooms, w2 = (r, s1, list) => { (r.holes ||= {})[s1] = list; };
  const hall = R.hall, liv = R.living, kit = R.kitchen, bed = R.bed, land = R.land, dre = R.dress, bath = R.bath, loft = R.loft;
  // ---- openings: each one is listed on both sides of its wall
  const lw = liv.x1 / 2, livWin = [lw - 0.62, lw + 0.62].map((c) => ({ a0: c - 0.48, a1: c + 0.48, y0: 0.6, y1: Math.min(2.25, s.hG - 0.2) }));
  const door = { a0: hall.x0 + 0.16, a1: hall.x0 + 1.12, y0: 0, y1: 2.12 }, dLH = { a0: liv.d1 - 1.05, a1: liv.d1 - 0.22, y0: 0, y1: 2.05 };
  const dHK = { a0: hall.x0 + 0.14, a1: hall.x0 + 0.98, y0: 0, y1: 2.05 }, gap = s.openG ? [{ a0: 0.45, a1: liv.x1 - 0.25, y0: 0, y1: s.hG - 0.22 }] : [];
  const gw = Math.min(4.4, W - 2.2), bi = { a0: W / 2 - gw / 2 + 0.3, a1: W / 2 + gw / 2 + 0.3, y0: 0, y1: Math.min(2.25, s.hG - 0.12) };
  w2(liv, 'f', livWin); w2(liv, 'r', [dLH]); w2(liv, 'b', gap); w2(hall, 'f', [door]); w2(hall, 'l', [dLH]); w2(hall, 'b', [dHK]); w2(kit, 'f', [...gap, dHK]); w2(kit, 'b', [bi]);
  const bw = bed.x1 / 2, bedWin = [bw - 1.0, bw + 1.0].map((c) => ({ a0: c - 0.48, a1: c + 0.48, y0: 0.7, y1: Math.min(2.2, s.h1 - 0.2) })), landWin = { a0: (land.x0 + W) / 2 - 0.4, a1: (land.x0 + W) / 2 + 0.4, y0: 0.7, y1: Math.min(2.2, s.h1 - 0.2) };
  const dBL = { a0: bed.d1 - 0.98, a1: bed.d1 - 0.18, y0: 0, y1: 2.03 }, dBD = s.open1 ? { a0: 0.3, a1: Math.min(dre.x1, X1) - 0.75, y0: 0, y1: s.h1 - 0.2 } : { a0: dre.x1 / 2 - 0.42, a1: dre.x1 / 2 + 0.42, y0: 0, y1: 2.03 };
  const dLB = { a0: land.x0 + 0.12, a1: land.x0 + 0.9, y0: 0, y1: 2.03 }, dw = { a0: dre.x1 / 2 - 0.55, a1: dre.x1 / 2 + 0.55, y0: 0.85, y1: Math.min(2.15, s.h1 - 0.2) }, baw = { a0: (bath.x0 + W) / 2 - 0.55, a1: (bath.x0 + W) / 2 + 0.55, y0: 1.05, y1: Math.min(2.15, s.h1 - 0.2) };
  w2(bed, 'f', bedWin); w2(land, 'f', [landWin]); w2(bed, 'r', [dBL]); w2(land, 'l', [dBL]); w2(bed, 'b', [dBD]); w2(dre, 'f', [dBD]); w2(land, 'b', [dLB]); w2(bath, 'f', [dLB]); w2(dre, 'b', [dw]); w2(bath, 'b', [baw]);

  // ---- structure
  const core = (g, r, sd, o0, o1, m = 'core', a0, a1, y0 = 0, y1 = r.h) => wall(side(B, g, r, sd), m, o0, o1, y0, y1, a0, a1);
  const G = { x0: 0, x1: W, d0: 0, d1: Math.max(D, KD), h: s.hG, holes: { f: [...livWin, door], b: [bi] } }, U = { x0: 0, x1: W, d0: 0, d1: D, h: s.h1, holes: { f: [...bedWin, landWin], b: [dw, baw] } };
  for (const [g, r, y1] of [['g0', G, s.hG], ['g1', U, s.h1]]) {
    core(g, r, 'l', -T, 0, 'brick', r.d0 - T, r.d1 + T, 0, y1); core(g, r, 'r', -T, 0, 'brick', r.d0 - T, r.d1 + T, 0, y1); core(g, r, 'f', -T, 0, 'brick', undefined, undefined, 0, y1); core(g, r, 'b', -T, 0, 'brick', undefined, undefined, 0, y1);
  }
  core('g0', liv, 'r', -t, 0, 'core', liv.d0, liv.d1); core('g0', { ...kit, holes: { f: [...gap, dHK] } }, 'f', -t, 0, 'core', 0, W);
  core('g1', bed, 'r', -t, 0, 'core', 0, bed.d1); core('g1', { x0: 0, x1: W, d0: bed.d1 + t, d1: D, h: s.h1, holes: { f: [dBD, dLB] } }, 'f', -t, 0, 'core', 0, W); core('g1', { ...dre, holes: {} }, 'r', -t, 0, 'core', dre.d0, D);
  // floors, with a hole for each staircase
  const sx = W - 0.92, riseG = s.hG + SLAB, rise1 = s.h1 + SLAB, st0 = 1.1, stEnd = (r) => st0 + (Math.ceil(r / 0.193) - 1) * 0.225;
  const slab = (g, y0, y1, hole, dmax, m) => { B.box(g, m, -T, sx - 0.03, y0, y1, -T, dmax + T); B.box(g, m, sx - 0.03, W + T, y0, y1, -T, hole[0]); B.box(g, m, sx - 0.03, W + T, y0, y1, hole[1], dmax + T); B.box(g, m, W, W + T, y0, y1, hole[0], hole[1]); };
  B.box('g0', 'core', -T, W + T, -0.3, -0.02, -T, G.d1 + T);
  slab('c0', s.hG + 0.02, s.hG + SLAB - 0.02, [st0 + 0.55, stEnd(riseG)], D, 'core'); slab('c1', s.h1 + 0.02, s.h1 + SLAB - 0.02, [st0 + 0.75, stEnd(rise1)], D, 'core');
  B.box('c0', 'band', -T - 0.02, W + T + 0.02, s.hG + 0.02, s.hG + 0.17, -T - 0.03, -T); B.box('c0', 'brick', -T, W + T, s.hG + 0.17, s.hG + SLAB, -T - 0.004, -T); B.box('c0', 'brick', -T - 0.004, -T, s.hG, s.hG + SLAB, -T, D + T); B.box('c0', 'brick', W + T, W + T + 0.004, s.hG, s.hG + SLAB, -T, D + T); if (ext < 0.3) B.box('c0', 'brick', -T, W + T, s.hG, s.hG + SLAB, D + T, D + T + 0.004);
  B.box('c1', 'band', -T - 0.06, W + T + 0.06, s.h1, s.h1 + 0.16, -T - 0.08, -T); B.box('c1', 'band', -T - 0.1, W + T + 0.1, s.h1 + 0.16, s.h1 + SLAB, -T - 0.14, -T);
  B.box('c1', 'brick', -T - 0.004, -T, s.h1, s.h1 + SLAB, -T, D + T); B.box('c1', 'brick', W + T, W + T + 0.004, s.h1, s.h1 + SLAB, -T, D + T); B.box('c1', 'brick', -T, W + T, s.h1, s.h1 + SLAB, D + T, D + T + 0.004);
  if (ext > 0.05) { // flat roof with a rooflight over the new part
    const y = s.hG + 0.02, e = KD + T, big = ext > 1, h0 = D + T + 0.35, h1 = Math.max(h0, e - 0.75), a = W * 0.3, b = W * 0.72;
    if (big) { B.box('c0', 'lead', -T, W + T, y, y + 0.26, D, h0); B.box('c0', 'lead', -T, a, y, y + 0.26, h0, h1); B.box('c0', 'lead', b, W + T, y, y + 0.26, h0, h1); B.box('c0', 'lead', -T, W + T, y, y + 0.26, h1, e); B.box('c0', 'glass', a, b, y + 0.27, y + 0.29, h0, h1); for (const [p, q, u, v] of [[a - 0.06, a, h0 - 0.06, h1 + 0.06], [b, b + 0.06, h0 - 0.06, h1 + 0.06], [a, b, h0 - 0.06, h0], [a, b, h1, h1 + 0.06]]) B.box('c0', 'frames', p, q, y + 0.2, y + 0.34, u, v); } else B.box('c0', 'lead', -T, W + T, y, y + 0.26, D, e);
    B.box('c0', 'band', -T - 0.04, W + T + 0.04, y + 0.2, y + 0.33, e, e + 0.05); for (const x of [-T - 0.04, W + T]) B.box('c0', 'band', x, x + 0.04, y + 0.2, y + 0.33, D + T, e + 0.05);
    kit.sky = big ? [a, b, h0, h1] : null;
  }

  // ---- ground floor
  {
    const F = shell(B, 'g0', 'c0', 'living', liv, { pan: s['living.panel'], pcol: 'trim', bare: 'l' }), m = 'living.wood', st = s['living.style'], C = F.l, c = liv.d1 / 2, h = s.hG;
    for (const w of livWin) win(F.f, w, { shutters: s['living.shutters'] }); doorway(F.r, dLH, { hinge: -1 });
    if (s['living.unit'] === 'media') {
      const a0 = 0.12, a1 = liv.d1 - 0.12, d = 0.42; C.box(m, a0, a1, 0, h - 0.06, 0.01, 0.1, 'y'); const n = Math.round((a1 - a0) / 0.055), p = (a1 - a0) / n;
      for (let i = 0; i < n; i++) { const a = a0 + i * p; if (a > c - 1.0 && a < c + 0.95) { C.box('oak', a + 0.009, a + p - 0.009, 1.75, h - 0.06, 0.1, 0.13, 'y'); continue; } C.box('oak', a + 0.009, a + p - 0.009, 0.5, h - 0.06, 0.1, 0.13, 'y'); }
      C.box(m, a0, a1, 0.08, 0.48, 0.01, d - 0.02); C.box('oak', a0 - 0.01, a1 + 0.01, 0.48, 0.52, 0.01, d + 0.01, 'a'); C.box('dark', a0, a1, 0, 0.08, 0.01, d - 0.08); doors(C, m, a0, a1, 0.09, 0.475, d - 0.02, 0.8, st, 'none');
      C.box('screen', c - 0.86, c + 0.86, 0.68, 1.66, 0.12, 0.16); C.box('strip', c - 1.0, c + 0.95, 1.735, 1.75, 0.1, 0.125);
      for (const [q, i] of [[a0 + 0.12, 1], [a1 - 0.72, 2]]) { C.box(m, q, q + 0.6, 0.52, h - 0.35, 0.1, 0.16, 'y'); shelves(B, C, 'oak', q, q + 0.6, 0.55, h - 0.4, 0.3, 4, i * 2.7); }
    } else {
      const bw1 = 1.5, pr = 0.36, l0 = c - bw1 / 2, l1 = c + bw1 / 2, dd = 0.36; // chimney breast with a fitted unit each side
      C.box('living.wall', l0, l1, 0, h, 0, pr); C.box('trim', l0, l1, 0, 0.15, pr, pr + 0.02); C.box('trim', l0, l1, h - 0.07, h, pr, pr + 0.05);
      C.box('stone', c - 0.6, c + 0.6, 0, 1.08, pr, pr + 0.05); C.box('stone', c - 0.7, c + 0.7, 1.08, 1.13, pr, pr + 0.16); C.box('dark', c - 0.4, c + 0.4, 0, 0.82, pr + 0.05, pr + 0.052); C.box('dark', c - 0.6, c + 0.6, 0, 0.03, pr, pr + 0.4);
      C.box('black', c - 0.27, c + 0.27, 0.06, 0.62, pr + 0.06, pr + 0.36); C.box('fire', c - 0.2, c + 0.2, 0.14, 0.5, pr + 0.36, pr + 0.365);
      C.box('frame', c - 0.42, c + 0.42, 1.36, Math.min(2.16, h - 0.2), pr, pr + 0.03); C.box('art', c - 0.38, c + 0.38, 1.4, Math.min(2.12, h - 0.24), pr + 0.03, pr + 0.034); B.cyl('g0', 'ceramic', pr + 0.08, c - 0.52, 1.13, 1.4, 0.045, 0.03); B.cyl('g0', 'brass', pr + 0.08, c + 0.5, 1.13, 1.35, 0.03);
      for (const [a0, a1, i] of [[0.02, l0, 1], [l1, liv.d1 - 0.02, 2]]) {
        if (s['living.unit'] === 'books') { shelves(B, C, m, a0, a1, 0.1, h - 0.1, dd - 0.04, 6, i * 5.1); C.box(m, (a0 + a1) / 2 - 0.0125, (a0 + a1) / 2 + 0.0125, 0.1, h - 0.1, 0.01, dd - 0.05, 'y'); C.box(m, a0, a1, 0, 0.1, 0, dd - 0.02, 'a'); C.box(m, a0, a1, h - 0.1, h - 0.02, 0, dd - 0.01, 'a'); } else {
          C.box(m, a0, a1, 0.1, 0.8, 0, dd - 0.02); C.box(m, a0, a1, 0, 0.1, 0, dd - 0.03, 'a'); doors(C, m, a0, a1, 0.1, 0.8, dd - 0.02, 0.5, st, 'brass'); C.box('oak', a0, a1, 0.8, 0.835, 0, dd + 0.03, 'a');
          C.box(m, a0, a1, 0.835, h - 0.07, 0, 0.018); const k = 4, step = (h - 0.95) / k; for (let j = 0; j < k; j++) { const y = 0.835 + j * step; if (j) { C.box('oak', a0, a1, y - 0.02, y + 0.02, 0.018, dd - 0.07, 'a'); C.box('strip', a0 + 0.04, a1 - 0.04, y - 0.027, y - 0.02, 0.05, 0.065); } dress(B, C, a0 + 0.04, a1 - 0.04, y + (j ? 0.02 : 0), dd - 0.08, i * 4.3 + j * 1.9); }
        }
      }
    }
    const x1 = liv.x1 - 0.55, d0 = 0.95, d1 = Math.min(3.35, liv.d1 - 1.3); sofa(B, 'g0', x1 - 0.98, x1, d0, d1, 'r');
    const rx = x1 - 2.75; B.box('g0', 'rug', rx, x1 - 0.5, 0, 0.012, d0 - 0.25, d1 + 0.35); const tx = x1 - 1.72, td = (d0 + d1) / 2; B.blob('g0', tx - 0.3, tx + 0.3, td - 0.55, td + 0.55, 0.012); B.box('g0', 'oak', tx - 0.33, tx + 0.33, 0.35, 0.39, td - 0.6, td + 0.6); for (const i of [-1, 1]) for (const j of [-1, 1]) B.box('g0', 'oak', tx + i * 0.28 - 0.025, tx + i * 0.28 + 0.025, 0, 0.35, td + j * 0.52 - 0.025, td + j * 0.52 + 0.025); B.cyl('g0', 'ceramic', tx, td + 0.2, 0.39, 0.45, 0.07, 0.12); B.box('g0', 'book2', tx - 0.14, tx + 0.08, 0.39, 0.42, td - 0.35, td - 0.05); B.box('g0', 'linen', tx - 0.11, tx + 0.09, 0.42, 0.44, td - 0.32, td - 0.07);
    B.cyl('g0', 'black', x1 - 0.2, d0 - 0.3, 0, 0.02, 0.14); B.cyl('g0', 'black', x1 - 0.2, d0 - 0.3, 0, 1.5, 0.012, 0.012, 8); B.cyl('g0', 'shadeL', x1 - 0.2, d0 - 0.3, 1.38, 1.66, 0.2, 0.14); plant(B, 'g0', liv.x1 - 0.45, liv.d1 - 1.75, 0.85); lamp(B, 'g0', liv.x1 / 2, liv.d1 / 2, h - 0.62, 0.17, 0.6);
  }
  {
    const F = shell(B, 'g0', 'c0', 'hall', hall, { pan: s['hall.panel'], pcol: 'hall.pcol' }); doorway(F.l, dLH, { open: false }); doorway(F.b, dHK, { open: false });
    const f = F.f, d = door, o = -0.19; line(f, d, T, false); f.box('frames', d.a0, d.a0 + 0.06, 0, d.y1, o - 0.05, o + 0.05); f.box('frames', d.a1 - 0.06, d.a1, 0, d.y1, o - 0.05, o + 0.05); f.box('frames', d.a0, d.a1, d.y1 - 0.06, d.y1, o - 0.05, o + 0.05); f.box('stone', d.a0 - 0.1, d.a1 + 0.1, -0.14, 0, -T - 0.3, 0);
    f.box('out.door', d.a0 + 0.06, d.a1 - 0.06, 0.01, d.y1 - 0.06, o - 0.022, o + 0.022, 'y'); const m = (d.a0 + d.a1) / 2, pw = 0.33; for (const sg of [-1, 1]) for (const [y0, y1, gl] of [[0.18, 0.86, 0], [1.02, 1.9, 1]]) { const a0 = m + (sg < 0 ? -pw - 0.02 : 0.02), a1 = a0 + pw; if (gl) f.box('glow', a0 + 0.03, a1 - 0.03, y0 + 0.03, y1 - 0.03, o - 0.025, o + 0.025); for (const [z0, z1] of [[o - 0.034, o - 0.02], [o + 0.02, o + 0.034]]) { f.box('out.door', a0, a0 + 0.03, y0, y1, z0, z1, 'y'); f.box('out.door', a1 - 0.03, a1, y0, y1, z0, z1, 'y'); f.box('out.door', a0, a1, y0, y0 + 0.03, z0, z1, 'a'); f.box('out.door', a0, a1, y1 - 0.03, y1, z0, z1, 'a'); } }
    B.ball('g0', 'brass', d.a1 - 0.16, 1.0, -0.25, 0.035); B.ball('g0', 'brass', d.a1 - 0.16, 1.0, -0.13, 0.03); f.box('brass', m - 0.12, m + 0.12, 0.93, 0.97, o - 0.035, o + 0.035); f.box('trim', d.a0 - 0.08, d.a0, 0, d.y1 + 0.08, 0, 0.024, 'y'); f.box('trim', d.a1, d.a1 + 0.08, 0, d.y1 + 0.08, 0, 0.024, 'y'); f.box('trim', d.a0, d.a1, d.y1, d.y1 + 0.08, 0, 0.024, 'a');
    stairs(B, 'g0', sx, W, st0, riseG, s, { under: true }); const l = F.l; l.box('hall.wood', 1.5, 2.9, 1.62, 1.75, 0.02, 0.045, 'a'); l.box('hall.wood', 1.46, 2.94, 1.75, 1.785, 0.02, 0.2, 'a'); for (let i = 0; i < 6; i++) l.box('brass', 1.62 + i * 0.23, 1.64 + i * 0.23, 1.64, 1.7, 0.045, 0.11); l.box('coat', 1.75, 2.1, 0.85, 1.66, 0.07, 0.16); l.box('cush1', 2.25, 2.5, 1.0, 1.66, 0.07, 0.15);
    B.box('g0', 'mat', d.a0 + 0.08, d.a1 - 0.08, 0, 0.014, 0.12, 0.72); lamp(B, 'g0', hall.x0 + 0.72, 0.95, s.hG - 0.5, 0.16, 0.5);
  }
  {
    const k = kit, F = shell(B, 'g0', 'c0', 'kitchen', k, { ceil: false }), C = F.l, st = s['kitchen.style'], hd = s['kitchen.handle'], m = 'kitchen.wood', h = s.hG;
    const S = k.sky; if (S) { B.box('c0', 'ceil', 0, W, h, h + 0.02, k.d0, S[2]); B.box('c0', 'ceil', 0, S[0], h, h + 0.02, S[2], S[3]); B.box('c0', 'ceil', S[1], W, h, h + 0.02, S[2], S[3]); B.box('c0', 'ceil', 0, W, h, h + 0.02, S[3], k.d1); } else B.box('c0', 'ceil', 0, W, h, h + 0.02, k.d0, k.d1);
    doorway(F.f, dHK, { open: false }); if (s.openG) F.f.box('trim', gap[0].a0, gap[0].a1, gap[0].y1 - 0.02, gap[0].y1 + 0.001, -t, 0.001);
    const n = Math.max(3, Math.round(gw / 1.05)), pw = (bi.a1 - bi.a0) / n; for (let i = 0; i < n; i++) win(F.b, { a0: bi.a0 + i * pw, a1: bi.a0 + (i + 1) * pw, y0: 0.0, y1: bi.y1 }, { bars: 0, sash: false, sill: '', trim: false, lining: false }); line(F.b, bi, T, false);
    for (const a of [bi.a0 - 0.07, bi.a1]) F.b.box('trim', a, a + 0.07, 0, bi.y1 + 0.07, 0, 0.022, 'y'); F.b.box('trim', bi.a0, bi.a1, bi.y1, bi.y1 + 0.07, 0, 0.022, 'a');
    const a0 = k.d0 + 0.03, a1 = k.d1 - 0.03, tall = 1.22, top = Math.min(2.32, h - 0.12), b0 = a0 + tall, u = Math.round((a1 - b0) / 0.6), w = (a1 - b0) / u;
    C.box('dark', a0, a1, 0, 0.1, 0, 0.5); C.box(m, a0, b0, 0.1, top, 0, 0.58, 'y'); C.box(m, a0, a1, top, h, 0, 0.6, 'a'); C.box(m, b0, a1, top, h, 0, 0.38, 'a');
    front(C, m, a0, a0 + 0.61, 0.1, 0.82, 0.58, st, hd, 'r'); front(C, m, a0, a0 + 0.61, 0.82, top, 0.58, st, hd, 'r'); front(C, m, a0 + 0.61, b0, 0.1, 0.62, 0.58, st, hd, 'top'); front(C, m, a0 + 0.61, b0, 1.72, top, 0.58, st, hd, 'l'); C.box('black', a0 + 0.625, b0 - 0.012, 0.64, 1.2, 0.58, 0.602); C.box('steel', a0 + 0.68, b0 - 0.07, 1.1, 1.115, 0.602, 0.64); C.box('black', a0 + 0.625, b0 - 0.012, 1.22, 1.7, 0.58, 0.602); C.box('steel', a0 + 0.68, b0 - 0.07, 1.62, 1.635, 0.602, 0.64);
    C.box(m, b0, a1, 0.1, 0.87, 0, 0.56, 'y'); const sink = Math.max(1, Math.floor(u / 2)), hob = Math.max(0, sink - 2);
    for (let i = 0; i < u; i++) { const p = b0 + i * w; if (i === hob || i === u - 1) drawers(C, m, p, p + w, 0.1, 0.87, 0.56, 3, st, hd); else front(C, m, p, p + w, 0.1, 0.87, 0.56, st, hd, i % 2 ? 'l' : 'r'); }
    C.box('kitchen.top', b0, a1, 0.87, 0.9, 0, 0.62, 'a'); C.box('kitchen.top', b0, a1, 0.9, 1.42, 0.006, 0.026, 'a'); const sp = b0 + sink * w; C.box('steelD', sp + 0.05, sp + w - 0.02, 0.9, 0.903, 0.13, 0.5); C.box('black', b0 + hob * w + 0.02, b0 + (hob + 1) * w - 0.02, 0.9, 0.907, 0.08, 0.56); B.tube('g0', hd === 'none' ? 'steel' : hd, [[0.09, 0.9, sp + w / 2], [0.09, 1.2, sp + w / 2], [0.17, 1.3, sp + w / 2], [0.27, 1.24, sp + w / 2], [0.28, 1.14, sp + w / 2]], 0.013);
    if (s['kitchen.upper'] === 'cab') { C.box(m, b0, a1, 1.42, top, 0, 0.36, 'y'); for (let i = 0; i < u; i++) front(C, m, b0 + i * w, b0 + (i + 1) * w, 1.42, top, 0.36, st, hd, i % 2 ? 'l' : 'r'); C.box('strip', b0 + 0.05, a1 - 0.05, 1.41, 1.42, 0.25, 0.27); } else {
      for (const y of [1.5, 1.88]) { C.box('oak', b0 + 0.02, a1, y, y + 0.045, 0.006, 0.27, 'a'); C.box('strip', b0 + 0.06, a1 - 0.05, y - 0.007, y, 0.03, 0.045); } for (let i = 0; i < u; i++) { const p = b0 + i * w; dress(B, C, p + 0.05, p + w - 0.05, 1.545, 0.25, i * 2.3 + 1); if (i % 2) for (let j = 0; j < 4; j++) B.cyl('g0', 'ceramic', 0.14, p + 0.1 + j * 0.11, 1.925, 2.02, 0.035, 0.042); else dress(B, C, p + 0.05, p + w - 0.05, 1.925, 0.25, i * 1.7 + 5); }
    }
    const L0 = k.d0 + 1.15, len = Math.min(2.9, k.d1 - L0 - 1.0), ix = 1.72, iw = 0.98; if (s['kitchen.island'] && len > 1.1) {
      const id = 'kitchen.isle', L1 = L0 + len, I = side(B, 'g0', { x0: ix, x1: ix + 0.62, d0: L0, d1: L1, h: 1 }, 'l'), n2 = Math.round(len / 0.62), v = len / n2; B.blob('g0', ix, ix + 0.62, L0, L1);
      B.box('g0', 'dark', ix + 0.06, ix + 0.56, 0, 0.1, L0 + 0.05, L1 - 0.05); B.box('g0', id, ix, ix + 0.62, 0.1, 0.87, L0, L1, 1); B.box('g0', 'kitchen.top', ix - 0.05, ix + iw, 0.87, 0.91, L0 - 0.04, L1 + 0.04, 2); const near = { ...I, box: (mm, p, q, y0, y1, o0, o1, dir) => B.box('g0', mm, ix - o1, ix - o0, y0, y1, p, q, dir === 'y' ? 1 : 2) }, far = { ...I, box: (mm, p, q, y0, y1, o0, o1, dir) => B.box('g0', mm, ix + 0.62 + o0, ix + 0.62 + o1, y0, y1, p, q, dir === 'y' ? 1 : 2) };
      for (let i = 0; i < n2; i++) { drawers(near, id, L0 + i * v, L0 + (i + 1) * v, 0.1, 0.87, 0, 2, st, hd); front(far, id, L0 + i * v, L0 + (i + 1) * v, 0.1, 0.87, 0, st, 'none'); }
      for (const e of [[L0 - 0.021, L0], [L1, L1 + 0.021]]) B.box('g0', id, ix, ix + 0.62, 0.1, 0.87, e[0], e[1], 1);
      const q = Math.max(2, Math.floor(len / 0.7)); for (let i = 0; i < q; i++) { const d = L0 + (len * (i + 0.5)) / q, x = ix + iw + 0.12; for (const a of [-1, 1]) for (const b of [-1, 1]) B.cyl('g0', 'oak', x + a * 0.15, d + b * 0.15, 0, 0.64, 0.014, 0.018, 8); B.soft('g0', 'linen', x - 0.2, x + 0.2, 0.62, 0.7, d - 0.2, d + 0.2, 0.035); B.box('g0', 'black', x - 0.15, x + 0.15, 0.22, 0.235, d - 0.155, d - 0.145); B.box('g0', 'black', x - 0.15, x + 0.15, 0.22, 0.235, d + 0.145, d + 0.155); }
      for (let i = 0; i < 3; i++) lamp(B, 'g0', ix + 0.42, L0 + (len * (i + 0.5)) / 3, Math.min(1.75, h - 0.6), 0.14, 0, h); B.cyl('g0', 'ceramic', ix + 0.45, L0 + 0.55, 0.91, 0.98, 0.09, 0.16); for (let i = 0; i < 5; i++) B.ball('g0', i % 2 ? 'cush2' : 'fruit', ix + 0.45 + Math.cos(i * 1.3) * 0.07, 1.0, L0 + 0.55 + Math.sin(i * 1.3) * 0.07, 0.04); }
    const bench = s['kitchen.bench'], tw = 0.92, tl = Math.min(2.2, k.d1 - k.d0 - 1.9), tx = W - (bench ? 1.28 : 1.6), d0 = Math.max(k.d0 + 1.3, k.d1 - tl - 0.75), d1 = d0 + tl; B.blob('g0', tx - tw / 2, tx + tw / 2, d0, d1); B.soft('g0', 'oak', tx - tw / 2, tx + tw / 2, 0.71, 0.75, d0, d1, 0.02); for (const d of [d0 + 0.35, d1 - 0.35]) { B.box('g0', 'oak', tx - 0.3, tx + 0.3, 0, 0.05, d - 0.05, d + 0.05); B.box('g0', 'oak', tx - 0.06, tx + 0.06, 0.05, 0.71, d - 0.05, d + 0.05); } const cn = Math.floor(tl / 0.66);
    for (let i = 0; i < cn; i++) { const d = d0 + (tl * (i + 0.5)) / cn; chair(B, 'g0', tx - tw / 2 - 0.12, d, 1); if (!bench) chair(B, 'g0', tx + tw / 2 + 0.12, d, -1); }
    if (bench) { const r = F.r, p = d0 - 0.25, q = Math.min(k.d1 - 0.05, d1 + 0.25); r.box(m, p, q, 0, 0.42, 0, 0.46); drawers(r, m, p, (p + q) / 2, 0.06, 0.42, 0.46, 1, st, hd); drawers(r, m, (p + q) / 2, q, 0.06, 0.42, 0.46, 1, st, hd); r.box('oak', p - 0.01, q + 0.01, 0.42, 0.455, 0, 0.5, 'a'); r.box(m, p, q, 0.455, 1.08, 0, 0.05, 'y'); r.box('oak', p - 0.01, q + 0.01, 1.08, 1.11, 0, 0.09, 'a'); B.soft('g0', 'cush2', W - 0.48, W - 0.06, 0.455, 0.53, p + 0.03, q - 0.03, 0.03); for (let i = 0; i < 4; i++) { const d = p + 0.3 + (i * (q - p - 0.6)) / 3; B.soft('g0', i % 2 ? 'linen' : 'cush1', W - 0.22, W - 0.06, 0.55, 0.92, d - 0.19, d + 0.19, 0.06); } }
    for (const d of [d0 + tl * 0.28, d0 + tl * 0.72]) { B.cyl('g0', 'black', tx, d, 1.95, h, 0.006, 0.006, 6); B.cyl('g0', 'shadeL', tx, d, 1.62, 1.95, 0.24, 0.1); } B.cyl('g0', 'ceramic', tx, d0 + tl / 2, 0.75, 1.0, 0.06, 0.035); B.ball('g0', 'leaf', tx, 1.12, d0 + tl / 2, 0.17, 0.9, 9); plant(B, 'g0', W - 0.35, k.d1 - 0.38, 1.1);
  }

  // ---- first floor
  {
    const F = shell(B, 'g1', 'c1', 'bed', bed), m = 'bed.wood', h = s.h1, X = bed.x1; for (const w of bedWin) win(F.f, w, { shutters: s['bed.shutters'] }); doorway(F.r, dBL, { open: false }); if (!s.open1) doorway(F.b, dBD, { hinge: 1 }); else F.b.box('trim', dBD.a0, dBD.a1, dBD.y1 - 0.02, dBD.y1 + 0.001, -t, 0.001);
    const r = F.r, a0 = 0.03, a1 = dBL.a0 - 0.1, top = h - 0.12, dp = 0.6, nw = s['bed.niche'] ? 1.15 : 0, c = (a0 + a1) / 2; r.box(m, a0, a1, top, h, 0, dp + 0.022, 'a'); r.box(m, a0, a1, 0, 0.1, 0, dp, 'a');
    for (const [p, q] of nw ? [[a0, c - nw / 2], [c + nw / 2, a1]] : [[a0, a1]]) { r.box(m, p, q, 0.1, top, 0, dp, 'y'); doors(r, m, p, q, 0.1, top, dp, 0.5, s['bed.style'], s['bed.handle']); }
    if (nw) { const p = c - nw / 2, q = c + nw / 2; r.box('oak', p, q, 0.1, top, 0, 0.03, 'y'); r.box(m, p, q, 2.0, top, 0, dp, 'a'); r.box('strip', p + 0.05, q - 0.05, 1.99, 2.0, 0.2, 0.22); r.box('oak', p, q, 0.72, 0.76, 0, dp - 0.05, 'a'); drawers(r, 'oak', p, c, 0.57, 0.72, dp - 0.09, 1, 'flat', 'brass'); drawers(r, 'oak', c, q, 0.57, 0.72, dp - 0.09, 1, 'flat', 'brass'); r.box('oak', p, q, 0.57, 0.72, 0, dp - 0.09); B.cyl('g1', 'mirror', X - 0.045, c, 0, 0.012, 0.001, 0.001, 3); const M = new THREE.Matrix4().makeRotationZ(Math.PI / 2).setPosition(X - 0.05, 1.38, -c); B.add('g1', 'brass', B.shape('ring', () => new THREE.CylinderGeometry(0.4, 0.4, 0.02, 40)), M); B.add('g1', 'mirror', B.shape('disc', () => new THREE.CylinderGeometry(0.385, 0.385, 0.026, 40)), M); B.cyl('g1', 'ceramic', X - 0.2, c - 0.38, 0.76, 0.92, 0.04, 0.03); B.cyl('g1', 'linen', X - dp + 0.02, c, 0.04, 0.44, 0.17); r.box('dark', p, q, 0, 0.012, 0, dp); }
    const l = F.l, bc = Math.min(bed.d1 - 1.75, 2.75), hd = s['bed.head'], H0 = bc - 1.55, H1 = bc + 1.55;
    if (hd === 'slat') { l.box('dark', H0, H1, 0, h - 0.07, 0.006, 0.02); const n = Math.round((H1 - H0) / 0.05), p = (H1 - H0) / n; for (let i = 0; i < n; i++) l.box('oak', H0 + i * p + 0.007, H0 + (i + 1) * p - 0.007, 0, h - 0.07, 0.02, 0.045, 'y'); } else if (hd === 'panel') { const f = { ...l, a0: H0, a1: H1, holes: [] }; l.box(m, H0, H1, 0, 0.15, 0, 0.022, 'a'); panels(f, m, h - 0.07, 0.15); }
    const z = 0.05; B.blob('g1', z, z + 2.15, bc - 0.85, bc + 0.85); B.box('g1', 'rug', 0.7, 2.9, 0, 0.014, bc - 1.35, bc + 1.35); B.box('g1', 'oak', z, z + 2.12, 0.12, 0.32, bc - 0.86, bc + 0.86); B.soft('g1', 'sofa', z, z + 0.12, 0.2, 1.12, bc - 0.9, bc + 0.9, 0.05); B.soft('g1', 'linen', z + 0.1, z + 2.1, 0.3, 0.54, bc - 0.82, bc + 0.82, 0.07); B.soft('g1', 'white', z + 0.62, z + 2.14, 0.4, 0.6, bc - 0.87, bc + 0.87, 0.08); B.soft('g1', 'cush2', z + 1.45, z + 2.16, 0.42, 0.63, bc - 0.89, bc + 0.89, 0.07); for (const q of [-0.42, 0.42]) { B.soft('g1', 'white', z + 0.14, z + 0.36, 0.55, 0.92, bc + q - 0.34, bc + q + 0.34, 0.09); B.soft('g1', 'cush1', z + 0.34, z + 0.5, 0.56, 0.84, bc + q - 0.24, bc + q + 0.24, 0.08); }
    for (const q of [-1, 1]) { const e = bc + q * 1.2; l.box('oak', e - 0.24, e + 0.24, 0.42, 0.62, 0.045, 0.42); front(l, 'oak', e - 0.24, e + 0.24, 0.42, 0.62, 0.42, 'flat', 'brass', 'top'); lamp(B, 'g1', 0.24, e, 1.28, 0.11, 0, h); l.box('book1', e - 0.1, e + 0.08, 0.62, 0.65, 0.14, 0.34); } lamp(B, 'g1', X * 0.5, bed.d1 * 0.5, h - 0.55, 0.17, 0.52);
    B.soft('g1', 'cush2', X * 0.5 - 0.6, X * 0.5 + 0.6, 0.12, 0.44, 0.28, 0.72, 0.06);
  }
  {
    const o0 = st0 + 0.55, o1 = stEnd(riseG), F = shell(B, 'g1', 'c1', 'hall', land, { pan: s['hall.panel'], pcol: 'hall.pcol', floor: false, ceil: false }); win(F.f, landWin); doorway(F.l, dBL, { open: false }); doorway(F.b, dLB, { open: false });
    for (const [g, m, y0, y1, h0, h1] of [['g1', 'hall.floor', -0.02, 0, o0, o1], ['c1', 'ceil', s.h1, s.h1 + 0.02, st0 + 0.75, stEnd(rise1)]]) { B.box(g, m, land.x0, sx - 0.03, y0, y1, 0, land.d1); B.box(g, m, sx - 0.03, W, y0, y1, 0, h0); if (h1 < land.d1) B.box(g, m, sx - 0.03, W, y0, y1, h1, land.d1); }
    stairs(B, 'g1', sx, W, st0, rise1, s); lamp(B, 'g1', land.x0 + 0.55, 0.9, s.h1 - 0.5, 0.15, 0.5);
  }
  {
    const F = shell(B, 'g1', 'c1', 'dress', dre), m = 'dress.wood', h = s.h1, fr = s['dress.front']; win(F.b, dw, { bars: 1 }); if (!s.open1) doorway(F.f, dBD, { open: false });
    const bays = (f, a0, a1, dp, kind) => { const n = Math.max(2, Math.round((a1 - a0) / 0.8)), w = (a1 - a0) / n, top = h - 0.12; f.box(m, a0, a1, 0, 0.09, 0, dp, 'a'); f.box(m, a0, a1, top, h - 0.06, 0, dp + 0.02, 'a'); f.box(m, a0, a1, 0.09, top, 0.006, 0.022, 'y');
      for (let i = 0; i <= n; i++) f.box(m, Math.min(a1 - 0.025, a0 + i * w - (i ? 0.0125 : 0)), Math.min(a1, a0 + i * w + (i ? 0.0125 : 0.025)), 0.09, top, 0, dp, 'y');
      for (let i = 0; i < n; i++) { const p = a0 + i * w + 0.015, q = p + w - 0.03; f.box('strip', p, q, top - 0.012, top, 0.06, 0.08); if (kind === 'shoes' || i % 3 === 2) { for (let j = 0; j < 6; j++) { const y = 0.09 + (j * (top - 0.09)) / 6; f.box(m, p, q, y, y + 0.024, 0.02, dp - 0.01, 'a'); if (j) f.box('strip', p, q, y - 0.006, y, 0.05, 0.062); if (kind === 'shoes' && j < 5) for (let e = 0; e < 3; e++) for (const g of [0, 0.095]) f.box(['dark', 'coat', 'linen'][(e + j) % 3], p + 0.05 + e * ((q - p) / 3) + g, p + 0.13 + e * ((q - p) / 3) + g, y + 0.024, y + 0.1, 0.06, dp - 0.05); else dress(B, f, p, q, y + 0.024, dp, i * 3 + j); } } else {
          drawers(f, m, p, q, 0.1, 0.72, dp - 0.03, 3, 'flat', 'brass'); f.box(m, p, q, 0.72, 0.745, 0.02, dp - 0.01, 'a'); f.box('brass', p, q, top - 0.29, top - 0.265, dp / 2 - 0.012, dp / 2 + 0.012); f.box(m, p, q, top - 0.2, top - 0.176, 0.02, dp - 0.02, 'a'); let a = p + 0.05, j = 0; while (a < q - 0.06) { const k = Math.abs(Math.sin(i * 7.7 + j * 3.1 + a0)); f.box(['coat', 'linen', 'cush1', 'dark', 'cush2', 'white'][Math.floor(k * 60) % 6], a, a + 0.028, top - 0.3 - 0.75 - k * 0.25, top - 0.31, 0.08, dp - 0.08); a += 0.05; j++; } }
        if (fr !== 'open') { const u0 = a0 + i * w; if (fr === 'solid') front(f, m, u0, u0 + w, 0.09, top, dp, 'flat', 'brass', i % 2 ? 'l' : 'r'); else { f.box('smoke', u0 + 0.03, u0 + w - 0.03, 0.12, top - 0.03, dp + 0.004, dp + 0.012); for (const [p2, q2, y0, y1] of [[u0 + 0.002, u0 + 0.03, 0.09, top], [u0 + w - 0.03, u0 + w - 0.002, 0.09, top], [u0, u0 + w, 0.09, 0.12], [u0, u0 + w, top - 0.03, top]]) f.box('black', p2, q2, y0, y1, dp, dp + 0.02); f.box('brass', i % 2 ? u0 + 0.045 : u0 + w - 0.055, i % 2 ? u0 + 0.055 : u0 + w - 0.045, 0.95, 1.25, dp + 0.02, dp + 0.04); } } } };
    bays(F.l, dre.d0 + 0.03, D - 0.03, 0.58, 'hang'); bays(F.r, dre.d0 + (s.open1 ? 0.03 : 0.1), D - 0.03, 0.36, 'shoes');
    const b0 = 0.66, b1 = dre.x1 - 0.42; F.b.box(m, b0, b1, 0, 0.44, 0, 0.48); drawers(F.b, m, b0, (b0 + b1) / 2, 0.05, 0.44, 0.48, 1, 'flat', 'brass'); drawers(F.b, m, (b0 + b1) / 2, b1, 0.05, 0.44, 0.48, 1, 'flat', 'brass'); B.soft('g1', 'linen', b0 + 0.02, b1 - 0.02, 0.44, 0.52, D - 0.5, D - 0.02, 0.03);
    if (s['dress.island'] && dre.x1 > 2.9) { const cx = (0.58 + dre.x1 - 0.36) / 2, hw = Math.min(0.42, (dre.x1 - 2.4) / 2), c0 = dre.d0 + 1.05, c1 = Math.min(D - 1.5, c0 + 1.35), I = side(B, 'g1', { x0: cx + hw, x1: 99, d0: c0, d1: c1, h: 1 }, 'l'), J = { ...I, box: (mm, p, q, y0, y1, o0, o1, dir) => B.box('g1', mm, cx - hw - o1, cx - hw - o0, y0, y1, p, q, dir === 'y' ? 1 : 2) }; if (hw > 0.22 && c1 - c0 > 0.5) { B.blob('g1', cx - hw, cx + hw, c0, c1); B.box('g1', m, cx - hw, cx + hw, 0.06, 0.88, c0, c1, 2); for (const f of [I, J]) for (const [p, q] of [[c0, (c0 + c1) / 2], [(c0 + c1) / 2, c1]]) drawers(f, m, p, q, 0.06, 0.88, 0, 4, 'flat', 'brass'); B.box('g1', 'marble', cx - hw - 0.03, cx + hw + 0.03, 0.88, 0.91, c0 - 0.02, c1 + 0.02); B.cyl('g1', 'ceramic', cx, c0 + 0.35, 0.91, 1.12, 0.05, 0.03); B.box('g1', 'cush1', cx - 0.13, cx + 0.13, 0.91, 0.97, c1 - 0.5, c1 - 0.2); } }
    lamp(B, 'g1', dre.x1 / 2, (dre.d0 + D) / 2, h - 0.45, 0.16, 0.45);
  }
  {
    const F = shell(B, 'g1', 'c1', 'bath', bath, { tile: s['bath.tileH'] === 'full' ? s.h1 - 0.07 : 1.2 }), m = 'bath.wood', h = s.h1; win(F.b, baw, { bars: 0 }); doorway(F.f, dLB, { hinge: 1, open: false });
    const l = F.l, len = bath.d1 - bath.d0, a0 = bath.d0 + Math.max(0.25, len * 0.12), a1 = a0 + Math.min(1.7, len - 1.5), c = (a0 + a1) / 2; l.box(m, a0, a1, 0.32, 0.82, 0.02, 0.5, 'y'); drawers(l, m, a0, c, 0.32, 0.82, 0.5, 2, s['bath.style'], 'none'); drawers(l, m, c, a1, 0.32, 0.82, 0.5, 2, s['bath.style'], 'none'); l.box('marble', a0 - 0.01, a1 + 0.01, 0.82, 0.86, 0.02, 0.54); l.box('strip', a0 + 0.05, a1 - 0.05, 0.31, 0.32, 0.2, 0.22);
    for (const q of [a0 + (a1 - a0) * 0.27, a0 + (a1 - a0) * 0.73]) { const x = bath.x0; B.cyl('g1', 'ceramic', x + 0.29, q, 0.86, 0.99, 0.15, 0.2, 28); B.cyl('g1', 'basin', x + 0.29, q, 0.99, 0.992, 0.175, 0.175, 28); B.tube('g1', 'brass', [[x + 0.03, 1.1, q], [x + 0.14, 1.11, q], [x + 0.2, 1.09, q], [x + 0.205, 1.05, q]], 0.011); const M = new THREE.Matrix4().makeRotationZ(Math.PI / 2).setPosition(x + 0.03, 1.55, -q); B.add('g1', 'strip', B.shape('halo', () => new THREE.CylinderGeometry(0.31, 0.31, 0.012, 40)), M); B.add('g1', 'mirror', B.shape('disc2', () => new THREE.CylinderGeometry(0.295, 0.295, 0.03, 40)), new THREE.Matrix4().makeRotationZ(Math.PI / 2).setPosition(x + 0.038, 1.55, -q)); }
    const bx = (baw.a0 + baw.a1) / 2, bd = D - 0.55; B.blob('g1', bx - 0.75, bx + 0.75, bd - 0.3, bd + 0.3); B.cyl('g1', 'ceramic', bx, bd, 0.02, 0.58, 0.31, 0.4, 36, 2.05, 1); B.cyl('g1', 'basin', bx, bd, 0.58, 0.584, 0.35, 0.35, 36, 2.12, 1); B.tube('g1', 'brass', [[bx + 0.95, 0, bd - 0.35], [bx + 0.95, 0.8, bd - 0.35], [bx + 0.86, 0.95, bd - 0.3], [bx + 0.68, 0.92, bd - 0.2], [bx + 0.64, 0.84, bd - 0.18]], 0.015); B.box('g1', 'oak', bx - 0.14, bx + 0.1, 0.6, 0.62, bd - 0.46, bd + 0.46);
    const s0 = bath.d0 + 0.02, s1 = s0 + Math.min(1.35, len - 1.6), xs = W - 0.95; B.box('g1', 'dark', xs, W, 0, 0.012, s0 + 0.0, s1); if (xs > dLB.a1 + 0.02) B.box('g1', 'glass', xs, xs + 0.012, 0.02, 2.0, s0, s1); B.box('g1', 'glass', xs + 0.4, W, 0.02, 2.0, s1, s1 + 0.012); F.r.box('brass', s0 + 0.62, s0 + 0.64, 0.9, 2.15, 0.03, 0.05); F.r.box('brass', s0 + 0.62, s0 + 0.64, 2.13, 2.15, 0.03, 0.42); B.cyl('g1', 'brass', W - 0.42, s0 + 0.63, 2.1, 2.12, 0.13); F.r.box('dark', s0 + 0.2, s0 + 0.5, 1.15, 1.45, 0.02, 0.024);
    const wd = s1 + 0.55; if (wd < bd - 0.45) { F.r.box('bath.wood', wd - 0.4, wd + 0.4, 0, 1.12, 0.02, 0.16, 'y'); F.r.box('marble', wd - 0.41, wd + 0.41, 1.12, 1.145, 0.02, 0.18); B.soft('g1', 'ceramic', W - 0.68, W - 0.16, 0.26, 0.42, wd - 0.18, wd + 0.18, 0.08); F.r.box('brass', wd - 0.06, wd + 0.06, 0.94, 1.0, 0.16, 0.168); } B.box('g1', 'oak', bath.x0 + 0.68, bath.x0 + 1.12, 0, 0.03, c - 0.32, c + 0.32); B.soft('g1', 'white', bath.x0 + 0.1, bath.x0 + 0.42, 0.1, 0.2, a0 + 0.12, a0 + 0.42, 0.03); lamp(B, 'g1', (bath.x0 + W) / 2, bath.d0 + len * 0.45, h - 0.32, 0.15, 0.32);
  }

  // ---- loft and roof
  {
    const h = s.hL, d0 = loft.d0, dB = loft.d1, half = D / 2, k = ridge / (half + T), slopeY = (d) => (d + T) * k - 0.12, hk = slopeY(d0), dC = (h + 0.12) / k - T, g = 'g2', id = 'loft', m = 'loft.wood';
    const prof = [[d0, 0], [d0, hk], [dC, h], [dB, h], [dB, 0]]; B.poly(g, 'loft.wall', prof, -0.001, 0.008); B.poly(g, 'loft.wall', prof, W - 0.008, W + 0.001);
    const o0 = st0 + 0.75, o1 = stEnd(rise1); B.box(g, 'loft.floor', 0, sx - 0.03, -0.02, 0, d0, dB); B.box(g, 'loft.floor', sx - 0.03, W, -0.02, 0, d0, o0); B.box(g, 'loft.floor', sx - 0.03, W, -0.02, 0, o1, dB);
    const f = side(B, g, loft, 'f'), b = side(B, g, loft, 'b'), l = side(B, g, loft, 'l'); f.box('loft.wall', 0, W, 0, hk, -0.05, 0.006);
    const bk = [{ a0: 0.55, a1: 2.75, y0: 0.78, y1: h - 0.2 }, { a0: 3.55, a1: Math.min(5.6, W - 1.2), y0: 0.35, y1: h - 0.2 }]; b.holes = bk; wall(b, 'loft.wall', 0, 0.006); wall(b, 'lead', -0.2, 0); for (const w of bk) win(b, w, { bars: 1, sash: false, thick: 0.2 });
    pieces(b, 0, 0.13, (p, q) => b.box('trim', p, q, 0, 0.13, 0, 0.022, 'a')); l.box('trim', d0, dB, 0, 0.13, 0, 0.022, 'a'); for (const sd of [f, b]) B.shade(g, 'edge', sd.pt(0, 0.005, 0), sd.pt(W, 0.005, 0), sd.pt(W, 0.005, 0.5), sd.pt(0, 0.005, 0.5), [0, 1, 0]); for (const sd of [l, side(B, g, loft, 'r')]) B.shade(g, 'edge', sd.pt(d0, 0.005, 0), sd.pt(dB, 0.005, 0), sd.pt(dB, 0.005, 0.5), sd.pt(d0, 0.005, 0.5), [0, 1, 0]);
    // eaves storage along the low wall
    const e1 = W - 0.05, eh = hk - 0.1, n = Math.round(e1 / 0.7), w = e1 / n; f.box(m, 0.02, e1, 0.02, eh, 0, 0.03); for (let i = 0; i < n; i++) if (i % 3 === 1) drawers(f, m, 0.02 + i * w, 0.02 + (i + 1) * w - 0.02, 0.05, eh, 0.03, 2, s['loft.style'], 'brass'); else front(f, m, 0.02 + i * w, 0.02 + (i + 1) * w - 0.02, 0.05, eh, 0.03, s['loft.style'], 'brass', i % 2 ? 'l' : 'r'); f.box('loft.desk', 0, e1 + 0.02, eh, eh + 0.035, 0, 0.09, 'a');
    // desk under the window, bookcase on the side wall
    const dk = 'loft.desk'; b.box(dk, 0.35, 2.95, 0.7, 0.74, 0.02, 0.68, 'a'); b.box(dk, 2.35, 2.93, 0, 0.7, 0.04, 0.6, 'y'); drawers(b, dk, 2.35, 2.93, 0.03, 0.7, 0.6, 3, 'flat', 'brass'); b.box(dk, 0.37, 0.41, 0, 0.7, 0.04, 0.62, 'y'); b.box('black', 1.25, 1.65, 0.74, 0.75, 0.25, 0.5); b.box('screen', 1.25, 1.65, 0.75, 1.0, 0.24, 0.25); B.cyl(g, 'black', 0.65, dB - 0.25, 0.74, 0.755, 0.07); B.cyl(g, 'black', 0.65, dB - 0.25, 0.75, 1.1, 0.008, 0.008, 8); B.cyl(g, 'shadeL', 0.65, dB - 0.25, 1.06, 1.2, 0.1, 0.05);
    B.cyl(g, 'black', 1.45, dB - 1.05, 0, 0.04, 0.24, 0.05, 5); B.cyl(g, 'black', 1.45, dB - 1.05, 0.04, 0.42, 0.025); B.soft(g, 'sofa', 1.2, 1.7, 0.42, 0.51, dB - 1.3, dB - 0.82, 0.04); B.soft(g, 'sofa', 1.22, 1.68, 0.52, 0.95, dB - 1.33, dB - 1.27, 0.03);
    if (s['loft.books']) { const p = Math.max(dC + 0.05, d0 + 1.3), q = dB - 1.5; l.box(dk, p, q, 0, 0.09, 0, 0.32, 'a'); const n2 = Math.max(1, Math.round((q - p) / 0.85)), w3 = (q - p) / n2; for (let i = 0; i < n2; i++) shelves(B, l, dk, p + i * w3, p + (i + 1) * w3, 0.09, h - 0.08, 0.32, 6, i * 4.7 + 2); }
    const cx = Math.min(W * 0.56, sx - 1.3), cd = d0 + 0.16; B.blob(g, cx - 0.85, cx + 0.85, cd, cd + 2.1); B.box(g, 'rug', cx - 1.35, cx + 1.35, 0, 0.014, cd + 0.7, cd + 2.75); B.box(g, 'oak', cx - 0.82, cx + 0.82, 0.1, 0.3, cd, cd + 2.05); B.soft(g, 'white', cx - 0.79, cx + 0.79, 0.27, 0.52, cd + 0.03, cd + 2.03, 0.07); B.soft(g, 'cush1', cx - 0.84, cx + 0.84, 0.36, 0.58, cd + 0.75, cd + 2.08, 0.08); for (const q of [-0.4, 0.4]) B.soft(g, 'linen', cx + q - 0.33, cx + q + 0.33, 0.5, 0.72, cd + 0.08, cd + 0.42, 0.09, -0.35);
    guard(B, g, s, sx - 0.05, sx - 0.05, o0 - 0.06, o1 - 0.05); guard(B, g, s, sx - 0.05, W - 0.05, o0 - 0.06, o0 - 0.06); plant(B, g, 3.2, dB - 0.4, 0.8); for (const x of [1.6, cx]) lamp(B, g, x, half + 1, h - 0.4, 0.15, 0.4);
    // roof: front slope with two roof windows, back dormer, brick gables
    const [M, len] = B.slope(-T - 0.22, slopeY(-0.52) + 0.12, half, ridge), v = [W * 0.24, W * 0.6].map((x) => [x, x + 0.94]), y0 = len * 0.44, y1 = y0 + 1.3, hole = [...v.map(([a0, a1]) => ({ a0, a1, y0, y1 }))];
    const S = (mm, z0, z1) => { let a = -T - 0.12; const E = W + T + 0.12; for (const q of hole) { B.raw('c2', mm, a, q.a0, 0, len, z0, z1, M); B.raw('c2', mm, q.a0, q.a1, 0, q.y0, z0, z1, M); B.raw('c2', mm, q.a0, q.a1, q.y1, len, z0, z1, M); a = q.a1; } B.raw('c2', mm, a, E, 0, len, z0, z1, M); };
    S('roof', 0.02, 0.1); const [M2, len2] = B.slope(d0, hk, dC, h), sh = Math.hypot(d0 + 0.52, hk - slopeY(-0.52)); { let a = 0; for (const q of hole) { const p0 = q.y0 - sh, p1 = q.y1 - sh; B.raw('c2', 'ceil', a, q.a0, 0, len2, 0, 0.02, M2); B.raw('c2', 'ceil', q.a0, q.a1, 0, p0, 0, 0.02, M2); B.raw('c2', 'ceil', q.a0, q.a1, p1, len2, 0, 0.02, M2); a = q.a1; } B.raw('c2', 'ceil', a, W, 0, len2, 0, 0.02, M2); }
    for (const q of hole) { const e = 0.07; for (const [a0, a1, p, r] of [[q.a0, q.a0 + e, q.y0, q.y1], [q.a1 - e, q.a1, q.y0, q.y1], [q.a0, q.a1, q.y0, q.y0 + e], [q.a0, q.a1, q.y1 - e, q.y1]]) { B.raw('c2', 'oak', a0, a1, p, r, -0.12, 0.08, M); B.raw('c2', 'black', a0 - 0.02, a1 + 0.02, p - 0.02, r + 0.02, 0.08, 0.13, M); } B.raw('c2', 'glass', q.a0 + e, q.a1 - e, q.y0 + e, q.y1 - e, 0.06, 0.07, M); }
    B.box('c2', 'ceil', 0, W, h, h + 0.02, dC, dB); B.box('c2', 'lead', -T, W + T, h + 0.02, h + 0.3, half - 0.3, dB + 0.24); B.box('c2', 'frames', -T - 0.04, W + T + 0.04, h + 0.14, h + 0.33, dB + 0.24, dB + 0.3); B.box('c2', 'lead', -T - 0.12, W + T + 0.12, ridge - 0.06, ridge + 0.1, half - 0.12, half + 0.12);
    const [M3, len3] = B.slope(D + T + 0.22, -0.1, dB + 0.1, 0.62); B.raw('c2', 'roof', -T - 0.12, W + T + 0.12, 0, len3, 0, 0.08, M3); const [M4, len4] = B.slope(half + 1.0, h + 0.28, half, ridge - 0.02); B.raw('c2', 'roof', -T, W + T, 0, len4, 0, 0.06, M4);
    for (const [x0, x1] of [[-T, -0.001], [W + 0.001, W + T]]) { B.poly(g, 'brick', [[-T, 0], [-T, 0.02], [dC, h], [half + 0.4, h], [half + 0.4, 0]], x0, x1); B.poly(g, 'lead', [[half + 0.4, 0], [half + 0.4, h], [dB + 0.2, h], [dB + 0.2, 0]], x0, x1); B.poly('c2', 'brick', [[dC, h], [half, ridge - 0.04], [half + 0.75, h + 0.3], [half + 0.75, h]], x0, x1); B.poly(g, 'brick', [[dB + 0.2, 0], [dB + 0.2, 0.5], [D + T, 0.02], [D + T, 0]], x0, x1); }
    const cw = -T - 0.02; B.box('c2', 'brick', cw, cw + 0.62, ridge - 0.9, ridge + 1.05, half - 0.55, half + 0.45); B.box('c2', 'stone', cw - 0.05, cw + 0.67, ridge + 1.05, ridge + 1.13, half - 0.6, half + 0.5); for (const d of [half - 0.3, half + 0.2]) B.cyl('c2', 'pot', cw + 0.31, d, ridge + 1.13, ridge + 1.5, 0.12, 0.1, 14); B.box('c2', 'black', -T - 0.12, W + T + 0.12, slopeY(-0.52) - 0.02, slopeY(-0.52) + 0.09, -T - 0.34, -T - 0.2);
  }

  // ---- outside: porch, path, garden and street
  {
    const g = 'site', c = (door.a0 + door.a1) / 2, y = -0.14; B.box(g, 'grass', -40, W + 40, y - 0.2, y - 0.02, -T - 5.2, KD + 45); B.box(g, 'paving', c - 0.75, c + 0.75, y - 0.02, y + 0.005, -T - 5.2, -T); B.box(g, 'paving', -T, W + T, y - 0.02, y + 0.02, KD + T, KD + T + 3); B.box(g, 'paving', -30, W + 30, y - 0.15, y, -T - 7.4, -T - 5.2); B.box(g, 'road', -30, W + 30, y - 0.3, y - 0.1, -T - 16, -T - 7.4); B.box(g, 'stone', -30, W + 30, y - 0.12, y + 0.002, -T - 7.52, -T - 7.4);
    if (s['out.porch']) { const p = 1.05, h = 2.42; for (const x of [c - 0.78, c + 0.78]) { B.box('g0', 'oak', x - 0.06, x + 0.06, -0.14, h, -T - p, -T - p + 0.12); B.box('g0', 'oak', x - 0.05, x + 0.05, h - 0.12, h, -T - p, -T); const [M, L2] = B.slope(-T - p + 0.45, h - 0.12, -T - p + 0.06, h - 0.6); B.raw('g0', 'oak', x - 0.04, x + 0.04, 0, L2, -0.04, 0.04, M); } B.box('g0', 'oak', c - 0.84, c + 0.84, h - 0.13, h, -T - p, -T - p + 0.12); const [M, L3] = B.slope(-T - p - 0.18, h, -T, h + 0.52); B.raw('c0', 'roof', c - 1.02, c + 1.02, 0, L3, 0.04, 0.09, M); B.raw('c0', 'oak', c - 1.0, c + 1.0, 0, L3, 0, 0.04, M); }
    for (const x of [c - 0.98 - (s['out.porch'] ? 0.12 : 0)]) { B.box('g0', 'black', x - 0.06, x + 0.06, 1.72, 2.0, -T - 0.13, -T); B.box('g0', 'bulb', x - 0.045, x + 0.045, 1.75, 1.95, -T - 0.135, -T - 0.02); }
    const fd = -T - 5.05; for (const [x0, x1] of [[-T - 0.6, c - 0.8], [c + 0.8, W + T + 0.6]]) { B.box(g, 'brick', x0, x1, y, 0.5, fd, fd + 0.22); B.box(g, 'stone', x0 - 0.03, x1 + 0.03, 0.5, 0.56, fd - 0.03, fd + 0.25); B.soft(g, 'hedge', x0 + 0.1, x1 - 0.1, y, 1.0, fd + 0.3, fd + 0.85, 0.16); } for (const x of [c - 0.8, c + 0.8]) { B.box(g, 'brick', x - 0.17, x + 0.17, y, 0.95, fd - 0.05, fd + 0.29); B.box(g, 'stone', x - 0.21, x + 0.21, 0.95, 1.03, fd - 0.09, fd + 0.33); B.ball(g, 'bulb', x, 1.16, fd + 0.12, 0.1); }
    for (const [x, d, r] of [[0.5, -0.8, 0.34], [1.5, -0.75, 0.28], [2.5, -0.8, 0.36], [3.5, -0.75, 0.3], [W - 0.1, -0.85, 0.34]]) B.ball(g, 'hedge', x, r * 0.55, d, r, 0.85, 10);
    for (const x of [-T - 0.75, W + T + 0.75]) for (let d = KD + 0.4; d < KD + 12; d += 1.85) { B.box(g, 'fence', x - 0.03, x + 0.03, y, 1.65, d, d + 1.8); B.box(g, 'fence', x - 0.06, x + 0.06, y, 1.75, d - 0.06, d + 0.04); } B.box(g, 'fence', -T - 0.75, W + T + 0.75, y, 1.65, KD + 12, KD + 12.06);
    const tree = (x, d, q) => { const g = 'street'; B.cyl(g, 'bark', x, d, y, 2.6 * q, 0.13 * q, 0.07 * q, 9); for (let i = 0; i < 4; i++) { const a = i * 1.9; B.tube(g, 'bark', [[x, 1.7 * q, d], [x + Math.cos(a) * 0.35 * q, 2.4 * q, d + Math.sin(a) * 0.35 * q], [x + Math.cos(a) * 0.8 * q, 3.1 * q, d + Math.sin(a) * 0.8 * q]], 0.04 * q); }
      for (let i = 0; i < 34; i++) { const a = i * 2.39996, v = i / 33, e = Math.sqrt(1 - (v * 1.7 - 0.8) ** 2 * 0.95) * 1.2 * q * (0.82 + ((i * 7) % 5) * 0.06); B.ball(g, i % 3 ? 'tree' : 'hedge', x + Math.cos(a) * e, (2.15 + v * 2.3) * q, d + Math.sin(a) * e, (0.4 + (i % 4) * 0.07) * q, 0.82, 9); } B.ball(g, 'hedge', x, 3.3 * q, d, 1.0 * q, 1.15, 10); };
    tree(-5.6, -2.6, 1.15); tree(W + 4.6, -2.8, 1.3); tree(-1.9, KD + 9, 1.5); tree(W + 1.6, KD + 8, 1.7); tree(W * 0.5, KD + 11, 1.2); tree(-9, KD + 5, 2); tree(W + 10, KD + 4, 2); tree(-15, -2.4, 1.3); tree(W + 14, -2.6, 1.4);
    // the houses next door, plain so the eye stays on ours
    const nb = (x0, w, hh, k) => { const g = 'street'; const x1 = x0 + w; B.box(g, 'nbrick', x0, x1, y, hh, 0.2, 8.6); const e = hh + 3.1; B.poly(g, 'nroof', [[-0.25, hh], [4.4, e], [9.05, hh]], x0 - 0.15, x1 + 0.15); B.box(g, 'nbrick', x0 + 0.2, x0 + 0.9, hh, e + 0.8, 4, 4.8); for (let f = 0; f < 2; f++) for (let i = 0; i < 3; i++) { const cx = x0 + (w * (i + 0.5)) / 3, yy = f ? hh / 2 + 0.85 : 0.75, on = (i + f * 2 + k) % 3 !== 0; if (!f && i === 2) { B.box(g, 'ndoor', cx - 0.45, cx + 0.45, y, 2.05, 0.15, 0.2); continue; } B.box(g, 'trim', cx - 0.55, cx + 0.55, yy - 0.06, yy + 1.5, 0.15, 0.2); B.box(g, on ? 'nwin' : 'ndark', cx - 0.47, cx - 0.02, yy, yy + 1.42, 0.13, 0.16); B.box(g, on ? 'nwin' : 'ndark', cx + 0.02, cx + 0.47, yy, yy + 1.42, 0.13, 0.16); B.box(g, on ? 'nwin' : 'ndark', cx - 0.45, cx + 0.45, yy, yy + 1.3, 8.6, 8.62); } };
    nb(-9.6, 7.2, 5.7, 0); nb(-17.6, 7.4, 5.9, 1); nb(W + 2.4, 7.2, 5.8, 2); nb(W + 10.2, 7.4, 5.6, 1);
  }
  // Every group is built from its own floor level; the level is added when it is placed.
  return { L, parts: [...B.b.values()] };
}
