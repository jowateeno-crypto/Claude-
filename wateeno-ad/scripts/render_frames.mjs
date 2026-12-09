// Resumable parallel frame renderer: node render_frames.mjs <page.html> <outDir> <fps> <workers> [from] [to]
// Each worker owns every Nth frame; finished frames are skipped on re-run. Encode afterwards with ffmpeg.
import { createRequire } from 'node:module';
const req = createRequire(import.meta.url); let chromium; try { ({ chromium } = req('playwright')); } catch { ({ chromium } = req('/opt/node22/lib/node_modules/playwright')); }
import { createServer } from 'node:http';
import { readFileSync, writeFileSync, existsSync, statSync, mkdirSync } from 'node:fs';
import { resolve, dirname, join, extname, basename } from 'node:path';
const [pageArg, outDir, fpsA = '30', wA = '3', fromA, toA] = process.argv.slice(2);
const page = resolve(pageArg), ROOT = dirname(page), FPS = +fpsA, NW = +wA; mkdirSync(outDir, { recursive: true });
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.png': 'image/png', '.jpg': 'image/jpeg', '.webp': 'image/webp', '.woff2': 'font/woff2' };
const server = createServer((q, r) => { const p = join(ROOT, decodeURIComponent(q.url.split('?')[0])); if (!p.startsWith(ROOT) || !existsSync(p) || statSync(p).isDirectory()) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'Content-Type': TYPES[extname(p)] || 'application/octet-stream' }); r.end(readFileSync(p)); });
await new Promise(r => server.listen(0, '127.0.0.1', r)); const URL0 = `http://127.0.0.1:${server.address().port}/${basename(page)}`;
const browser = await chromium.launch({ args: ['--disable-gpu', '--no-sandbox'] });
const p0 = await browser.newPage(); await p0.goto(URL0 + '?t=0'); await p0.waitForFunction(() => window.ready); await p0.evaluate(() => window.ready);
const total = await p0.evaluate(() => window.TOTAL); await p0.close();
const N = Math.round(total * FPS), from = +(fromA ?? 0), to = +(toA ?? N); const t0 = Date.now(); let done = 0;
async function worker(k) {
  const pg = await browser.newPage(); await pg.goto(URL0 + '?t=0'); await pg.evaluate(() => window.ready);
  for (let f = from + k; f < to; f += NW) {
    const fn = join(outDir, String(f).padStart(5, '0') + '.jpg'); if (existsSync(fn)) continue;
    const b64 = await Promise.race([pg.evaluate(async t => { await window.renderAt(t); return document.getElementById('c').toDataURL('image/jpeg', 0.94).split(',')[1]; }, f / FPS),
      new Promise((_, no) => setTimeout(() => no(new Error('timeout at frame ' + f)), 60000))]);
    writeFileSync(fn, Buffer.from(b64, 'base64')); done++;
    if (done % 60 === 0) console.log(`${done} frames, ${((Date.now() - t0) / done).toFixed(0)} ms/frame avg, last ${f}`);
  }
}
await Promise.all(Array.from({ length: NW }, (_, k) => worker(k)));
console.log('DONE', N, 'frames'); await browser.close(); server.close();
