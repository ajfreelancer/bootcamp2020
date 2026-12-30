// Turns a design into guide prices. The sizes follow the furniture drawn in model.js.
import { PRICES as P, WOOD_EXTRA, FLUTED_EXTRA, range } from '../data/prices.mjs';
import { ROOMS, OUTSIDE, DEPTH, keyOf, defaults, extension, roomSize } from './options.js';

const wood = (v) => (v === 'oak' || v === 'walnut' ? WOOD_EXTRA : 1), style = (v) => (v === 'fluted' ? FLUTED_EXTRA : 1);
const FLOOR = { oak: ['Oak plank floor', P.floorOak], herring: ['Oak herringbone floor', P.floorHerring], walnut: ['Walnut plank floor', P.floorWalnut] };
const STAIR = 15 * 0.225, WALL = 'Taking out the wall, the engineer, the beam and Building Regs';

const list = {
  living(s, add, not) {
    const unit = s['living.unit'], len = unit === 'media' ? s.livL - 0.24 : s.livL - 1.54, look = wood(s['living.wood']) * (unit === 'books' ? 1 : style(s['living.style']));
    add('unit', { alcove: 'Alcove cupboards and shelves', books: 'Fitted bookcases', media: 'Media wall' }[unit], len * { alcove: P.alcove, books: P.bookcase, media: P.media }[unit] * look);
    panels(s['living.panel'], s.livL + 2 * s.livW - 0.83 - (s.openG ? s.livW - 0.7 : 0), s.hG, 3.2, 1, add);
    if (s['living.shutters']) add('shutters', 'Window shutters', 1.92 * (Math.min(2.25, s.hG - 0.2) - 0.6) * P.shutters);
    floor(s['living.floor'], s.livW * s.livL, add, not); if (s.openG) not(WALL); if (unit === 'media') not('The TV'); not('Fireplace work');
  },
  hall(s, add, not) {
    const w = s.W - s.livW - 0.12, steps = Math.ceil((s.hG + 0.3) / 0.193) - 1, finish = s['hall.wood'];
    add('rail', { spindle: 'Handrail, posts and painted spindles', glass: 'Handrail, posts and glass', oak: 'Handrail, posts and oak slats' }[s['hall.bal']], { spindle: P.spindles, glass: P.glass, oak: P.oakSlats }[s['hall.bal']]);
    if (finish === 'oak' || finish === 'walnut') add('treads', `${finish === 'oak' ? 'Oak' : 'Walnut'} treads, ${steps} steps`, steps * P.treads * (finish === 'walnut' ? 1.2 : 1)); else add('treads', `Sanded and painted treads, ${steps} steps`, steps * P.treadsPaint);
    if (s['hall.drawers']) add('under', 'Pull-out storage under the stairs', P.understairs);
    panels(s['hall.panel'], 2 * (w + s.livL) - 2.63 - STAIR, s.hG, STAIR * 0.5, wood(s['hall.pcol']), add);
    floor(s['hall.floor'], w * s.livL - 0.92 * STAIR, add, not); not('The landing and the loft stairs');
  },
  kitchen(s, add, not) {
    const run = s.kitL - 0.06, top = run - 1.22, isle = Math.min(2.9, s.kitL - 2.15), st = style(s['kitchen.style']), hasIsle = s['kitchen.island'] && isle > 1.1;
    add('cabinets', 'Cabinets', run * P.cabinets * wood(s['kitchen.wood']) * st);
    if (hasIsle) add('island', 'Island', isle * P.island * wood(s['kitchen.isle']) * st);
    const [name, rate] = { marble: ['White marble', P.topStone], quartz: ['Quartz', P.topQuartz], oak: ['Oak', P.topOak], black: ['Black stone', P.topStone] }[s['kitchen.top']];
    add('top', `${name} worktop`, (top + (hasIsle ? isle * 1.6 : 0)) * rate);
    if (s['kitchen.upper'] === 'cab') add('upper', 'Wall cabinets', top * P.wallCabinets * wood(s['kitchen.wood']) * st); else add('upper', 'Oak shelves', 2 * top * P.shelf);
    if (s['kitchen.bench']) add('bench', 'Fitted bench seat', (Math.min(2.2, s.kitL - 1.9) + 0.45) * P.bench * wood(s['kitchen.wood']));
    floor(s['kitchen.floor'], s.W * s.kitL, add, not);
    if (extension(s) > 0.05) not('The extension'); if (s.openG) not(WALL); not('Oven, hob, sink and taps'); not('Plumbing and gas');
  },
  bed(s, add, not) {
    add('wardrobe', 'Fitted wardrobes', (s.bedL - 1.11) * P.wardrobe * wood(s['bed.wood']) * style(s['bed.style']));
    const head = s['bed.head'], area = 3.1 * (s.h1 - 0.07); if (head === 'slat') add('head', 'Oak slat wall', area * P.slats); else if (head === 'panel') add('head', 'Panelled wall behind the bed', area * P.panelFull * wood(s['bed.wood']));
    if (s['bed.shutters']) add('shutters', 'Window shutters', 1.92 * (Math.min(2.2, s.h1 - 0.2) - 0.7) * P.shutters);
    floor(s['bed.floor'], (s.W - 2.32) * s.bedL, add, not); if (s.open1) not(WALL); not('The bed');
  },
  dress(s, add, not) {
    const deep = DEPTH - s.bedL - 0.18, m = wood(s['dress.wood']), front = s['dress.front'];
    add('wardrobe', { open: 'Open wardrobes', glass: 'Wardrobes with glass doors', solid: 'Wardrobes with doors' }[front], deep * 1.7 * { open: P.dressOpen, glass: P.dressGlass, solid: P.wardrobe }[front] * m); // one deep wall, one shallow wall
    add('bench', 'Drawer bench under the window', Math.max(0.6, s.dresW - 1.08) * P.bench * m);
    if (s['dress.island'] && s.dresW > 2.9) add('island', 'Drawer island', P.drawerIsland * m);
    floor(s['dress.floor'], s.dresW * (DEPTH - s.bedL - 0.12), add, not); if (s.open1) not(WALL);
  },
  bath(s, add, not) {
    add('vanity', 'Vanity unit', Math.min(1.7, DEPTH - s.bedL - 1.62) * P.vanity * wood(s['bath.wood']) * style(s['bath.style'])); add('boxing', 'Boxing-in behind the toilet', P.boxing * wood(s['bath.wood']));
    floor(s['bath.floor'], (s.W - s.dresW - 0.12) * (DEPTH - s.bedL - 0.12), add, not); not('Wall tiles'); not('Basins, taps and the stone top'); not('Bath, shower and plumbing');
  },
  loft(s, add, not) {
    add('eaves', 'Eaves cupboards and drawers', (s.W - 0.07) * P.eaves * wood(s['loft.wood']) * style(s['loft.style'])); add('desk', 'Fitted desk with drawers', P.desk * wood(s['loft.desk']));
    if (s['loft.books']) add('books', 'Fitted bookcase', (6.6 - Math.max((s.hL + 0.12) / 0.74 - 0.25, 2.55)) * P.bookcase * wood(s['loft.desk']));
    floor(s['loft.floor'], s.W * 6.85 - 2.4, add, not); not('The loft conversion and the roof windows');
  },
  out(s, add, not) { add('door', 'Timber front door, fitted', P.frontDoor * wood(s['out.door'])); if (s['out.porch']) add('porch', 'Oak porch with a slate roof', P.porch); not('Brickwork, windows and outside painting'); },
};
function panels(kind, len, h, openings, m, add) { if (kind !== 'none') add('panel', kind === 'half' ? 'Half-height wall panelling' : 'Full-height wall panelling', m * (kind === 'half' ? len * P.panelHalf : (len * h - openings) * P.panelFull)); }
function floor(kind, area, add, not) { if (FLOOR[kind]) add('floor', FLOOR[kind][0], area * FLOOR[kind][1]); else not('The tiled floor'); }

// "skip" holds the lines a visitor does not want, for example "kitchen-floor".
export function price(id, s, skip = new Set()) {
  const lines = [], not = []; list[id](s, (key, name, amount) => lines.push({ key: `${id}-${key}`, name, amount, text: range(amount), on: !skip.has(`${id}-${key}`) }), (x) => not.push(x));
  if (id !== 'out') not.push('Wall painting and electrics');
  const total = lines.reduce((a, l) => a + (l.on ? l.amount : 0), 0); return { lines, not, total, text: total ? range(total) : 'Nothing chosen' };
}
export const readSkip = (text) => new Set((text || '').split('.').filter((k) => /^[a-z]+-[a-z]+$/.test(k)));
// Guide prices for the enquiry: the room the visitor was in, and every room they changed.
export function priceText(s, room, skip = new Set()) {
  const d = defaults(), rooms = [...ROOMS, OUTSIDE].filter((r) => r.id === room || [...skip].some((k) => k.startsWith(`${r.id}-`)) || r.fields.some((f) => !f.shared && s[keyOf(r, f)] !== d[keyOf(r, f)]));
  return rooms.map((r) => {
    const p = price(r.id, s, skip), q = roomSize(r.id, s), off = p.lines.filter((l) => !l.on).map((l) => l.name.toLowerCase());
    return `${r.name}${q ? ` (${q[0].toFixed(1)} x ${q[1].toFixed(1)} m)` : ''}: ${p.text}\n${p.lines.filter((l) => l.on).map((l) => `- ${l.name}: ${l.text}\n`).join('')}${off.length ? `- Not needed: ${off.join(', ')}\n` : ''}`;
  }).join('\n').trim();
}
