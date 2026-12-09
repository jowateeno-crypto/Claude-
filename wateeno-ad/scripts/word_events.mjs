// Dumps window.EVENTS plus one event per word reveal (word0, word1, …) into events.json, and the word list into words.json.
//   node word_events.mjs <page.html> <events.json> <words.json>
import { createRequire } from 'node:module';
const req = createRequire(import.meta.url); let chromium; try { ({ chromium } = req('playwright')); } catch { ({ chromium } = req('/opt/node22/lib/node_modules/playwright')); }
import { createServer } from 'node:http'; import { readFileSync, writeFileSync, existsSync, statSync } from 'node:fs'; import { resolve, dirname, join, basename } from 'node:path';
const [pg, evOut, wOut] = process.argv.slice(2), ROOT = dirname(resolve(pg));
const s = createServer((q, r) => { const p = join(ROOT, decodeURIComponent(q.url.split('?')[0])); if (!existsSync(p) || statSync(p).isDirectory()) { r.writeHead(404); return r.end(); } r.end(readFileSync(p)); });
await new Promise(r => s.listen(0, '127.0.0.1', r)); const b = await chromium.launch({ args: ['--disable-gpu', '--no-sandbox'] }); const page = await b.newPage();
await page.goto(`http://127.0.0.1:${s.address().port}/${basename(pg)}?t=0`); await page.evaluate(() => window.ready);
const words = await page.evaluate(() => window.wordEvents()), evs = await page.evaluate(() => window.EVENTS);
words.forEach((w, i) => evs.push({ name: 'word' + i, t: w.t }));
writeFileSync(evOut, JSON.stringify(evs)); writeFileSync(wOut, JSON.stringify(words, null, 0));
console.log(evs.length, 'events,', words.length, 'word reveals'); await b.close(); s.close();
