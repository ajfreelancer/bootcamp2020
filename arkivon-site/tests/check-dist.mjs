// Checks the finished build: noindex, titles, headings, links, pictures, JSON-LD and settings.
import { readdir, readFile, stat } from 'node:fs/promises';
import site from '../site.config.mjs';
const dist = new URL('../dist/', import.meta.url).pathname;
const files = (await readdir(dist, { recursive: true, withFileTypes: true })).filter((f) => f.isFile()).map((f) => `${f.parentPath}/${f.name}`.replace(/\/+/g, '/'));
const pages = files.filter((f) => f.endsWith('.html'));
const errors = [], titles = new Map(), descs = new Map(), html = new Map();
for (const p of pages) html.set(p.slice(dist.length), await readFile(p, 'utf8'));
const exists = async (p) => stat(p).then((s) => s.isFile(), () => false);
for (const [name, h] of html) {
  const bad = (m) => errors.push(`${name}: ${m}`);
  const robots = /<meta name="robots" content="noindex">/.test(h);
  const hidden = site.noindex || /^(404|thank-you\/index)\.html$/.test(name);
  if (robots !== hidden) bad(`noindex is ${robots}, it should be ${hidden}`);
  const title = h.match(/<title>(.*?)<\/title>/)?.[1], desc = h.match(/<meta name="description" content="(.*?)"/)?.[1];
  if (!title) bad('no title'); if (!desc) bad('no description');
  if (titles.has(title)) bad(`same title as ${titles.get(title)}`); titles.set(title, name);
  if (descs.has(desc)) bad(`same description as ${descs.get(desc)}`); descs.set(desc, name);
  if (title?.replace(/&amp;/g, '&').length > 70) bad(`title is ${title.length} characters`);
  if (desc?.replace(/&#?\w+;/g, "'").length > 175) bad(`description is ${desc.length} characters`);
  if ((h.match(/<h1[\s>]/g) || []).length !== 1) bad('needs exactly one h1');
  if (/<img(?![^>]*\salt)/.test(h)) bad('picture without alt');
  if (/arkivongroup\.co\.uk(?!["<])/.test(h.replace(/info@arkivongroup\.co\.uk/g, '')) || /href="https?:\/\/(www\.)?arkivongroup/.test(h)) bad('links to the live business site');
  if (site.useTestBusiness && /arkivon|omar\b|alosh|willesden, nw10|136 high|690740/i.test(h)) bad('shows real business details in test mode');
  if (site.useTestBusiness !== h.includes('class="test-note"')) bad('test line is wrong');
  if (site.runBy && !(h.includes(site.runBy) && h.includes(site.companyNumber))) bad('does not say which company runs the site');
  if (site.runBy && /sample street|nw99|made.up|test website|omar\b|alosh|690740|arkivongroup\.co\.uk/i.test(h)) bad('has made-up or private details');
  if (/href="tel:/.test(h)) bad('has a call link');
  if (/whatsapp|wa\.me/i.test(h)) bad('still mentions WhatsApp');
  if (/%%|undefined|\[object|\bTODO\b|lorem/i.test(h.replace(/<style[\s\S]*?<\/style>/g, ''))) bad('leftover placeholder');
  for (const m of h.matchAll(/<script type="application\/ld\+json">([\s\S]*?)<\/script>/g)) { try { JSON.parse(m[1]); } catch { bad('broken JSON-LD'); } }
  const refs = [...h.matchAll(/(?:href|src|action)="(\/[^"]*)"/g)].map((m) => m[1]);
  for (const m of h.matchAll(/srcset="([^"]*)"/g)) refs.push(...m[1].split(',').map((x) => x.trim().split(' ')[0]));
  for (const r of new Set(refs)) {
    const [path, hash] = r.replace(/&#38;|&amp;/g, '&').split('#');
    const clean = decodeURI(path.split('?')[0]);
    const target = clean.endsWith('/') ? `${clean.slice(1)}index.html` : clean.slice(1);
    if (!(await exists(dist + target))) bad(`broken link ${r}`);
    else if (hash && !new RegExp(`id="${hash}"`).test(html.get(target) || '')) bad(`missing section ${r}`);
  }
}
// Search engines treat near-copies as spam, so every area page needs its own text.
const plain = (h) => h.match(/<main[\s\S]*<\/main>/)[0].replace(/<(script|style|dl)[\s\S]*?<\/\1>/g, ' ').replace(/<[^>]+>/g, ' ').replace(/&#?\w+;/g, ' ').toLowerCase().match(/[a-z0-9]+/g);
const west = [...html].filter(([n]) => /^west-london\/.+\/index\.html$/.test(n)).map(([n, h]) => { const w = plain(h); return { n, words: w.length, set: new Set(w.map((_, i) => w.slice(i, i + 5).join(' '))) }; });
let most = 0;
for (const a of west) { if (a.words < 500) errors.push(`${a.n}: only ${a.words} words`); for (const b of west) if (a.n < b.n) { const same = [...a.set].filter((x) => b.set.has(x)).length / Math.min(a.set.size, b.set.size); most = Math.max(most, same); if (same > 0.35) errors.push(`${a.n} and ${b.n} share ${Math.round(same * 100)}% of their text`); } }
console.log(`${west.length} West London pages, ${Math.min(...west.map((a) => a.words))} to ${Math.max(...west.map((a) => a.words))} words, at most ${Math.round(most * 100)}% shared text`);
// Every page needs a link from another page, and every page below Home needs breadcrumb data.
for (const [name, h] of html) {
  if (/^(index|404|thank-you\/index)\.html$/.test(name)) continue;
  const path = `/${name.replace(/index\.html$/, '')}`;
  if (![...html].some(([n, o]) => n !== name && o.match(/<main[\s\S]*<\/main>/)?.[0].includes(`href="${path}`)) && name !== 'privacy/index.html') errors.push(`${name}: no page links to it in its text`);
  if (!h.includes('"BreadcrumbList"')) errors.push(`${name}: no breadcrumb data`);
}
if (site.useTestBusiness && [...html.values()].some((h) => h.includes('HomeAndConstructionBusiness'))) errors.push('a made-up business is described to Google as a real one');
const robotsTxt = await readFile(`${dist}robots.txt`, 'utf8');
if (/^Disallow:[ \t]*\S/m.test(robotsTxt)) errors.push('robots.txt blocks pages');
if (site.noindex) { if (await exists(`${dist}sitemap.xml`)) errors.push('sitemap made in test mode'); } else {
  const listed = [...(await readFile(`${dist}sitemap.xml`, 'utf8')).matchAll(/<loc>https:\/\/([^/]+)\/(.*?)<\/loc>/g)].map(([, d, p]) => { if (d !== site.domain) errors.push(`sitemap has the wrong domain ${d}`); return `${p}index.html`; });
  for (const [name, h] of html) if (listed.includes(name) === h.includes('content="noindex"')) errors.push(`${name}: sitemap and noindex do not agree`);
  if (!robotsTxt.includes(`Sitemap: https://${site.domain}/sitemap.xml`)) errors.push('robots.txt does not name the sitemap');
  if (/X-Robots-Tag/.test(await readFile(`${dist}.htaccess`, 'utf8'))) errors.push('.htaccess still hides the site');
  console.log(`${listed.length} pages in the sitemap`);
}
const php = await readFile(`${dist}send.php`, 'utf8');
if (/%%/.test(php)) errors.push('send.php has unfilled settings');
// The enquiry inbox may appear in send.php only, because visitors can read every other file.
const inbox = php.match(/FORM_TO\s*=\s*'([^']+)'/)?.[1] || '';
if (!/^[^\s@]+@[^\s@]+\.[^\s@]+$/.test(inbox)) errors.push('send.php has no inbox for enquiries');
if (inbox !== site.email) for (const f of files) if (/\.(html|js|css|xml|txt|svg)$/.test(f) && (await readFile(f, 'utf8')).toLowerCase().includes(inbox.toLowerCase())) errors.push(`${f.slice(dist.length)} shows the private inbox`);
if (site.useTestBusiness && /arkivon/i.test(php)) errors.push('send.php still uses the real business');
if (!(await exists(`${dist}.htaccess`))) errors.push('.htaccess is missing');
const size = (await Promise.all(files.map((f) => stat(f)))).reduce((a, s) => a + s.size, 0);
console.log(`${pages.length} pages, ${files.length} files, ${(size / 1e6).toFixed(1)} MB`);
if (errors.length) { console.error(errors.join('\n')); process.exit(1); }
console.log('All checks passed');
