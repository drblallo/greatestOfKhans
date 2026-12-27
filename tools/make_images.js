// Makes the pictures of the game from the drawings in docs: node tools/make_images.js
// images/steppe.jpg is the part of the map that part one uses. src/ui.rl has the same numbers.
const { chromium } = require('playwright'), fs = require('fs'), path = require('path');
const root = path.resolve(__dirname, '..'), WIDE = 2914, HIGH = 1315, BOARD = 3340;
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
  const file = f => 'file://' + root + '/docs/' + f, S = 3000 / WIDE;
  if (!process.argv.includes('--cards')) await shot(`<img src="${file('map/board-regions.svg')}" style="width:${BOARD * S}px;display:block">`, 3000, Math.round(HIGH * S), root + '/images/steppe.jpg', 'jpeg');
  for (const k of [...kinds, 'back']) await shot(`<img src="${file(`cards/svg/${k}.svg`)}" style="width:500px;display:block">`, 500, 698, `${root}/images/cards/${k}.webp`);
  for (const k of kinds) if (fs.existsSync(`${root}/docs/cards/tokens/${k}.svg`)) await shot(`<img src="${file(`cards/tokens/${k}.svg`)}" style="width:112px;display:block">`, 112, 112, `${root}/images/tokens/${k}.webp`);
  await browser.close();
})();
