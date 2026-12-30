// All surfaces are drawn in the browser, so there are no picture files to download.
import * as THREE from 'three';
const rand = (s) => () => (s = (s * 16807) % 2147483647) / 2147483647;
const canvas = (w, h) => Object.assign(document.createElement('canvas'), { width: w, height: h });
const rgb = (h) => [parseInt(h.slice(1, 3), 16), parseInt(h.slice(3, 5), 16), parseInt(h.slice(5, 7), 16)];

// Smooth noise that repeats after px, py, so tiles have no seam.
function noise(seed, px, py) {
  const r = rand(seed), g = Float32Array.from({ length: px * py }, r), f = (t) => t * t * (3 - 2 * t);
  return (x, y) => {
    const xi = Math.floor(x), yi = Math.floor(y), u = f(x - xi), v = f(y - yi);
    const a = ((xi % px) + px) % px, b = (a + 1) % px, c = (((yi % py) + py) % py) * px, d = ((((yi + 1) % py) + py) % py) * px;
    return (g[c + a] * (1 - u) + g[c + b] * u) * (1 - v) + (g[d + a] * (1 - u) + g[d + b] * u) * v;
  };
}
function pixels(w, h, fn) {
  const c = canvas(w, h), x = c.getContext('2d'), im = x.createImageData(w, h);
  for (let j = 0, i = 0; j < h; j++) for (let k = 0; k < w; k++, i += 4) { const p = fn(k / w, j / h); im.data[i] = p[0]; im.data[i + 1] = p[1]; im.data[i + 2] = p[2]; im.data[i + 3] = 255; }
  x.putImageData(im, 0, 0); return c;
}
function tex(c, w, h, { colour = true, rot = 0 } = {}) {
  const t = new THREE.CanvasTexture(c);
  t.wrapS = t.wrapT = THREE.RepeatWrapping; t.repeat.set(1 / w, 1 / h); t.rotation = rot; t.anisotropy = 8;
  if (colour) t.colorSpace = THREE.SRGBColorSpace;
  return t;
}
function grain(light, dark, seed, w = 512, h = 1024) {
  const A = rgb(light), B = rgb(dark), warp = noise(seed, 3, 2), wide = noise(seed + 1, 9, 2), fine = noise(seed + 2, 170, 7), pore = noise(seed + 3, 256, 40);
  return pixels(w, h, (u, v) => {
    const ring = 0.5 + 0.5 * Math.sin(2 * Math.PI * (u * 7 + warp(u * 3, v * 2) * 3.4 + wide(u * 9, v * 2) * 0.8));
    let k = 0.1 + Math.pow(ring, 2.2) * 0.34 + fine(u * 170, v * 7) * 0.34 + wide(u * 9 + 4, v * 2) * 0.16;
    if (pore(u * 256, v * 40) > 0.86) k += 0.16;
    return [0, 1, 2].map((i) => A[i] + (B[i] - A[i]) * Math.min(1, k));
  });
}
function planks(src, boards, len, seed) { // len rows of boards, joints staggered
  const S = 1024, c = canvas(S, S), x = c.getContext('2d'), r = rand(seed), bw = S / boards, bh = S / len;
  const b = canvas(S, S), y = b.getContext('2d'); y.fillStyle = '#fff'; y.fillRect(0, 0, S, S); y.fillStyle = '#000';
  for (let i = 0; i < boards; i++) {
    const off = r() * bh;
    for (let j = -1; j < len; j++) {
      const top = off + j * bh, sx = r() * (src.width - bw * 0.5), sy = r() * (src.height - bh * 0.5), tone = r();
      for (const t of [top, top + S]) { // drawn twice, so the tile repeats without a seam
        if (t > S || t + bh < 0 || (j >= 0 && t >= S)) continue;
        x.drawImage(src, sx, sy, bw * 0.5, bh * 0.5, i * bw, t, bw, bh);
        x.fillStyle = tone > 0.5 ? `rgba(255,236,205,${(tone - 0.5) * 0.24})` : `rgba(40,20,5,${(0.5 - tone) * 0.3})`; x.fillRect(i * bw, t, bw, bh);
        x.fillStyle = 'rgba(30,16,6,.55)'; x.fillRect(i * bw, t, bw, 2); y.fillRect(i * bw, t, bw, 3);
      }
    }
    x.fillStyle = 'rgba(30,16,6,.5)'; x.fillRect(i * bw, 0, 2, S); y.fillRect(i * bw, 0, 3, S);
  }
  return [c, b];
}
function herringbone(src, n, seed) {
  const S = 1024, u = S / (2 * n), c = canvas(S, S), x = c.getContext('2d'), b = canvas(S, S), y = b.getContext('2d'), r = rand(seed);
  y.fillStyle = '#fff'; y.fillRect(0, 0, S, S); y.strokeStyle = '#000'; y.lineWidth = 3; x.lineWidth = 2; x.strokeStyle = 'rgba(30,16,6,.55)';
  const put = (px, py, up) => {
    const sx = r() * (src.width - 70), sy = r() * (src.height - 400), tone = r();
    for (const ox of [0, -S]) for (const oy of [0, -S]) {
      x.save(); x.translate(px * u + ox, py * u + oy); if (!up) { x.translate(n * u, 0); x.rotate(Math.PI / 2); }
      x.drawImage(src, sx, sy, 64, 64 * n, 0, 0, u, n * u);
      x.fillStyle = tone > 0.5 ? `rgba(255,236,205,${(tone - 0.5) * 0.3})` : `rgba(40,20,5,${(0.5 - tone) * 0.36})`; x.fillRect(0, 0, u, n * u); x.strokeRect(0, 0, u, n * u); x.restore();
      y.save(); y.translate(px * u + ox, py * u + oy); if (!up) { y.translate(n * u, 0); y.rotate(Math.PI / 2); } y.strokeRect(0, 0, u, n * u); y.restore();
    }
  };
  for (let i = 0; i < 2 * n; i++) { put(i, i, false); put(i, (i + 1) % (2 * n), true); }
  return [c, b];
}
function tiles(cols, rows, joint, base, vary, grout, seed, { stagger = 0, speck = 0 } = {}) {
  const S = 1024, c = canvas(S, S), x = c.getContext('2d'), b = canvas(S, S), y = b.getContext('2d'), r = rand(seed), w = S / cols, h = S / rows;
  x.fillStyle = grout; x.fillRect(0, 0, S, S); y.fillStyle = '#000'; y.fillRect(0, 0, S, S); y.fillStyle = '#fff';
  const [R, G, B] = rgb(base);
  for (let j = 0; j < rows; j++) for (let i = 0; i < cols; i++) {
    const t = (r() - 0.5) * vary, q = (r() - 0.5) * vary * 0.4, ox = (j % 2) * stagger * w;
    x.fillStyle = `rgb(${R + t + q},${G + t},${B + t - q})`;
    for (const o of [0, -S]) { x.fillRect(i * w + ox + o + joint / 2, j * h + joint / 2, w - joint, h - joint); y.fillRect(i * w + ox + o + joint / 2, j * h + joint / 2, w - joint, h - joint); }
  }
  if (speck) for (let i = 0; i < 9000; i++) { x.fillStyle = r() > 0.5 ? `rgba(0,0,0,${r() * speck})` : `rgba(255,255,255,${r() * speck * 0.7})`; const s = 1 + r() * 4; x.fillRect(r() * S, r() * S, s, s); }
  return [c, b];
}
// rest() gives the page a moment between two textures.
export async function makeTextures(rest) {
  const oak = grain('#d6b27e', '#8f6335', 11), walnut = grain('#8a6040', '#38200f', 29);
  const T = {}, set = (k, c, w, h, o) => { T[k] = tex(c, w, h, o); }, two = (k, [c, b], w, h, o) => { set(k, c, w, h, o); set(`${k}B`, b, w, h, { ...o, colour: false }); };
  await rest(); set('oak', oak, 0.75, 1.5); await rest(); set('walnut', walnut, 0.75, 1.5);
  await rest(); two('floor.oak', planks(oak, 8, 1, 3), 1.52, 1.9); await rest(); two('floor.walnut', planks(walnut, 8, 1, 5), 1.52, 1.9);
  await rest(); two('floor.herring', herringbone(oak, 5, 7), 0.95, 0.95, { rot: Math.PI / 4 });
  await rest(); two('floor.tile', tiles(2, 2, 7, '#d8d1c4', 10, '#a59c8d', 13, { speck: 0.05 }), 1.6, 1.6); await rest(); two('floor.slate', tiles(2, 2, 7, '#5a5d5f', 16, '#3a3c3d', 17, { speck: 0.09 }), 1.6, 1.6);
  await rest(); two('brick.stock', tiles(6, 18, 9, '#ab8c5f', 60, '#b3a890', 19, { stagger: 0.5, speck: 0.16 }), 1.35, 1.35);
  await rest(); two('brick.red', tiles(6, 18, 9, '#93503b', 52, '#a99c8a', 23, { stagger: 0.5, speck: 0.16 }), 1.35, 1.35);
  await rest(); two('brick.paint', tiles(6, 18, 9, '#ebe8e1', 7, '#dedad1', 31, { stagger: 0.5, speck: 0.03 }), 1.35, 1.35);
  await rest(); two('roof', tiles(5, 8, 6, '#4c5157', 30, '#25282c', 37, { stagger: 0.5, speck: 0.1 }), 1.5, 1.6);
  await rest(); two('wallTile', tiles(5, 5, 9, '#ffffff', 16, '#e2ddd3', 41), 0.6, 0.6);
  await rest(); two('paving', tiles(3, 5, 10, '#a49a8a', 26, '#6f675b', 43, { stagger: 0.5, speck: 0.08 }), 2.1, 2.1);
  const n1 = noise(51, 5, 5), n2 = noise(52, 11, 11), n3 = noise(53, 64, 64), n4 = noise(54, 200, 200);
  await rest(); set('marble', pixels(512, 512, (u, v) => {
    const w = n1(u * 5, v * 5) * 0.55 + n2(u * 11, v * 11) * 0.2, vein = (k, o) => Math.pow(1 - Math.abs(Math.sin(Math.PI * (k * u + 2 * v + w * 1.5 + o))), 22), t = (vein(1, 0.2) * 62 + vein(3, 0.7) * 26) * (0.25 + n1(u * 5 + 2, v * 5) * 1.1) + n1(u * 5 + 3, v * 5 + 1) * 12;
    return [240 - t, 238 - t, 233 - t * 0.92];
  }), 1.6, 1.6);
  await rest(); set('fabric', pixels(256, 256, (u, v) => { const t = 205 + n4(u * 200, v * 200) * 50 + ((Math.floor(u * 128) + Math.floor(v * 128)) % 2) * -14; return [t, t, t]; }), 0.35, 0.35);
  await rest(); set('plaster', pixels(256, 256, (u, v) => { const t = 170 + n3(u * 64, v * 64) * 60 + n2(u * 11, v * 11) * 25; return [t, t, t]; }), 1.2, 1.2, { colour: false });
  await rest(); set('grass', pixels(512, 512, (u, v) => { const t = n4(u * 200, v * 200) * 46 + n2(u * 11, v * 11) * 26; return [44 + t * 0.7, 62 + t, 32 + t * 0.4]; }), 3, 3);
  await rest(); set('road', pixels(256, 256, (u, v) => { const t = 50 + n4(u * 200, v * 200) * 26; return [t, t, t + 3]; }), 2, 2);
  // Soft shading for corners and under furniture
  const g = canvas(4, 64), gx = g.getContext('2d'), gr = gx.createLinearGradient(0, 0, 0, 64); gr.addColorStop(0, '#fff'); gr.addColorStop(0.35, '#6a6a6a'); gr.addColorStop(1, '#000'); gx.fillStyle = gr; gx.fillRect(0, 0, 4, 64);
  T.edge = new THREE.CanvasTexture(g);
  const soft = (a) => { const k = Math.min(1, Math.max(0, (0.5 - Math.abs(a - 0.5)) / 0.42)); return k * k * (3 - 2 * k); };
  T.blob = new THREE.CanvasTexture(pixels(128, 128, (u, v) => { const t = soft(u) * soft(v) * 255; return [t, t, t]; }));
  await rest(); set('foliage', pixels(256, 256, (u, v) => { const t = 105 + n3(u * 64, v * 64) * 110 + n2(u * 11, v * 11) * 60; return [t, t, t * 0.9]; }), 0.35, 0.35);
  return T;
}
