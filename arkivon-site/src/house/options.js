// Everything a visitor can change in the 3D house. The panel, the design code and the
// text sent with the contact form are all made from this list.
export const PAINT = {
  white: ['Soft white', '#efece4'], cream: ['Cream', '#e6dac3'], stone: ['Stone', '#cdc3b2'], blush: ['Blush', '#d9b9a6'],
  clay: ['Clay', '#a9694c'], sage: ['Sage', '#94a088'], forest: ['Forest', '#2f4236'], sky: ['Grey blue', '#8fa1ab'],
  navy: ['Navy', '#22303f'], charcoal: ['Charcoal', '#34332f'],
};
const paint = (...k) => k.map((v) => [v, PAINT[v][0], PAINT[v][1]]);
const WALLS = paint('white', 'cream', 'stone', 'blush', 'clay', 'sage', 'sky', 'forest', 'navy', 'charcoal');
const WOOD = [['oak', 'Oak', '#c39a63'], ['walnut', 'Walnut', '#6b452b'], ...paint('white', 'cream', 'sage', 'forest', 'sky', 'navy', 'clay', 'charcoal')];
const FLOORS = [['herring', 'Oak herringbone', '#c09a68'], ['oak', 'Oak planks', '#c8a26e'], ['walnut', 'Walnut planks', '#6d4930'], ['tile', 'Pale stone tiles', '#d5cec1'], ['slate', 'Slate tiles', '#55585a']];
const STYLE = [['shaker', 'Shaker'], ['flat', 'Flat'], ['fluted', 'Fluted']];
const PANEL = [['none', 'None'], ['half', 'Half height'], ['full', 'Full height']];
const HANDLE = [['brass', 'Brass', '#c8a04c'], ['black', 'Black', '#1f1e1c'], ['none', 'No handles', '#ffffff00']];

const wall = (d) => ({ k: 'wall', label: 'Wall colour', type: 'swatch', opts: WALLS, d });
const floor = (d) => ({ k: 'floor', label: 'Floor', type: 'swatch', opts: FLOORS, d });
const wood = (d, label = 'Joinery finish', k = 'wood') => ({ k, label, type: 'swatch', opts: WOOD, d });
const style = (d, label = 'Door style') => ({ k: 'style', label, type: 'choice', opts: STYLE, d });
const panel = (d, label = 'Wall panelling') => ({ k: 'panel', label, type: 'choice', opts: PANEL, d });
const size = (k, label, min, max, d) => ({ k, label, type: 'range', min, max, step: 0.1, d, shared: true });
const yes = (k, label, d, extra = {}) => ({ k, label, type: 'toggle', d, ...extra });
const STRUCT = 'If this wall holds up the floor above, it needs a structural engineer and Building Regs approval. We check that on the visit.';

export const ROOMS = [
  { id: 'living', no: 1, level: 0, name: 'Living room', tag: 'Alcove units and wall panelling', service: 'Alcove units and media walls', fields: [
    { k: 'unit', label: 'Fitted unit', type: 'choice', opts: [['alcove', 'Cupboards and shelves'], ['books', 'Full bookcases'], ['media', 'Media wall']], d: 'alcove' },
    wood('forest', 'Unit finish'), style('shaker'), wall('cream'), floor('herring'), panel('half'), yes('shutters', 'Window shutters', true),
    size('livW', 'Room width', 3.8, 5.1, 4.8), size('livL', 'Room length', 4.8, 5.8, 5), size('hG', 'Ceiling height', 2.3, 3, 2.6),
    yes('openG', 'Open up to the kitchen', false, { shared: true, note: STRUCT }),
  ] },
  { id: 'hall', no: 2, level: 0, name: 'Hall and stairs', tag: 'Staircase, balustrade and storage', service: 'Staircases', fields: [
    { k: 'bal', label: 'Balustrade', type: 'choice', opts: [['spindle', 'Painted spindles'], ['glass', 'Glass'], ['oak', 'Oak slats']], d: 'spindle' },
    { ...wood('oak', 'Treads and handrail'), opts: WOOD.slice(0, 2).concat(paint('white', 'charcoal')) },
    yes('drawers', 'Storage under the stairs', true), panel('half'), wood('sage', 'Panelling colour', 'pcol'), wall('white'), floor('herring'),
    size('livW', 'Living room width', 3.8, 5.1, 4.8), size('hG', 'Ceiling height', 2.3, 3, 2.6),
  ] },
  { id: 'kitchen', no: 3, level: 0, name: 'Kitchen', tag: 'Cabinets, island and bench seat', service: 'Kitchen fitting', fields: [
    wood('sage', 'Cabinets'), wood('oak', 'Island', 'isle'), style('shaker'),
    { k: 'top', label: 'Worktop', type: 'swatch', opts: [['marble', 'White marble', '#eceae6'], ['quartz', 'Pale quartz', '#ddd7cb'], ['oak', 'Oak', '#c39a63'], ['black', 'Black stone', '#2a2a2b']], d: 'marble' },
    { k: 'handle', label: 'Handles', type: 'swatch', opts: HANDLE, d: 'brass' },
    { k: 'upper', label: 'Above the worktop', type: 'choice', opts: [['shelf', 'Oak shelves'], ['cab', 'Wall cabinets']], d: 'shelf' },
    yes('island', 'Island', true), yes('bench', 'Fitted bench seat', true), wall('white'), floor('oak'),
    size('kitL', 'Room length', 3.8, 8, 5.4), size('hG', 'Ceiling height', 2.3, 3, 2.6),
    yes('openG', 'Open up to the living room', false, { shared: true, note: STRUCT }),
  ] },
  { id: 'bed', no: 4, level: 1, name: 'Main bedroom', tag: 'Fitted wardrobes and headboard wall', service: 'Fitted wardrobes', fields: [
    wood('cream', 'Wardrobes'), style('shaker'), { k: 'handle', label: 'Handles', type: 'swatch', opts: HANDLE, d: 'brass' },
    { k: 'head', label: 'Wall behind the bed', type: 'choice', opts: [['none', 'Plain'], ['panel', 'Panelled'], ['slat', 'Oak slats']], d: 'slat' },
    yes('niche', 'Dressing table in the middle', true), wall('blush'), floor('oak'), yes('shutters', 'Window shutters', true),
    size('bedL', 'Room length', 4.8, 5.8, 5), size('h1', 'Ceiling height', 2.3, 3, 2.5),
    yes('open1', 'Open up to the dressing room', false, { shared: true, note: STRUCT }),
  ] },
  { id: 'dress', no: 5, level: 1, name: 'Dressing room', tag: 'Walk-in wardrobe', service: 'Fitted wardrobes', fields: [
    wood('walnut', 'Wardrobes'), { k: 'front', label: 'Fronts', type: 'choice', opts: [['open', 'Open'], ['glass', 'Glass doors'], ['solid', 'Solid doors']], d: 'open' },
    yes('island', 'Drawer island', true), wall('stone'), floor('herring'),
    size('dresW', 'Room width', 3, 4.8, 4.2), size('bedL', 'Bedroom length', 4.8, 5.8, 5), size('h1', 'Ceiling height', 2.3, 3, 2.5),
    yes('open1', 'Open up to the bedroom', false, { shared: true, note: STRUCT }),
  ] },
  { id: 'bath', no: 6, level: 1, name: 'Bathroom', tag: 'Vanity unit and boxing-in', service: 'Bathroom joinery', fields: [
    wood('oak', 'Vanity unit'), style('fluted'),
    { k: 'tile', label: 'Wall tiles', type: 'swatch', opts: paint('white', 'stone', 'blush', 'sage', 'forest', 'navy'), d: 'sage' },
    { k: 'tileH', label: 'Tiled height', type: 'choice', opts: [['half', 'Half height'], ['full', 'Full height']], d: 'half' },
    wall('white'), { ...floor('tile'), opts: FLOORS.slice(3).concat(FLOORS.slice(1, 3)) },
    size('dresW', 'Dressing room width', 3, 4.8, 4.2), size('h1', 'Ceiling height', 2.3, 3, 2.5),
  ] },
  { id: 'loft', no: 7, level: 2, name: 'Loft room', tag: 'Eaves storage, desk and bookcase', service: 'Loft and eaves storage', fields: [
    wood('white', 'Eaves storage'), style('shaker'), wood('oak', 'Desk and bookcase', 'desk'), yes('books', 'Fitted bookcase', true),
    wall('white'), floor('oak'), size('hL', 'Ceiling height', 2.2, 2.7, 2.4),
  ] },
];
export const OUTSIDE = { id: 'out', name: 'Outside', tag: 'Front door, porch and windows', fields: [
  { k: 'brick', label: 'Walls', type: 'swatch', opts: [['stock', 'London stock brick', '#a98a5c'], ['red', 'Red brick', '#8f4a36'], ['paint', 'White painted', '#e9e6df']], d: 'stock' },
  wood('forest', 'Front door', 'door'),
  { k: 'frames', label: 'Window frames', type: 'swatch', opts: paint('white', 'sage', 'charcoal'), d: 'white' },
  yes('porch', 'Oak porch', true), size('W', 'House width', 6.8, 9, 7.4),
] };

const ALL = [OUTSIDE, ...ROOMS];
export const keyOf = (room, f) => (f.shared ? f.k : `${room.id}.${f.k}`);
export const FIELDS = [];
for (const r of ALL) for (const f of r.fields) { const key = keyOf(r, f); if (!FIELDS.some((x) => x.key === key)) FIELDS.push({ key, f, r }); }
export const defaults = () => Object.fromEntries(FIELDS.map(({ key, f }) => [key, f.d]));

// Keeps the plan possible when one size changes another.
export function fix(s) {
  s.livW = Math.min(s.livW, s.W - 2.2);
  s.dresW = Math.min(s.dresW, s.W - 2.4);
  s.kitL = Math.max(s.kitL, DEPTH - s.livL - 0.12);
  return s;
}
export const DEPTH = 9; // the original house, front to back, inside
export const extension = (s) => Math.max(0, s.livL + 0.12 + s.kitL - DEPTH);
export function roomSize(id, s) {
  return { living: [s.livW, s.livL], hall: [s.W - s.livW - 0.12, s.livL], kitchen: [s.W, s.kitL], bed: [s.W - 2.32, s.bedL],
    dress: [s.dresW, DEPTH - s.bedL - 0.12], bath: [s.W - s.dresW - 0.12, DEPTH - s.bedL - 0.12], loft: [s.W, DEPTH - 2.15] }[id];
}

// A short code for one design: two characters for a size, one for everything else.
export function encode(s) {
  return '1' + FIELDS.map(({ key, f }) => (f.type === 'range' ? Math.round((s[key] - f.min) / f.step).toString(36).padStart(2, '0')
    : f.type === 'toggle' ? (s[key] ? '1' : '0') : f.opts.findIndex((o) => o[0] === s[key]).toString(36))).join('');
}
export function decode(code) {
  const s = defaults(); let i = 1;
  if (!/^1[0-9a-z]+$/.test(code || '') || code.length !== encode(s).length) return null;
  for (const { key, f } of FIELDS) {
    const n = parseInt(code.slice(i, i += f.type === 'range' ? 2 : 1), 36);
    if (f.type === 'range') s[key] = Math.min(f.max, Math.max(f.min, +(f.min + n * f.step).toFixed(2)));
    else if (f.type === 'toggle') s[key] = n === 1;
    else s[key] = (f.opts[n] || f.opts[0])[0];
  }
  return fix(s);
}
export const show = (f, v) => (f.type === 'range' ? `${v.toFixed(1)} m` : f.type === 'toggle' ? (v ? 'Yes' : 'No') : f.opts.find((o) => o[0] === v)[1]);

// Plain text for the enquiry: only what the visitor changed.
export function summary(s) {
  const d = defaults(), seen = new Set(), out = [];
  for (const r of ALL) {
    const lines = r.fields.filter((f) => { const k = keyOf(r, f); if (seen.has(k) || s[k] === d[k]) return false; seen.add(k); return true; }).map((f) => `${f.label}: ${show(f, s[keyOf(r, f)])}`);
    if (lines.length) out.push(`${r.name}: ${lines.join('. ')}.`);
  }
  return out.join('\n');
}
