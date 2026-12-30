// Prices every option in every room and checks the numbers make sense.
import { ROOMS, OUTSIDE, FIELDS, defaults, fix } from '../src/house/options.js';
import { price, priceText, readSkip } from '../src/house/price.js';
import { PRICES } from '../src/data/prices.mjs';
const errors = [], rooms = [...ROOMS, OUTSIDE]; let n = 0;
for (const [k, v] of Object.entries(PRICES)) if (!(v > 0)) errors.push(`${k} has no price`);
const look = (s, what) => { for (const r of rooms) { const p = price(r.id, s); n++; if (!p.lines.length || p.lines.some((l) => !(l.amount > 100) || !l.name)) errors.push(`${r.id}: bad line with ${what}: ${JSON.stringify(p.lines)}`); if (/NaN|undefined/.test(p.text + priceText(s, r.id))) errors.push(`${r.id}: broken text with ${what}`); } };
look(defaults(), 'the first design');
for (const { key, f } of FIELDS) for (const v of f.type === 'range' ? [f.min, f.max] : f.type === 'toggle' ? [true, false] : f.opts.map((o) => o[0])) look(fix({ ...defaults(), [key]: v }), `${key}=${v}`);
const total = (id, c = {}) => price(id, fix({ ...defaults(), ...c })).total, more = (what, a, b) => { if (!(a > b)) errors.push(`${what} should cost more`); };
more('a longer kitchen', total('kitchen', { kitL: 7 }), total('kitchen')); more('an island', total('kitchen'), total('kitchen', { 'kitchen.island': false })); more('walnut cabinets', total('kitchen', { 'kitchen.wood': 'walnut' }), total('kitchen'));
more('a glass balustrade', total('hall', { 'hall.bal': 'glass' }), total('hall')); more('full panelling', total('living', { 'living.panel': 'full' }), total('living')); more('fluted wardrobes', total('bed', { 'bed.style': 'fluted' }), total('bed'));
const some = price('kitchen', defaults(), readSkip('kitchen-floor.kitchen-top.bad!')); if (some.lines.filter((l) => !l.on).length !== 2) errors.push('leaving out a line does not work'); more('the whole kitchen', total('kitchen'), some.total);
const keys = rooms.flatMap((r) => price(r.id, defaults()).lines.map((l) => l.key)); if (new Set(keys).size !== keys.length) errors.push('two lines share a key');
if (errors.length) { console.error(errors.join('\n')); process.exit(1); }
console.log(`${n} room prices checked`);
if (process.argv.includes('--show')) for (const r of rooms) { const p = price(r.id, defaults()); console.log(`\n${r.name}: ${p.text}`); for (const l of p.lines) console.log(`  ${l.name}: ${l.text}`); console.log(`  Not included: ${p.not.join('; ')}`); }
