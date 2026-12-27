// Plays in the browser with the mouse: node tests/browser.js [folder for pictures]. Run `bash web/build.sh build/web` before.
const { chromium } = require('playwright'), http = require('http'), fs = require('fs'), path = require('path');
const dir = path.resolve(__dirname, '../build/web'), out = process.argv[2] ?? dir;
const types = { '.mjs': 'text/javascript', '.html': 'text/html', '.wasm': 'application/wasm', '.webp': 'image/webp', '.jpg': 'image/jpeg' };
(async () => {
  const server = http.createServer((q, a) => { const f = path.join(dir, new URL(q.url, 'http://x').pathname); if (!fs.existsSync(f)) { a.writeHead(404); return a.end(); } a.writeHead(200, { 'content-type': types[path.extname(f)] ?? 'text/plain' }); fs.createReadStream(f).pipe(a); }).listen(0);
  const browser = await chromium.launch(), page = await browser.newPage({ viewport: { width: 1560, height: 1120 } }), problems = [];
  page.on('pageerror', e => problems.push(String(e))); page.on('response', r => { if (r.status() >= 400 && !r.url().endsWith('favicon.ico')) problems.push(r.status() + ' ' + r.url()); });
  await page.goto(`http://localhost:${server.address().port}/index.html?bots=1,2,3&viewer=0`);
  await page.waitForFunction(() => window.test, null, { timeout: 20000 });
  const mine = () => page.waitForFunction(() => test.state.is_done() || Number(test.state.game.acting) === 0, null, { timeout: 30000 });
  const targets = () => page.evaluate(() => { const c = document.querySelector('canvas').getBoundingClientRect(); return test.ctx.targets.filter(t => t.rect && t.rect.width !== 0).map(t => { const r = t.rect, v = Array.isArray(r) ? r : [r.x, r.y, r.width ?? r.w, r.height ?? r.h]; return { x: c.x + v[0] + v[2] / 2, y: c.y + v[1] + v[3] / 2, w: v[2], name: t.constructor.name }; }); });
  const shot = n => page.waitForTimeout(450).then(() => page.screenshot({ path: `${out}/${n}.png` }));
  const seen = new Set(); let clicks = 0;
  for (let i = 0; i < 400; i++) {
    await mine();
    const s = await page.evaluate(() => { const g = test.state.game, t = g.t; return { done: test.state.is_done(), code: Number(t.act_code), card: Number(t.card), round: Number(t.round), end: test.rl.can_apply(new test.rl.GameEndTurn(), g) }; });
    const kind = s.done ? 'end' : s.end ? 'turn' : s.card === -1 ? 'commit' : 'code' + s.code;
    if (!seen.has(kind) || (kind === 'turn' && s.round === 6 && !seen.has('late'))) { if (kind === 'turn' && s.round === 6) seen.add('late'); await shot(seen.has('late') && kind === 'turn' ? 'late' : kind); seen.add(kind); }
    if (s.done) break;
    const list = await targets(), before = await page.evaluate(() => test.state.version);
    if (!list.length) throw new Error('Nothing to click: ' + kind);
    const pick = kind === 'turn' && list.length > 1 ? list.filter(t => t.w < 100 && t.w > 50)[i % Math.max(1, list.filter(t => t.w < 100 && t.w > 50).length)] ?? list[0] : list[i % list.length];
    await page.mouse.click(pick.x, pick.y); clicks++;
    if (await page.evaluate(() => test.state.version) === before) throw new Error(`Click did nothing: ${kind} ${JSON.stringify(pick)}`);
  }
  const done = await page.evaluate(() => test.state.is_done());
  console.log({ clicks, done, seen: [...seen], problems }); await browser.close(); server.close(); process.exit(problems.length || !done ? 1 : 0);
})().catch(e => { console.error(e); process.exit(1); });
