"""Makes the pictures of the game from the drawings in docs: python tools/make_images.py [--cards]
Chromium turns them into pictures. Install it once with: python -m playwright install chromium

The map can be zoomed to four times its size on the screen, so what lies on it is drawn that large. images/board.jpg is the board
with regions as it was drawn. images/steppe.jpg is the same, with the lands darker that part one doesn't use."""
import base64, json, re, sys
from pathlib import Path
from playwright.sync_api import Error, sync_playwright

ROOT = Path(__file__).resolve().parents[1]; DOCS, IMAGES = ROOT / "docs", ROOT / "images"
WIDE, HIGH = 3340, 2015; STEPPE = 5484          # the size of the map, all of it, as in tools/make_board.py, and its width in pixels
KINDS = re.findall(r'return "([^"]+)"s', (ROOT / "src/cards_data.rl").read_text(encoding="utf-8").split("fun card_file")[1].split("fun card_text")[0])
TO_WEBP = """async p => { const i = new Image(); i.src = 'data:image/png;base64,' + p; await i.decode(); const c = document.createElement('canvas');
    c.width = i.width; c.height = i.height; c.getContext('2d').drawImage(i, 0, 0); return c.toDataURL('image/webp', .88).split(',')[1]; }"""
url = lambda f: (DOCS / f).as_uri()
names = lambda folder: sorted(f.stem for f in (DOCS / "cards" / folder).glob("*.svg"))

def shot(page, html, w, h, out):
    page.set_viewport_size({"width": w, "height": h}); page.goto(url("brief.md"))          # a page from a file may show other files
    page.set_content(f'<body style="margin:0;background:transparent;overflow:hidden">{html}')
    page.evaluate("() => Promise.all([...document.images].map(i => i.decode()))"); out.parent.mkdir(parents=True, exist_ok=True)
    if out.suffix == ".jpg": page.screenshot(path=out, type="jpeg", quality=86); return
    png = base64.b64encode(page.screenshot(omit_background=True)).decode()               # Playwright can't write WebP, the browser can
    out.write_bytes(base64.b64decode(page.evaluate(TO_WEBP, png)))
def drawing(page, file, w, h, out): shot(page, f'<img src="{url(file)}" style="width:{w}px;display:block">', w, h, out)

def maps(page):
    shapes = json.loads((DOCS / "map/outlines.json").read_text()); regions = json.loads((DOCS / "map/regions.json").read_text(encoding="utf-8"))
    lines = "".join("M" + "L".join(f"{x} {y}" for x, y in shapes[q["id"]]) + "Z" for q in regions if q["realm"] == "steppe")
    legend = "M110 1322H862V1350H830V1866H862V1890H110V1866H140V1350H110Z"               # stays bright
    drawing(page, "map/board-regions.svg", 3200, 1930, IMAGES / "board.jpg")
    k = STEPPE / WIDE
    shot(page, f'''<div style="position:absolute;left:0;top:0;width:{STEPPE}px;height:{HIGH * k}px"><img src="{url("map/board-regions.svg")}" style="width:100%;position:absolute;filter:brightness(1.07) saturate(1.08)">
    <svg viewBox="0 0 {WIDE} {HIGH}" style="position:absolute;width:100%"><path fill-rule="evenodd" fill="#14201b" opacity=".62" d="M105 105H3235V1910H105Z{lines}{legend}"/></svg></div>''', STEPPE, int(HIGH * k + .5), IMAGES / "steppe.jpg")

def cards(page):
    for k in [*KINDS, "back"]: drawing(page, f"cards/svg/{k}.svg", 440, 615, IMAGES / f"cards/{k}.webp")
    for folder, w, h in (("hand", 608, 464), ("tokens", 144, 144)):
        for k in names(folder):
            if k in KINDS: drawing(page, f"cards/{folder}/{k}.svg", w, h, IMAGES / folder / f"{k}.webp")
    for k in names("screen"):
        w, h = map(int, re.search(r'width="(\d+)" height="(\d+)"', (DOCS / f"cards/screen/{k}.svg").read_text(encoding="utf-8")).groups())
        wide = {"cover": 1600, "pile": 128}.get(k, int(w * 2 / 3 + .5))
        drawing(page, f"cards/screen/{k}.svg", wide, int(h * wide / w + .5), IMAGES / ("cover.jpg" if k == "cover" else f"screen/{k}.webp"))

with sync_playwright() as p:
    try: browser = p.chromium.launch()
    except Error as e: sys.exit(f"{e}\n\nIf Chromium is missing, run once: python -m playwright install chromium")
    page = browser.new_page()
    if "--cards" not in sys.argv: maps(page)
    cards(page); browser.close()
