// The choice among the cards of a fallen khan, with the mouse: node tests/fallen.js [folder for pictures] [width] [height]. Run `bash web/build.sh build/web` before.
const { chromium } = require('playwright'), http = require('http'), fs = require('fs'), path = require('path');
const dir = path.resolve(__dirname, '../build/web'), out = process.argv[2] ?? dir;
const types = { '.mjs': 'text/javascript', '.html': 'text/html', '.wasm': 'application/wasm', '.webp': 'image/webp', '.jpg': 'image/jpeg', '.ttf': 'font/ttf' };
(async () => {
  const server = http.createServer((q, a) => { const f = path.join(dir, new URL(q.url, 'http://x').pathname); if (!fs.existsSync(f)) { a.writeHead(404); return a.end(); } a.writeHead(200, { 'content-type': types[path.extname(f)] ?? 'text/plain' }); fs.createReadStream(f).pipe(a); }).listen(0);
  const browser = await chromium.launch(), page = await browser.newPage({ viewport: { width: Number(process.argv[3] ?? 1640), height: Number(process.argv[4] ?? 850) } }), problems = [];
  page.on('pageerror', e => problems.push(String(e))); page.on('response', r => { if (r.status() >= 400 && !r.url().endsWith('favicon.ico')) problems.push(r.status() + ' ' + r.url()); });
  const left = () => page.evaluate(() => { const { rl, state } = test, g = state.game, kinds = []; for (let k = 4; k < 63; k++) { const a = new rl.GameKeepCard(); a.kind.value = k; if (rl.can_apply(a, g)) kinds.push(k); } return { kinds, choosing: rl.can_apply(new rl.GameKeepNoMore(), g), silver: g.t.players ? String(rl.prompt(g)) : '' }; });
  const spots = () => page.evaluate(() => { const c = document.querySelector('canvas').getBoundingClientRect(), k = c.width / 1616; return test.ctx.targets.filter(t => t.rect).map(t => { const r = test.placeOf(t); return { x: c.x + (r.x + r.w / 2) * k, y: c.y + (r.y + r.h / 2) * k, w: r.w, h: r.h, mine: test.hit(test.ctx, [r.x + r.w / 2, r.y + r.h / 2], 1, test.state)[0] === t, name: t.constructor.name }; }); });
  // Bots play until somebody may choose among many cards.
  let found = false;
  for (let game = 0; game < 25 && !found; game++) {
    await page.goto(`http://localhost:${server.address().port}/index.html`); await page.waitForFunction(() => window.test, null, { timeout: 20000 });
    found = await page.evaluate(async () => { const { rl, state } = test, end = new rl.GameKeepNoMore(); state.before_step = null; // nothing is shown while the bots hurry
      for (let n = 0; n < 1500 && !state.is_done(); n++) {
        for (let w = 0; Number(state.game.acting) < 0 && w < 200 && !state.is_done(); w++) await new Promise(r => setTimeout(r, 5));
        if (state.is_done()) break;
        if (rl.can_apply(end, state.game)) { let kinds = 0; for (let k = 4; k < 63; k++) if (Number(rl.fallen_count(state.game.t, k))) kinds++; if (kinds >= 4) return true; }
        state.step(rl.bot_warlord(state.game.clone(), Number(state.game.acting), n * 7 % 1000)); test.ctx.redraw(); }
      return false; });
  }
  if (!found) throw new Error('No khan fell with 4 kinds of cards');
  await page.waitForTimeout(700); await page.screenshot({ path: `${out}/fallen.png` });
  const before = await left(), cards = (await spots()).filter(t => t.w === 228 && t.h === 174);
  if (cards.length !== before.kinds.length || !cards.every(t => t.mine)) throw new Error(`${cards.length} cards to click for ${before.kinds.length}`);
  await page.mouse.click(cards[0].x, cards[0].y); await page.waitForTimeout(700); await page.screenshot({ path: `${out}/fallen-kept.png` });
  const after = await left(); if (after.silver === before.silver) throw new Error('Nothing was kept');
  if (after.choosing) { const b = (await spots()).filter(t => t.mine && t.w !== 228 && t.h < 60); await page.mouse.click(b[b.length - 1].x, b[b.length - 1].y); await page.waitForTimeout(300); if ((await left()).choosing) throw new Error('The button does not end the choice'); }
  console.log({ before, after, problems }); await browser.close(); server.close(); process.exit(problems.length ? 1 : 0);
})().catch(e => { console.error(e); process.exit(1); });
