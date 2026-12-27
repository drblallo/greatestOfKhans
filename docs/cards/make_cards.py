"""Draws a picture of every card from cards.csv. Usage: python make_cards.py ../../build/map-data [card ids]
Writes svg/<id>.svg, tokens/<id>.svg for generals, and list.md. Text is drawn as outlines and never textured."""
import csv, json, os, random, re, sys, zlib
import figures as F
from figures import add, path, oval, n, INK, GOLD
from matplotlib.font_manager import FontProperties
from matplotlib.ft2font import FT2Font, Kerning
from matplotlib.path import Path as MP
from matplotlib.textpath import TextPath

HERE = os.path.dirname(os.path.abspath(__file__)); DATA = sys.argv[1]; W, H = 630, 880     # a card of 63 by 88 mm
CAPS, ROMAN, ITALIC, KAI = (os.path.join(DATA, f) for f in ("MarcellusSC_400Regular.ttf", "Marcellus_400Regular.ttf", "Alegreya_500Medium_Italic.ttf", "LXGWWenKaiTC_700Bold.ttf"))
# Colour, and the name of the people in Chinese histories
ORIGIN = dict(mongol=("Mongol", "#1f5a78", "蒙古"), merkit=("Merkit", "#5c4a86", "篾兒乞"), tatar=("Tatar", "#a5642a", "塔塔兒"), kereyit=("Kereyit", "#a23b2c", "克烈"), naiman=("Naiman", "#2f6a50", "乃蠻"),
              onggirat=("Onggirat", "#b0627a", "弘吉剌"), onggut=("Önggüt", "#5f7078", "汪古"), forest=("Forest Peoples", "#4f6a2a", "林木中"), uighur=("Uighur", "#2b7f7c", "畏兀兒"), tangut=("Tangut", "#8c7a24", "唐兀"),
              khitan=("Khitan", "#6e4a30", "契丹"), jurchen=("Jurchen", "#7a2348", "女真"), han=("Han", "#3f4a55", "漢"), none=("", "#6a5a48", ""))
FT, DEFS = {}, {}
def advance(f, c, nxt):
    ft = FT.setdefault(f, FT2Font(f)); ft.set_size(100, 72); a = ft.load_char(ord(c)).linearHoriAdvance / 65536
    return (a + (ft.get_kerning(ft.get_char_index(ord(c)), ft.get_char_index(ord(nxt)), Kerning.UNFITTED) / 64 if nxt else 0)) / 100
def width(s, f, size, track=0): return sum(advance(f, c, s[i + 1:i + 2]) * size + track for i, c in enumerate(s)) - track
def text(s, x, y, f, size, fill=INK, anchor="middle", track=0, most=0):
    s = re.sub(r'"(?=\w)', "“", s).replace('"', "”").replace("'", "’")
    if most and width(s, f, size, track) > most: size *= most / width(s, f, size, track)
    x -= {"start": 0, "middle": .5, "end": 1}[anchor] * width(s, f, size, track); d = ""
    for i, c in enumerate(s):
        if c != " ":
            k = DEFS.setdefault((f, c), None)
            if k is None:
                q = ""
                for v, code in TextPath((0, 0), c, size=500, prop=FontProperties(fname=f)).iter_segments(): q += "Z" if code == MP.CLOSEPOLY else {MP.MOVETO: "M", MP.LINETO: "L", MP.CURVE3: "Q", MP.CURVE4: "C"}[code] + " ".join(f"{a:.0f} {-b:.0f}" for a, b in zip(v[::2], v[1::2]))
                DEFS[(f, c)] = q
            d += f'<path transform="translate({n(x)} {n(y)}) scale({size/500:.4f})" d="{DEFS[(f, c)]}"/>'
        x += advance(f, c, s[i + 1:i + 2]) * size + track
    add(f'<g class="text" fill="{fill}">{d}</g>')
def wrap(s, f, size, most):
    rows, row = [], ""
    for w in s.split():
        if row and width(row + " " + w, f, size) > most: rows.append(row); row = w
        else: row = (row + " " + w).strip()
    return rows + [row]
def paragraph(s, y, f, size, most, room, lead=1.24, fill=INK):
    """Centred text, made smaller until it fits in the room. Returns where it ends."""
    while len(q := wrap(s, f, size, most)) * size * lead > room: size -= .5
    for i, r in enumerate(q): text(r, W / 2, y + size + i * size * lead, f, size, fill)
    return y + len(q) * size * lead
def gradient(k, *stops): return f'<linearGradient id="{k}" x1="0" y1="0" x2="0" y2="1">' + "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops) + "</linearGradient>"
STYLE = (gradient("sky", (0, "#d9b574"), (1, "#edd6a2")) + gradient("sky-night", (0, "#3b4a63"), (1, "#a89c86")) + gradient("ground", (0, "#cdb676"), (.35, "#b9a45f"), (1, "#a98a4c")) + gradient("dune", (0, "#e0b46c"), (1, "#c98f48"))
         + gradient("h-blue", (0, "#1f5790"), (.5, "#3c84a0"), (.8, "#a9a566"), (1, "#d6a45c")) + gradient("h-green", (0, "#2f7d68"), (.5, "#6a9f72"), (.8, "#b9a860"), (1, "#d6a45c")) + gradient("h-far", (0, "#8fa79a"), (.7, "#cdbd86"), (1, "#e2c88e")) + gradient("h-sand", (0, "#cf9a50"), (1, "#e2bd7a")) + gradient("paper", (0, "#f0dfb4"), (1, "#e3c98f"))
         + '<pattern id="lamellar" width="9" height="11" patternUnits="userSpaceOnUse"><rect width="9" height="11" fill="#59606a"/><path d="M.6 0V8Q4.500 12 8.400 8V0Z" fill="#8b949a" stroke="#2c2f35" stroke-width=".9"/><path d="M2.600 1.500V6" stroke="#c6ccce" stroke-width="1.100"/><circle cx="5.600" cy="3" r=".8" fill="#8a2f23"/></pattern>'
         # silk: fine threads across and along, and slow stains
         + '<filter id="silk" x="0" y="0" width="1" height="1" color-interpolation-filters="sRGB"><feTurbulence type="fractalNoise" baseFrequency=".05 .85" numOctaves="2" seed="4" result="a"/><feColorMatrix in="a" values="0 0 0 0 .25  0 0 0 0 .15  0 0 0 0 .05  .9 0 0 0 -.34" result="weft"/><feTurbulence type="fractalNoise" baseFrequency=".8 .04" numOctaves="2" seed="9" result="b"/><feColorMatrix in="b" values="0 0 0 0 1  0 0 0 0 .93  0 0 0 0 .75  .8 0 0 0 -.34" result="warp"/><feMerge><feMergeNode in="weft"/><feMergeNode in="warp"/></feMerge></filter>')
def seal(x, y, s, colour):
    """The name of the people in Chinese characters, as a seal."""
    h = 18 + 27 * len(s); add(f'<rect x="{n(x-19)}" y="{n(y)}" width="38" height="{h}" rx="5" fill="{colour}" stroke="#f0dfb4" stroke-width="2.500"/>')
    for i, c in enumerate(s): text(c, x, y + 32 + 27 * i, KAI, 26, "#f6e9c8")
def icon(k, x, y):
    if k == "strength":
        for sg in (1, -1): add(f'<g transform="translate({x} {y}) rotate({sg*42})">'); path("M-3.500 14L-2.500 -22L1 -30L4 -22L3.500 14Z", "#dfe3e1", INK, 1.7); path("M-10 14h20", "none", GOLD, 4.6); path("M0 15v11", "none", "#6a3b1e", 5.6); add("</g>")
    elif k == "price": path(f"M{x-25} {y-9}Q{x-13} {y-2} {x-11} {y-5}Q{x} {y-17} {x+11} {y-5}Q{x+13} {y-2} {x+25} {y-9}Q{x+22} {y+15} {x} {y+16}Q{x-22} {y+15} {x-25} {y-9}Z", "#d3d8d6", INK, 2); path(f"M{x-19} {y}Q{x} {y+9} {x+19} {y}", "none", "#fff", 2, 'opacity=".8"')
NAMES = dict(move="Move {}", attack="Attack +{}", shoot="Shoot +{}", buy="Buy {}", force="Force +{}", pillage="Pillage {}", rest="Rest {}", gain="Gain {}")
def sign(k, x, y):
    """A small picture for each action."""
    add(f'<g transform="translate({n(x)} {n(y)})" stroke-linejoin="round" stroke-linecap="round">')
    if k == "move": path("M-24 7Q-6 -13 11 -3L7 -13L27 1L6 14L9 6Q-4 -1 -20 15Z", "#3c84a0", INK, 1.8)
    elif k == "attack": add('<g transform="scale(.82)">'); icon("strength", 0, 2); add("</g>")
    elif k == "shoot": path("M-9 -21Q17 -13 12 0Q17 13 -9 21", "none", INK, 6); path("M-9 -21Q17 -13 12 0Q17 13 -9 21", "none", "#a5552b", 3.4); path("M-9 -21L-15 0L-9 21M-23 0H20", "none", INK, 1.6); path("M18 -5L29 0L18 5Z", F.IRON, INK, 1.3)
    elif k == "buy": add('<g transform="scale(.9)">'); icon("price", 0, 0); add("</g>")
    elif k == "force": path("M-20 -15H20V15H-20Z", "#a87443", INK, 2); path("M0 -15V15", "none", INK, 1.6); oval(0, 0, 8, 8, "#3a2a1a", 1.8); oval(-13.5, 0, 3.4, 3.4, "#3a2a1a", 1); oval(13.5, 0, 3.4, 3.4, "#3a2a1a", 1)
    elif k == "pillage": path("M-14 17C-25 2 -9 -4 -9 -19C2 -14 2 -6 3 -2C7 -5 7 -10 6 -14C18 -4 22 8 13 17Z", "#d9682c", INK, 1.8); path("M-6 17C-10 8 -1 5 0 -2C7 5 9 11 5 17Z", "#f0c75a")
    elif k == "rest": path("M-22 15V1Q0 -5 22 1V15Q0 18 -22 15Z", F.FELT, INK, 1.8); path("M-25 2Q-14 -11 -5 -15H5Q14 -11 25 2Q0 -5 -25 2Z", F.shade(F.FELT, .92), INK, 1.8); path("M-5 16V4H5V16Z", "#8a2f23", INK, 1.3)
    elif k == "gain": oval(0, 0, 18, 18, "#c8962e", 2); oval(0, 0, 13, 13, "none", 1); path("M-5 -5H5V5H-5Z", "#3a2a1a", INK, 1.2)
    add("</g>")
def disc(x, y, r, colour): oval(x, y, r, r, GOLD, 2.4); oval(x, y, r - 5, r - 5, colour, 1.6)
def finish(file, w, h):
    s = "".join(F.out); F.out.clear()
    with open(file, "w", encoding="utf-8") as f: f.write(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}"><defs>{STYLE}</defs>{s}</svg>\n')

regions = {q["id"]: q for q in json.load(open(os.path.join(HERE, "../map/regions.json"), encoding="utf-8"))}
rows = [q for q in csv.DictReader(open(os.path.join(HERE, "cards.csv"), encoding="utf-8")) if not sys.argv[2:] or q["id"] in sys.argv[2:]]
for k in ("svg", "tokens"): os.makedirs(os.path.join(HERE, k), exist_ok=True)
for q in rows:
    general = q["kind"] == "general"; people, colour, chars = ORIGIN[q["origin"]]; place = regions[q["home"]]
    art = {a.partition("=")[0]: a.partition("=")[2] for a in q["art"].split()}
    if not general and len(art.get("robe", "")) == 6: art["robe"] = "#" + art["robe"]
    def picture(w, h): random.seed(zlib.crc32(q["id"].encode())); (F.portrait if general else F.scene)(dict(art), place["ground"], w, h, colour)
    ax, ay, aw, ah = 34, 108, W - 68, 390 if q["actions"] else 424
    add(f'<clipPath id="art"><rect width="{aw}" height="{ah}" rx="6"/></clipPath><rect width="{W}" height="{H}" rx="30" fill="{F.shade(colour, .62)}"/><rect x="9" y="9" width="{W-18}" height="{H-18}" rx="23" fill="none" stroke="{GOLD}" stroke-width="3"/><rect x="18" y="18" width="{W-36}" height="{H-36}" rx="16" fill="url(#paper)" stroke="{INK}" stroke-width="1.500"/>')
    add(f'<path d="M34 18H{W-34}Q{W-18} 18 {W-18} 34V98H18V34Q18 18 34 18Z" fill="{colour}"/><path d="M18 98H{W-18}" stroke="{GOLD}" stroke-width="3"/>')
    add(f'<g transform="translate({ax} {ay})" clip-path="url(#art)">'); picture(aw, ah); add("</g>")
    add(f'<rect x="{ax}" y="{ay}" width="{aw}" height="{ah}" rx="6" fill="none" stroke="{INK}" stroke-width="2.500"/><rect x="18" y="18" width="{W-36}" height="{H-36}" rx="16" filter="url(#silk)" opacity=".62"/>')
    disc(70, 72, 47, F.shade(colour, .62)); text(q["bid"], 70, 92, CAPS, 58, "#f6e9c8")
    text(q["name"], 342, 60, CAPS, 43, "#f8edd0", most=410); text({"exhaustion": "Goes back when you rest", "khan": "Khan · " + people}.get(q["kind"], ("General" if general else "Unit") + " · " + people + (", " + q["clan"] if q["clan"] else "")), 342, 87, ROMAN, 21, "#f0dfb4", most=430)
    if q["kind"] != "exhaustion": seal(W - 62, 122, chars, colour)
    acts = re.findall(r"([a-z]+)(\d)", q["actions"]); bw = (aw + 8) / max(len(acts), 1) - 8
    for i, (k, v) in enumerate(acts):
        x = ax + i * (bw + 8); add(f'<rect x="{n(x)}" y="510" width="{n(bw)}" height="86" rx="9" fill="#f7ebc9" stroke="{colour}" stroke-width="2.500"/>'); sign(k, x + bw / 2, 539); text(NAMES[k].format(v), x + bw / 2, 585, CAPS, 27, INK, most=bw - 14)
    if acts:
        e = 604
        if q["ability"]: e = paragraph(q["ability"], 603, ROMAN, 25, W - 96, 64, 1.16); path(f"M180 {n(e + 10)}H{W-180}", "none", colour, 1.8, 'opacity=".7"')
        paragraph(q["scene"], e + 13, ITALIC, 23, W - 96, 736 - e - 13, 1.12, "#5b3f22")
    else:
        end = paragraph(q["ability"], 548, ROMAN, 29, W - 110, 84); path(f"M180 {n(max(end + 12, 622))}H{W-180}", "none", colour, 1.8, 'opacity=".7"')
        paragraph(q["scene"], max(end + 16, 628), ITALIC, 24.5, W - 116, 96, 1.16, "#5b3f22")
    path(f"M34 752H{W-34}", "none", INK, 1.4, 'opacity=".45"')
    for x, k in ((92, "strength"), (W - 92, "price"))[:{"khan": 1, "exhaustion": 0}.get(q["kind"], 2)]: icon(k, x - 24, 800); text(q[k], x + 30, 817, CAPS, 48); text(dict(strength="Strength", price="Silver")[k], x, 847, ROMAN, 18, "#5b3f22")
    if q["kind"] != "exhaustion": text("Starts in" if q["kind"] == "khan" else "Met in", W / 2, 787, ROMAN, 18, "#5b3f22"); text(place["name"], W / 2, 818, CAPS, 28, colour, most=250)
    finish(os.path.join(HERE, "svg", q["id"] + ".svg"), W, H)
    if general or q["kind"] == "khan":
        low = 52 if art.get("hat") == "boqta" else 0
        add(f'<clipPath id="art"><circle cx="150" cy="150" r="128"/></clipPath><clipPath id="disc"><circle cx="150" cy="150" r="147"/></clipPath>'); disc(150, 150, 146, colour); add(f'<g clip-path="url(#art)"><g transform="translate(-112 {-42 - low}) scale(.98)">'); picture(aw, 424); add("</g></g>"); oval(150, 150, 128, 128, "none", 3.4); add('<g clip-path="url(#disc)"><rect width="300" height="300" filter="url(#silk)" opacity=".62"/></g>')
        name = q["name"].replace("Mother ", "").replace("Lord ", "").replace("Khan of the ", "")
        path("M14 218L30 238L14 258H286L270 238L286 218Z", F.shade(colour, .62), GOLD, 3); text(name, 150, 250, CAPS, 38, "#f6e9c8", most=218); finish(os.path.join(HERE, "tokens", q["id"] + ".svg"), 300, 300)

add(f'<rect width="{W}" height="{H}" rx="30" fill="#22352e"/><rect x="12" y="12" width="{W-24}" height="{H-24}" rx="21" fill="none" stroke="{GOLD}" stroke-width="4"/><rect x="26" y="26" width="{W-52}" height="{H-52}" rx="12" fill="#2f4a40" stroke="{GOLD}" stroke-width="2"/>')
for i in range(9):
    for j in range(13):
        x, y = 71 + i * 61, 74 + j * 61
        if (i + j) % 2 == 0: path(f"M{x-20} {y+20}V{y-20}H{x+20}V{y+12}H{x-9}V{y-8}H{x+8}V{y+2}", "none", "#4f7263", 3.4)
disc(W / 2, H / 2, 172, "#8a2f23"); oval(W / 2, H / 2, 146, 146, "#e9d3a0", 3); add(f'<clipPath id="art"><circle cx="{W/2}" cy="{H/2}" r="146"/></clipPath><g clip-path="url(#art)">'); F.banner(W / 2, H / 2 + 170, 270, "#8a2f23", "white"); add("</g>"); add(f'<clipPath id="card"><rect width="{W}" height="{H}" rx="30"/></clipPath><g clip-path="url(#card)"><rect width="{W}" height="{H}" filter="url(#silk)" opacity=".62"/></g>'); finish(os.path.join(HERE, "svg", "back.svg"), W, H)

def table(kind):
    t = "| Card | Origin | Met in | Bid | Strength | Silver | Actions | Source | What we made up |\n| --- | --- | --- | --- | --- | --- | --- | --- | --- |\n"
    return t + "".join(f"| [{q['name']}](svg/{q['id']}.svg) | {ORIGIN[q['origin']][0]}{', ' + q['clan'] if q['clan'] else ''} | {regions[q['home']]['name']} | {q['bid']} | {q['strength']} | {q['price']} | {', '.join(NAMES[a].format(v) for a, v in re.findall(r'([a-z]+)([0-9])', q['actions']))} | {q['source']} | {q['made_up']} |\n" for q in rows if q["kind"] == kind)
if not sys.argv[2:]:
    with open(os.path.join(HERE, "list.md"), "w", encoding="utf-8") as f: f.write(f"# The cards\n\nWritten by `make_cards.py` from [cards.csv](cards.csv). Edit the CSV, not this file. See the [README](README.md) for what is made up on every card.\n\n## Khans\n\n{table('khan')}\n## Generals\n\n{table('general')}\n## Units\n\n{table('unit')}")
print(len(rows), "cards")
