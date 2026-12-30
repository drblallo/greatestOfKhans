// Makes the pictures of the game from the drawings in docs: node tools/make_images.js
// The map can be zoomed to four times its size on the screen, so what lies on it is drawn that large.
// images/board.jpg is the board with regions as it was drawn. images/steppe.jpg is the whole map in its frame, with the lands darker that part one doesn't use.
const { chromium } = require('playwright'), fs = require('fs'), path = require('path');
const root = path.resolve(__dirname, '..'), CUT = { x: 0, y: 0, wide: 3340, high: 2015 }, BOARD = 3340, TALL = 2015;      // tools/make_board.py has the same cut
const kinds = [...fs.readFileSync(root + '/src/cards_data.rl', 'utf8').split('fun card_file')[1].split('fun card_text')[0].matchAll(/return "([^"]+)"s/g)].map(m => m[1]);
(async () => {
  const browser = await chromium.launch(), page = await browser.newPage({ deviceScaleFactor: 1 });
  const shot = async (html, w, h, out, type) => {
    await page.setViewportSize({ width: w, height: h });
    await page.goto('file://' + root + '/docs/brief.md'); await page.setContent(`<body style="margin:0;background:transparent;overflow:hidden">${html}`);
    await page.evaluate(() => Promise.all([...document.images].map(i => i.decode())));
    fs.mkdirSync(path.dirname(out), { recursive: true });
    if (type == 'jpeg') return page.screenshot({ path: out, type, quality: 86 });
    const png = (await page.screenshot({ omitBackground: true })).toString('base64');       // Playwright can't write WebP, the browser can
    const webp = await page.evaluate(async p => { const i = new Image(); i.src = 'data:image/png;base64,' + p; await i.decode(); const c = document.createElement('canvas'); c.width = i.width; c.height = i.height; c.getContext('2d').drawImage(i, 0, 0); return c.toDataURL('image/webp', .88).split(',')[1]; }, png);
    fs.writeFileSync(out, Buffer.from(webp, 'base64'));
  };
  const file = f => 'file://' + root + '/docs/' + f, WIDE = 5484, S = WIDE / CUT.wide, shapes = JSON.parse(fs.readFileSync(root + '/docs/map/outlines.json')), open = JSON.parse(fs.readFileSync(root + '/docs/map/regions.json')).filter(q => q.realm == 'steppe').map(q => shapes[q.id]);
  const LEGEND = 'M110 1322H862V1350H830V1866H862V1890H110V1866H140V1350H110Z';      // stays bright
  const lines = open.map(p => 'M' + p.map(c => c.join(' ')).join('L') + 'Z').join('');
  if (!process.argv.includes('--cards')) await shot(`<div style="position:absolute;left:${-CUT.x * S}px;top:${-CUT.y * S}px;width:${BOARD * S}px;height:${TALL * S}px"><img src="${file('map/board-regions.svg')}" style="width:100%;position:absolute;filter:brightness(1.07) saturate(1.08)">
    <svg viewBox="0 0 ${BOARD} ${TALL}" style="position:absolute;width:100%"><path fill-rule="evenodd" fill="#14201b" opacity=".62" d="M105 105H3235V1910H105Z${lines}${LEGEND}"/></svg></div>`, WIDE, Math.round(CUT.high * S), root + '/images/steppe.jpg', 'jpeg');
  if (!process.argv.includes('--cards')) await shot(`<img src="${file('map/board-regions.svg')}" style="width:3200px;display:block">`, 3200, 1930, root + '/images/board.jpg', 'jpeg');
  const some = async (from, to, w, h, wide) => { for (const k of fs.readdirSync(`${root}/docs/cards/${from}`).map(f => f.slice(0, -4))) if (from != 'screen' ? kinds.includes(k) : k != 'cover') await shot(`<img src="${file(`cards/${from}/${k}.svg`)}" style="width:${wide?.[k] ?? w}px;display:block">`, wide?.[k] ?? w, h(k), `${root}/images/${to}/${k}.webp`); };
  const size = k => { const m = fs.readFileSync(`${root}/docs/cards/screen/${k}.svg`, 'utf8').match(/width="(\d+)" height="(\d+)"/); return [+m[1], +m[2]]; };
  for (const k of [...kinds, 'back']) await shot(`<img src="${file(`cards/svg/${k}.svg`)}" style="width:440px;display:block">`, 440, 615, `${root}/images/cards/${k}.webp`);
  await some('hand', 'hand', 608, () => 464);
  await some('tokens', 'tokens', 144, () => 144);
  for (const k of fs.readdirSync(root + '/docs/cards/screen').map(f => f.slice(0, -4))) {
    const [w, h] = size(k), W = k == 'cover' ? 1600 : k == 'pile' ? 128 : Math.round(w * 2 / 3);
    await shot(`<img src="${file(`cards/screen/${k}.svg`)}" style="width:${W}px;display:block">`, W, Math.round(h * W / w), k == 'cover' ? root + '/images/cover.jpg' : `${root}/images/screen/${k}.webp`, k == 'cover' ? 'jpeg' : undefined);
  }
  await browser.close();
})();
