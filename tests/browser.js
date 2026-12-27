// Plays in the browser with the mouse: node tests/browser.js [folder for pictures] [width] [height]. Run `bash web/build.sh build/web` before.
const { chromium } = require('playwright'), http = require('http'), fs = require('fs'), path = require('path');
const dir = path.resolve(__dirname, '../build/web'), out = process.argv[2] ?? dir;
const types = { '.mjs': 'text/javascript', '.html': 'text/html', '.wasm': 'application/wasm', '.webp': 'image/webp', '.jpg': 'image/jpeg' };
(async () => {
  const server = http.createServer((q, a) => { const f = path.join(dir, new URL(q.url, 'http://x').pathname); if (!fs.existsSync(f)) { a.writeHead(404); return a.end(); } a.writeHead(200, { 'content-type': types[path.extname(f)] ?? 'text/plain' }); fs.createReadStream(f).pipe(a); }).listen(0);
  const browser = await chromium.launch(), page = await browser.newPage({ viewport: { width: Number(process.argv[3] ?? 1640), height: Number(process.argv[4] ?? 850) }, deviceScaleFactor: 1 }), problems = [];
  page.on('pageerror', e => problems.push(String(e))); page.on('response', r => { if (r.status() >= 400 && !r.url().endsWith('favicon.ico')) problems.push(r.status() + ' ' + r.url()); });
  await page.goto(`http://localhost:${server.address().port}/index.html?bots=1,2,3&viewer=0`);
  await page.waitForFunction(() => window.test, null, { timeout: 20000 });
  const mine = () => page.waitForFunction(() => test.state.is_done() || Number(test.state.game.acting) === 0, null, { timeout: 30000 });
  const targets = () => page.evaluate(() => { const c = document.querySelector('canvas').getBoundingClientRect(), k = c.width / 1616; return test.ctx.targets.filter(t => t.rect && t.rect.width !== 0 && !/^(TDiscs|GameWithEvents)/.test(t.constructor.name)).map(t => { const r = t.rect, v = Array.isArray(r) ? r : [r.x, r.y, r.width ?? r.w, r.height ?? r.h]; return { x: c.x + (v[0] + v[2] / 2) * k, y: c.y + (v[1] + v[3] / 2) * k, w: v[2], name: t.constructor.name }; }); });
  const shot = n => page.waitForTimeout(450).then(() => page.screenshot({ path: `${out}/${n}.png` }));
  const seen = new Set(); let clicks = 0;
  for (let i = 0; i < 400; i++) {
    await mine();
    const s = await page.evaluate(() => { const g = test.state.game, t = g.t; return { done: test.state.is_done(), code: Number(t.act_code), card: Number(t.card), round: Number(t.round), end: test.rl.can_apply(new test.rl.GameEndTurn(), g) }; });
    const names = (await targets()).map(t => t.name).join(), base = s.done ? 'end' : s.end ? 'turn' : s.card === -1 ? 'commit' : 'code' + s.code, kind = base + (base.startsWith('code') ? (/MoveTo|RetreatTo|PickRegion/.test(names) ? '-land' : /UseDisc/.test(names) ? '-army' : '') : '');
    if (!seen.has(kind) || (kind === 'turn' && s.round === 6 && !seen.has('late'))) { if (kind === 'turn' && s.round === 6) seen.add('late'); await shot(seen.has('late') && kind === 'turn' ? 'late' : kind); seen.add(kind); }
    if (s.done) break;
    if (kind === 'turn' && !seen.has('tip')) { seen.add('tip'); const box = await page.evaluate(() => { const c = document.querySelector('canvas').getBoundingClientRect(), t = test.ctx.targets.find(t => t.rect && t.constructor.name.startsWith('TDiscs')).rect; const k = c.width / 1616; return [c.x + (t.x + t.w / 2) * k, c.y + (t.y + t.h / 2) * k]; }); await page.mouse.move(...box); await shot('tip');
      const rows = (await page.evaluate(() => test.ctx.targets.filter(t => t.rect && /^GameWithEvents/.test(t.constructor.name)).map(t => t.rect))).slice(4), k = (await page.evaluate(() => document.querySelector('canvas').getBoundingClientRect().width)) / 1616, left = await page.evaluate(() => { const c = document.querySelector('canvas').getBoundingClientRect(); return [c.x, c.y]; });
      for (let n = 0; n < 3; n++) { const q = rows[n * 5]; await page.mouse.move(left[0] + (q.x + 40) * k, left[1] + (q.y + 12) * k); await shot('action' + n); }
      await page.mouse.move(2, 2); }
    const list = await targets(), before = await page.evaluate(() => test.state.version);
    if (!list.length) throw new Error('Nothing to click: ' + kind);
    const pick = kind === 'turn' && list.length > 1 ? list.filter(t => t.w === 174)[i % Math.max(1, list.filter(t => t.w === 174).length)] ?? list[0] : list[i % list.length];
    await page.mouse.click(pick.x, pick.y); clicks++;
    if (await page.evaluate(() => test.state.version) === before) throw new Error(`Click did nothing: ${kind} ${JSON.stringify(pick)}`);
  }
  const done = await page.evaluate(() => test.state.is_done());
  console.log({ clicks, done, seen: [...seen], problems }); await browser.close(); server.close(); process.exit(problems.length || !done ? 1 : 0);
})().catch(e => { console.error(e); process.exit(1); });
