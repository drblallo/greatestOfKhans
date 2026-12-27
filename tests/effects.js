// Plays whole matches with the warlord bot and checks what is shown after each move: that every kind of effect comes up,
// that all of it is over in time, and that nothing on the screen stops working meanwhile.
//   node tests/effects.js
const { chromium } = require('playwright'), http = require('http'), fs = require('fs'), path = require('path');
const dir = path.join(__dirname, '..', 'build', 'web');
const types = { '.mjs': 'text/javascript', '.html': 'text/html', '.wasm': 'application/wasm', '.webp': 'image/webp', '.jpg': 'image/jpeg', '.ttf': 'font/ttf' };
const LOOKS = ['disc there', 'disc back', 'arrow', 'trail', 'clash', 'arrival', 'note', 'turned up', 'played card', 'big note'];
(async () => {
  const server = http.createServer((q, a) => {
    const f = path.join(dir, new URL(q.url, 'http://x').pathname);
    if (!fs.existsSync(f)) { a.writeHead(404); return a.end(); }
    a.writeHead(200, { 'content-type': types[path.extname(f)] ?? 'text/plain' }); fs.createReadStream(f).pipe(a);
  }).listen(0);
  const browser = await chromium.launch(), page = await browser.newPage({ viewport: { width: 1640, height: 850 } }), errors = [];
  page.on('pageerror', e => errors.push(String(e)));
  const seen = new Set();
  let moves = 0, slowest = 0;
  const end = Date.now() + 40000;
  while (Date.now() < end && (seen.size < LOOKS.length || moves < 800)) {
    await page.goto(`http://localhost:${server.address().port}/index.html`);
    await page.waitForFunction(() => window.test, null, { timeout: 20000 });
    const result = await page.evaluate(async (until) => {
      const { rl, state, ctx } = window.test, looks = new Set(), wrong = [];
      let now = 1e6, round = 0, moves = 0, slowest = 0;
      ctx.clock.now = () => now;
      const playing = () => ctx.animations.flatMap(a => a.playing ?? []).filter(p => p.value?.look !== undefined);   // not the gliding discs
      const wait = ms => new Promise(r => setTimeout(r, ms));
      const checkRound = () => {
        if (Number(state.game.t.round) > round) {
          round = Number(state.game.t.round);
          if (!playing().some(p => Number(p.value.look) === 9 && String(p.value.text) === `Round ${round}`)) wrong.push(`round ${round} begins unseen`);
        }
      };
      while (!state.is_done() && moves < 400 && Date.now() < until) {
        checkRound();
        if (Number(state.game.acting) < 0) { ctx.redraw(); await wait(4); continue; }
        const move = rl.bot_warlord(state.game.clone(), Number(state.game.acting), moves % 1000), g = state.game;
        const attack = move.kind === 'GameAttack', card = move.kind === 'GamePlayCard', t = performance.now();
        const wanted = Number(rl.on_map(g, move).size()) + Number(rl.beside_map(g, move).size());
        state.step(move);
        slowest = Math.max(slowest, performance.now() - t);
        const mine = playing().filter(p => p.start === now).map(p => p.value), kinds = mine.map(e => Number(e.look));
        if (mine.length < wanted) wrong.push(`${move.kind} shows ${mine.length} of ${wanted} effects: its animation is missing in src/ui.rl`);
        kinds.forEach(k => looks.add(k)); moves++;
        // each effect has exactly one look, fits in the moment, and says something if it is a note
        for (const e of mine) {
          const is = ['is_disc', 'is_arrow', 'is_trail', 'is_clash', 'is_arrival', 'is_note', 'is_played'].filter(f => rl[f](e));
          if (is.length !== ([7, 9].includes(Number(e.look)) ? 0 : 1)) wrong.push(`look ${e.look} is ${is}`);
          if (Number(e.wait) + Number(e.time) > 2600) wrong.push(`look ${e.look} lasts too long`);
          if ([6, 7, 9].includes(Number(e.look)) && String(e.text) === '') wrong.push(`look ${e.look} without text`);
        }
        if (attack && !kinds.includes(4)) wrong.push('an attack without a clash');
        if (attack && !kinds.includes(6)) wrong.push('an attack without its result');
        if (card && !kinds.includes(8)) wrong.push('a card that is not shown');
        ctx.redraw(); await wait(2);
        checkRound();
        if (moves % 5 === 0) { now += 2601; ctx.redraw(); await wait(40); if (playing().length) wrong.push('still playing'); }
        else now += 300;
      }
      return { looks: [...looks], wrong: [...new Set(wrong)], moves, slowest };
    }, end);
    result.looks.forEach(k => seen.add(k)); errors.push(...result.wrong); moves += result.moves; slowest = Math.max(slowest, result.slowest);
  }
  LOOKS.forEach((name, i) => { if (!seen.has(i)) errors.push(`never seen: ${name}`); });
  console.log(`${moves} moves, the slowest took ${slowest.toFixed(0)} ms`);
  await browser.close(); server.close();
  if (errors.length) { console.error(errors.join('\n')); process.exit(1); }
  console.log('effects: ok');
})().catch(e => { console.error(e); process.exit(1); });
