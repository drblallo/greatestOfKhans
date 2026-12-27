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
  const targets = () => page.evaluate(() => { const c = document.querySelector('canvas').getBoundingClientRect(), k = c.width / 1616; return test.ctx.targets.filter(t => t.rect && t.rect.width !== 0 && !/^(TDiscs|GameWithEvents|ListWithEvents)/.test(t.constructor.name)).filter(t => { const r = test.placeOf(t); return test.hit(test.ctx, [r.x + r.w / 2, r.y + r.h / 2], 1, test.state)[0] === t; }).map(t => { const r = test.placeOf(t), v = [r.x, r.y, r.w, r.h]; return { x: c.x + (v[0] + v[2] / 2) * k, y: c.y + (v[1] + v[3] / 2) * k, w: v[2], h: v[3], name: t.constructor.name }; }).filter(t => t.w > 4); });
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
    // Zoom into the map, around something that can be clicked if there is one. The clicks after that are made while zoomed in.
    if ((base === 'turn' && !seen.has('zoom')) || (kind.endsWith('-land') && !seen.has('zoom-land'))) {
      const name = base === 'turn' ? 'zoom' : 'zoom-land'; seen.add(name);
      const view = () => page.evaluate(() => { const v = test.viewsOf(test.ctx)[0], c = document.querySelector('canvas').getBoundingClientRect(), k = c.width / 1616; return { x: c.x + (v.x + v.w / 2) * k, y: c.y + (v.y + v.h / 2) * k, closer: v.closer, farther: v.farther, moves: v.moves }; });
      const v = await view(), land = name === 'zoom-land' ? (await targets())[0] : v; if (v.farther) throw new Error('All of the map shows at first');
      await page.mouse.move(land.x, land.y); for (let n = 0; n < 6; n++) await page.mouse.wheel(0, -240);
      await page.waitForTimeout(200); const near = await view(); if (!near.farther || !near.moves) throw new Error('The wheel does not zoom');
      await shot(name);
      if (name === 'zoom') {
        const version = await page.evaluate(() => test.state.version), at = () => page.evaluate(() => JSON.stringify(test.ctx.views[0].now)), was = await at();
        await page.mouse.move(v.x, v.y); await page.mouse.down(); await page.mouse.move(v.x + 60, v.y + 30, { steps: 4 }); await page.mouse.move(v.x + 160, v.y + 60, { steps: 4 }); await page.mouse.up();
        if (await at() === was || await page.evaluate(() => test.state.version) !== version) throw new Error('Dragging has to move the map, and nothing else');
        await page.evaluate(() => { test.ctx.views[0].reset(); test.ctx.redraw(); });
      }
    }
    // What lies on the map covers it: no click on the panel, the bar or a card reaches a region, a disc or the mouse text of one behind it.
    if (kind.endsWith('-land')) {
      const through = await page.evaluate(() => { const bad = [], on = (x, y) => { const spot = test.ctx.targets.findLast(t => { const r = test.placeOf(t); return t.buttons.includes(1) && x >= r.x && y >= r.y && x < r.x + r.w && y < r.y + r.h; }), got = test.hit(test.ctx, [x, y], 1, test.state)[0]; if (!got || (/Region|MoveTo|RetreatTo|Scout|Disc|Pick/.test(got.constructor.name))) bad.push([x, y, got?.constructor.name ?? 'nothing', spot?.constructor.name]); if (got) kinds.add(got.constructor.name); }, kinds = new Set();
        for (let y = 60; y < 830; y += 30) for (let x = 1245; x < 1605; x += 30) on(x, y); for (let x = 15; x < 1600; x += 30) on(x, 25); return bad.length ? bad : [...kinds].filter(k => k !== 'ListWithEvents' && !/^Button|^Legal|Buttons?/.test(k)); });
      if (through.length) throw new Error('Clicks go through: ' + JSON.stringify(through.slice(0, 5)));
      seen.add('covered');
    }
    const list = await targets(), before = await page.evaluate(() => test.state.version);
    if (!list.length) throw new Error('Nothing to click: ' + kind);
    const zoomed = seen.has('zoom-land') && !seen.has('zoom-done'); if (zoomed) seen.add('zoom-done');
    const whole = list.filter(t => Math.abs(t.w - t.h) < 1 && t.w >= Math.max(...list.map(o => o.w)) - 1);      // not cut off by the edge of the map
    const pick = zoomed ? whole[0] : kind === 'turn' && list.length > 1 ? list.filter(t => t.w === 174)[i % Math.max(1, list.filter(t => t.w === 174).length)] ?? list[0] : list[i % list.length];
    await page.mouse.click(pick.x, pick.y); clicks++;
    if (await page.evaluate(() => test.state.version) === before) throw new Error(`Click did nothing: ${kind} ${JSON.stringify(pick)}`);
    if (zoomed) await page.evaluate(() => { test.ctx.views[0].reset(); test.ctx.redraw(); });
  }
  const done = await page.evaluate(() => test.state.is_done());
  console.log({ clicks, done, seen: [...seen], problems }); await browser.close(); server.close(); process.exit(problems.length || !done ? 1 : 0);
})().catch(e => { console.error(e); process.exit(1); });
