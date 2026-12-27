"""Draw the map of make_map.py as a painted scroll, in one of the styles of styles.py.

Everything is vector and made by this script. Land, water, walls, places and peoples come
from the same data as make_map.py, and the mountains stand where the elevation data has
rugged country. Trees, grass, dunes, clouds, camps and horses are decoration.

    build/map-env/bin/python docs/map/make_illustrated_map.py [folder for downloaded data] [style]

The style "mist" is illustrated-map.svg; the others go to the folder candidates.

Everything drawn must have a row in sources.csv that says what it rests on. The script stops if
one is missing or left over, and writes the table for reading to sources.md.

One unit is one kilometre. Each place is a group with an id (place-zhongdu) and data-lon,
data-lat, so that a program can find it.
"""
import csv, math, os, random, re, sys, tarfile, unicodedata
import numpy as np
import shapely
import matplotlib
from matplotlib.ft2font import FT2Font, Kerning
from matplotlib.path import Path as MP
from matplotlib.textpath import TextPath
from scipy.ndimage import gaussian_filter, map_coordinates, maximum_filter, minimum_filter
from shapely import affinity
from shapely.geometry import LineString, MultiPolygon, Point, Polygon, box
from shapely.ops import substring, unary_union
from skimage.graph import route_through_array
from shapely.prepared import prep
import contourpy
import make_map as M
from styles import STYLES, recolour

NAME = sys.argv[2] if len(sys.argv) > 2 else "mist"
STYLE = STYLES[NAME]
LOOK = "ridges" if STYLE.get("ridges") else "crags" if STYLE.get("crags") else "peaks"   # how the mountains are drawn
hide = lambda c: "%" + c.lstrip("#")       # a colour that is already final, which recolour leaves alone

random.seed(1206)
R = random.uniform
X0, Y0, X1, Y1 = -1450, -900, 1680, 905
B = 105                                    # width of the frame
W, H = X1 - X0 + 2 * B, Y1 - Y0 + 2 * B
AEA = "+proj=aea +lat_1=42 +lat_2=50 +lat_0=45 +lon_0=107 +datum=WGS84 +units=km"
fwd = M.Transformer.from_crs("EPSG:4326", AEA, always_xy=True).transform
inv = M.Transformer.from_crs(AEA, "EPSG:4326", always_xy=True).transform
WINDOW = box(B, B, W - B, H - B)
INK, SILK, CINNABAR, GOLD, AZURE, MALACHITE = "#241c14", "#d9c08a", "#96261a", "#b98d3e", "#2a5878", "#4b7d5e"

MLINE, TEXT, COAST, REDTEXT, SEAL = "#241c15", "#241c16", "#241c17", "#96261c", "#96261b"   # the same, for lines and letters apart from fills

with open(os.path.join(M.HERE, "sources.csv"), encoding="utf-8") as f: SOURCES = {q["id"]: q for q in csv.DictReader(f)}
USED = set()
def slug(name): return re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFD", name).encode("ascii", "ignore").decode().lower()).strip("-")
def source(k):
    """Note that something is drawn, and give the mark that ties it to its row in sources.csv."""
    USED.add(k); return f'data-source="{k}" data-basis="{SOURCES[k]["basis"] if k in SOURCES else "missing"}"'

def to_map(lon, lat):
    x, y = fwd(lon, lat)
    return np.asarray(x) - X0 + B, Y1 - np.asarray(y) + B
def pts(ll): return np.column_stack(to_map(*np.array(ll, float)[:, :2].T))

out = []
add = out.append
n = lambda v: ("%.1f" % v).rstrip("0").rstrip(".")
def d_line(p, close=False): return "M" + "L".join(n(x) + " " + n(y) for x, y in p) + ("Z" if close else "")
def d_smooth(p, close=False, k=6.0):
    """A smooth curve through the points (Catmull-Rom as Beziers)."""
    p = [tuple(q) for q in p]; N = len(p)
    if N < 3: return d_line(p)
    g = (lambda i: p[i % N]) if close else (lambda i: p[min(max(i, 0), N - 1)])
    s = f"M{n(p[0][0])} {n(p[0][1])}"
    for i in range(N if close else N - 1):
        a, b, c, e = g(i - 1), g(i), g(i + 1), g(i + 2)
        s += "C" + " ".join(n(v) for v in (b[0] + (c[0] - a[0]) / k, b[1] + (c[1] - a[1]) / k, c[0] - (e[0] - b[0]) / k, c[1] - (e[1] - b[1]) / k, *c))
    return s + ("Z" if close else "")
def path(d, fill="none", stroke="none", w=0, extra=""):
    add(f'<path d="{d}" fill="{fill}"' + (f' stroke="{stroke}" stroke-width="{n(w)}"' if stroke != "none" else "") + (" " + extra if extra else "") + "/>")
def polys(g): return [q for q in getattr(g, "geoms", [g]) if q.geom_type == "Polygon" and not q.is_empty]
def lines(g): return [q for q in getattr(g, "geoms", [g]) if q.geom_type == "LineString" and not q.is_empty]
def d_geom(g, smooth=False):
    f = d_smooth if smooth else d_line
    return "".join(f(list(r.coords)[:-1], True) for q in polys(g) for r in (q.exterior, *q.interiors))
def project(g):
    return shapely.transform(g, lambda p: np.column_stack(to_map(p[:, 0], p[:, 1])))

# ---------------------------------------------------------------- letters, drawn as outlines
def font(pkg, part):
    tgz = M.fetch(f"https://registry.npmjs.org/@expo-google-fonts/{pkg}/-/{pkg}-0.4.0.tgz", pkg + ".tgz")
    with tarfile.open(tgz) as t:
        m = next(m for m in t.getmembers() if m.name.endswith(".ttf") and part in m.name)
        p = os.path.join(M.DATA, os.path.basename(m.name))
        with open(p, "wb") as f: f.write(t.extractfile(m).read())
    return M.fm.FontProperties(fname=p)
CAPS, ROMAN, ITALIC = font("im-fell-english-sc", "_400Regular.ttf"), font("im-fell-english", "_400Regular.ttf"), font("im-fell-english", "_400Regular_Italic.ttf")
KAI = font("lxgw-wenkai-tc", "_700Bold.ttf")
FONTS, GLYPHS, EM = {}, {}, 500
def advance(fp, c, nxt=""):
    """How far to move after the letter, for a size of 1."""
    ft = FONTS.setdefault(fp.get_file(), FT2Font(fp.get_file())); ft.set_size(100, 72)
    a = ft.load_char(ord(c)).linearHoriAdvance / 65536
    if nxt: a += ft.get_kerning(ft.get_char_index(ord(c)), ft.get_char_index(ord(nxt)), Kerning.UNFITTED) / 64
    return a / 100
def glyph(fp, c):
    k = (fp.get_file(), c)
    if k not in GLYPHS:
        d, f = "", lambda q: f"{q[0]:.0f} {-q[1]:.0f}"
        for v, code in TextPath((0, 0), c, size=EM, prop=fp).iter_segments():
            d += "Z" if code == MP.CLOSEPOLY else {MP.MOVETO: "M", MP.LINETO: "L", MP.CURVE3: "Q", MP.CURVE4: "C"}[code] + " ".join(f(v[i:i + 2]) for i in range(0, len(v), 2))
        GLYPHS[k] = (f"g{len(GLYPHS)}", d)
    return GLYPHS[k][0]
def letters(s, x, y, fp, size, fill, anchor="middle", rot=0, bend=0, track=0, halo=SILK, hw=.2, op=1):
    """Text at x, y. bend is the angle, in degrees, that the word turns through. Returns its outline."""
    fill = {INK: TEXT, CINNABAR: REDTEXT}.get(fill, fill)
    adv = [advance(fp, c, s[i + 1:i + 2]) * size + track for i, c in enumerate(s)]
    L = sum(adv) - track; m0 = {"start": 0, "middle": -L / 2, "end": -L}[anchor]
    a0, uses, areas = math.radians(rot), "", []
    for c, w in zip(s, adv):
        m = m0 + w / 2; m0 += w
        if c == " ": continue
        a, mx, my = 0, m, 0
        if bend: r = L / math.radians(bend); a = m / r; mx, my = r * math.sin(a), r * (1 - math.cos(a))
        ax, ay = mx - w / 2 * math.cos(a), my - w / 2 * math.sin(a)
        px, py = x + ax * math.cos(a0) - ay * math.sin(a0), y + ax * math.sin(a0) + ay * math.cos(a0)
        uses += f'<use href="#{glyph(fp, c)}" transform="translate({n(px)} {n(py)})' + (f" rotate({math.degrees(a + a0):.1f})" if a + a0 else "") + f' scale({size / EM:.4f})"/>'
        g = box(0, -.7 * size, w, .2 * size)
        areas.append(affinity.translate(affinity.rotate(g, a + a0, origin=(0, 0), use_radians=True), px, py))
    add(f'<g role="img" aria-label="{s}"' + (f' opacity="{op}"' if op != 1 else "") + ">")
    if halo: add(f'<g fill="none" stroke="{halo}" stroke-width="{hw*EM:.0f}" stroke-linejoin="round" opacity=".62">{uses}</g>')
    add(f'<g fill="{fill}">{uses}</g></g>')
    return unary_union(areas).convex_hull

# ---------------------------------------------------------------- things to draw
def lobe(cx, base, w, h, tone, folds=5):
    """One rounded, folded peak: mineral colour above, ochre and then bare silk at the foot."""
    lean, (k0, k1), sharp = R(-.16, .16), (R(-.62, -.34), R(.3, .6)), R(1.55, 1.95)
    wob = [(R(-.03, .03), R(3, 9), R(0, 6)) for _ in range(3)]
    def f(u):
        v = max(1 - abs(u) ** sharp, 0) ** 1.22 + .085 * math.exp(-((u - k0) / .11) ** 2) + .075 * math.exp(-((u - k1) / .1) ** 2)
        return v + sum(a * math.sin(b * u + c) for a, b, c in wob) * (1 - u * u)
    X = lambda u, k=1: cx + w * (u * k + lean * (1 - abs(u)))
    crest = [(X(u), base - h * f(u)) for u in np.linspace(-1, 1, 23)]
    path(d_smooth(crest) + "Z", f"url(#m{tone})")
    for j in range(1, folds + 1):          # brush folds that run down inside the crest
        k = 1 - j / (folds + 1.2); t = 1 - .085 * j
        for sg in (-1, 1):
            u0, u1 = R(.04, .22), R(.62, .9)
            p = [(X(sg * u, k), base - h * (f(sg * u) * t - .02 * j)) for u in np.linspace(u0, u1, 7)]
            wd, op = R(.35, .75), R(.3, .55)
            if j <= STYLE["folds"]: path(d_smooth(p), "none", MLINE, wd * STYLE["pen"], f'opacity="{op * min(STYLE["pen"], 1.4):.2f}"')
    path(d_smooth(crest[2:-2]), "none", MLINE, .85 * STYLE["pen"], 'opacity=".82"')
    i, k = random.randrange(3, 8), int(R(6, 10))
    if STYLE["dots"]: path(d_smooth([(a + .5, b - .7) for a, b in crest[i:i + k]]), "none", "#1c2b1e", 1.7, 'stroke-dasharray=".1 2.6" opacity=".8"')   # moss dots
def ridge(cx, base, w, h, tone, tops, wash=1):
    """A long ridge after A Diplomatic Mission to the Jin: a rough crest with small trees along it,
    spurs that part light from shade, and short slanting strokes on the slopes."""
    us = np.linspace(-1, 1, 61); f = np.zeros(61)
    for u0, k, wd in tops: f = np.maximum(f, k * np.exp(-(np.abs(us - u0) / (wd * 1.22)) ** 2.3))
    f = np.maximum(f, .46 * np.clip((1 - np.abs(us)) * 2.4, 0, 1) ** .8)      # the saddles stay high, so that the ridge holds together
    rough = gaussian_filter(np.array([R(-1, 1) for _ in us]), 1.1) * .1 + np.array([R(-.013, .013) for _ in us])
    f = np.maximum(gaussian_filter(f, 1.7) + rough * np.minimum(f * 2.2, 1), 0) * np.clip((1 - np.abs(us)) * 7, 0, 1)
    X, F = cx + w * us, lambda u: float(np.interp(u, us, f))
    crest = [(a, base - h * b) for a, b in zip(X, f)]; ink = [c for c, b, u in zip(crest, f, us) if abs(u) < .8 or b > .4]
    path(d_smooth(crest) + "Z", f"url(#m{tone})", extra=f'opacity="{wash}"')
    if wash < 1: path(d_smooth(ink), "none", MLINE, .5, 'opacity=".3"'); return
    for u0, k, wd in tops:                 # the spur below each summit, with its shaded side
        u, v, sg = u0, F(u0), random.choice((1, -1)); spur = [(cx + w * u, base - h * v)]
        for q in range(6): u += sg * R(.012, .05) * (1 if q % 3 else -.8); v -= k * R(.1, .15); spur.append((cx + w * u, base - h * max(v, 0)))
        edge = [(cx + w * q, base - h * F(q) * .99) for q in np.linspace(u0 + sg * wd * .8, u0, 6)]
        path(d_smooth(edge) + "L" + d_smooth(spur)[1:] + "Z", MLINE, extra='opacity=".13"')
        path(d_smooth(spur), "none", MLINE, .75, 'opacity=".6"')
        path("".join(f"M{n(a + R(-1, 1))} {n(b + R(-1, 1))}h.1" for a, b in spur[1:4] for _ in range(2)), "none", "#1c2b1e", 1.7, 'opacity=".6"')
    strokes = ""
    for _ in range(int(w * h / 46)):
        u = R(-.86, .86); t = R(.32, .93); v = F(u) * t
        if F(u) < .22: continue
        u0 = min(tops, key=lambda q: abs(q[0] - u))[0]; sg = 1 if u > u0 else -1; m = R(2.2, 5.2)
        strokes += f"M{n(cx + w * u)} {n(base - h * v)}l{n(sg * m * .62)} {n(m)}"
    path(strokes, "none", MLINE, .55, 'opacity=".45"')
    path(d_smooth(ink), "none", MLINE, .95, 'opacity=".85"')
    trees = {1.5: "", 2.2: ""}              # small trees stand along the crest in clumps
    for a, b, k in ((R(-.75, -.2), R(.16, .34), 1), (R(.0, .5), R(.16, .34), 1), (tops[0][0] - .1, .24, 1.2)):
        for u in np.arange(a, a + b, 2.1 / w):
            if F(u) < .25: continue
            for q in range(random.choice((1, 2, 2, 3))): trees[random.choice((1.5, 2.2))] += f"M{n(cx + w * u + R(-.7, .7))} {n(base - h * F(u) - .6 - q * 1.6 * k)}h.1"
    for wd, q in trees.items(): path(q, "none", "#1c2b1e", wd, 'opacity=".88"')
def painted(kind, tone):
    """A group of ridges: a pale one far off, the main one, and a low one in front."""
    tones = {"b": "0012", "g": "1112", "o": "3334"}[tone]; t = lambda: random.choice(tones)
    if kind == "L":
        a = R(-.3, .3); ridge(R(-14, 14), -10, 72, R(48, 58), "2" if tone != "o" else "4", [(-a, 1, .3), (-a + .5, .7, .26), (-a - .5, .75, .28)], .5)
        ridge(R(-4, 4), 0, 68, R(42, 53), t(), [(a, 1, .24), (a - R(.38, .5), R(.55, .78), .2), (a + R(.36, .5), R(.5, .72), .2)])
        ridge(random.choice((-1, 1)) * R(24, 34), 4, 42, R(16, 22), t(), [(R(-.3, 0), 1, .3), (R(.3, .5), .66, .24)])
    elif kind == "M":
        a = R(-.3, .3); ridge(R(-9, 9), -6, 50, R(28, 34), "2" if tone != "o" else "4", [(-a, 1, .34), (-a + .45, .7, .3)], .5)
        ridge(0, 1, 48, R(23, 30), t(), [(a, 1, .28), (a + random.choice((-1, 1)) * R(.4, .5), R(.5, .75), .24)])
    else: ridge(0, 1, 28, R(12, 16), t(), [(R(-.3, .3), 1, .4), (R(.35, .5), .5, .24)])
def tall_pine(x, y, s):
    """A pine with a bare trunk and drooping boughs, like those in the middle of the scroll."""
    add(f'<g transform="translate({n(x)} {n(y)}) scale({s:.2f})">')
    path("M-2 0C-1.300 -14 -2 -28 -.6 -43L.8 -43C1 -28 1.200 -14 2.200 0Z", "#8a5a28", INK, .5)
    for sg, y0, m in ((1, -42, 15), (-1, -40, 17), (1, -34, 19), (-1, -30, 16), (1, -25, 11)):
        m *= R(.85, 1.1); q = [(0, y0), (sg * m * .4, y0 - 4), (sg * m * .8, y0 - 1), (sg * m * 1.05, y0 + 6)]
        path(d_smooth(q), "none", "#33261a", 1.1)
        for a, b in q[1:]:
            c = random.choice(("#26402f", "#33513a", "#2b4a45")); path(f"M{n(a-5)} {n(b+1.5)}C{n(a-4)} {n(b-5)} {n(a+4)} {n(b-5)} {n(a+5)} {n(b+1.5)}C{n(a+2)} {n(b+.5)} {n(a-2)} {n(b+.5)} {n(a-5)} {n(b+1.5)}Z", c, extra='opacity=".82"')
            path("".join(f"M{n(a)} {n(b)}l{n(6.4*math.sin(w))} {n(-5*math.cos(w))}" for w in np.linspace(-1.5, 1.5, 9)), "none", "#1c2b1e", .4, 'opacity=".7"')
    path("M-5 -42C-4 -49 4 -49 5.500 -42C2 -43 -2 -43 -5 -42Z", "#26402f", extra='opacity=".85"'); add("</g>")
def curls():
    """Bands of mist with curled ends."""
    for v in range(5):
        a, b, c = R(-26, -10), R(8, 26), R(.8, 1.2)
        top = [(-70, 1), (-52, -3 * c), (a - 14, -4 * c), (a, -9 * c), (a + 13, -6 * c), (b - 9, -5 * c), (b + 5, -10.5 * c), (b + 20, -6 * c), (52, -3), (74, 0)]
        low = [(50, 3), (30, 3.5 * c), (10, 5.5 * c), (-14, 4 * c), (-40, 5 * c), (-56, 3)]
        add(f'<g id="curl{v}">'); path(d_smooth(top + low, True), "url(#band)")
        path(d_smooth(top[1:-1]), "none", MLINE, .8, 'opacity=".5"')
        for x, y in ((a, -9 * c), (b + 5, -10.5 * c)): path(d_smooth([(x + 9, y + 3), (x + 5, y + 7.5), (x - 2, y + 7), (x - 3.500, y + 3.800), (x + .8, y + 2.600)]), "none", MLINE, .8, 'opacity=".55"')
        add("</g>")
def crag(cx, base, w, h, tone, folds=4):
    """A rounded, many-shouldered peak after A Thousand Li of Rivers and Mountains: mineral blue or
    green on the heights, ochre below, and soft folds that fan out from every shoulder."""
    us = np.linspace(-1, 1, 41); tops = [(R(-.14, .14), 1, .36), (R(-.62, -.42), R(.5, .74), .27), (R(.42, .62), R(.44, .7), .27)]
    f = np.zeros(41)
    for u0, k, wd in tops: f = np.maximum(f, k * np.exp(-(np.abs(us - u0) / wd) ** 2.2))
    f = gaussian_filter(np.maximum(f, .4 * np.clip(1 - us ** 2, 0, 1) ** .6), 1.3) * np.clip((1 - np.abs(us)) * 6, 0, 1); f /= f.max()
    F = lambda u: float(np.interp(u, us, f)); at = lambda u, v: (cx + w * u, base - h * v)
    crest = [at(u, v) for u, v in zip(us, f)]; path(d_smooth(crest) + "Z", f"url(#m{tone})")
    u0 = tops[0][0]; sg = random.choice((1, -1))      # the far side of the summit lies in shade
    side = [at(u, F(u) * .995) for u in np.linspace(u0, u0 + sg * .5, 9)]
    path(d_smooth(side) + "L" + d_smooth([at(u0 + sg * a, v) for a, v in ((.4, .3), (.2, .42), (.1, .66), (0, .98))])[1:] + "Z", MLINE, extra='opacity=".17"')
    for (u0, k, wd), q in zip(tops, (folds, folds - 2, folds - 2)):
        for i in range(max(q, 1)):
            for sg in (-1, 1):
                far = wd * (.35 + .62 * (i + R(.1, .6)) / max(q, 1)) * 1.25; t0 = R(.08, .2)
                p = [(u0 + sg * far * t ** .62, F(u0) * (.97 - t * R(.76, .8))) for t in np.linspace(t0, R(.72, 1), 6)]
                p = [at(u, v) for u, v in p if v < F(u) * .97]
                if len(p) > 2: path(d_smooth(p), "none", MLINE, R(.4, .75), f'opacity="{R(.3, .5):.2f}"')
    path(d_smooth(crest[2:-2]), "none", MLINE, .95, 'opacity=".85"')
    i = random.randrange(6, 18); path(d_smooth([(a + .4, b - .8) for a, b in crest[i:i + 12]]), "none", "#1c2b1e", 1.8, 'stroke-dasharray=".1 2.700" opacity=".75"')
def hills(kind, tone):
    """A crowd of crags, blue against green, with low hills and trees at its foot."""
    blue, green = {"b": ("0", "12"), "g": ("0", "11"), "o": ("3", "34")}[tone]
    if kind == "L": parts = [(R(-6, 6), -7, R(25, 30), R(52, 62)), (R(-31, -23), -4, R(20, 25), R(34, 44)), (R(23, 31), -4, R(20, 25), R(30, 40)), (R(-14, -6), 0, R(19, 24), R(26, 34)), (R(10, 18), 1, R(19, 23), R(20, 27)), (R(-42, -36), 2, R(17, 21), R(14, 19)), (R(36, 43), 3, R(17, 21), R(12, 17)), (R(-6, 6), 5, R(19, 25), R(10, 14))]
    elif kind == "M": parts = [(R(-7, 7), -4, R(22, 27), R(29, 37)), (R(-24, -17), 0, R(18, 22), R(18, 24)), (R(16, 23), 1, R(18, 22), R(15, 21)), (R(-6, 8), 4, R(17, 22), R(9, 13))]
    else: parts = [(R(-6, 0), 0, R(17, 21), R(12, 16)), (R(8, 13), 2, R(13, 17), R(7, 10))]
    for i, (cx, by, w, h) in enumerate(parts): crag(cx, by, w, h, blue if i % 2 == 0 else random.choice(green), 5 if h > 40 else 4 if h > 22 else 2)
    wd = {"L": 46, "M": 28, "S": 15}[kind]
    if tone != "o":
        for k in range({"L": 10, "M": 5, "S": 2}[kind]): brush_tree(R(-wd, wd), R(4, 9), R(.5, .8))
def massif(kind, tone):
    """A group of peaks, tall behind and low in front, with a fringe of trees."""
    if kind == "L": parts = [(R(-6, 6), -5, R(17, 22), R(52, 66))] + [(sg * R(17, 25), -3, R(15, 20), R(32, 46)) for sg in (-1, 1)] + [(sg * R(33, 40), 0, R(13, 17), R(17, 27)) for sg in (-1, 1)] + [(R(-13, -4), 3, R(13, 18), R(18, 28)), (R(7, 16), 4, R(13, 17), R(14, 24))]
    elif kind == "M": parts = [(R(-6, 6), -3, R(16, 20), R(30, 40)), (R(-23, -15), 0, R(13, 17), R(16, 26)), (R(14, 22), 1, R(13, 17), R(15, 24)), (R(-4, 6), 4, R(12, 15), R(10, 16))]
    else: parts = [(R(-7, -2), 0, R(13, 17), R(13, 20)), (R(6, 12), 2, R(10, 14), R(8, 13))]
    if STYLE["far"] and kind != "S":       # pale peaks behind, without lines
        for cx, by, w, h in parts[:3]: path(d_smooth([(cx + 13 + w * 1.25 * u, by - h * 1.22 * max(1 - abs(u) ** 1.7, 0) ** 1.2) for u in np.linspace(-1, 1, 15)]) + "Z", "url(#m2)", extra=f'opacity="{STYLE["far"]}"')
    tones = {"b": "0012", "g": "0112", "o": "3334"}[tone]
    for cx, by, w, h in parts: lobe(cx, by, w, h, random.choice(tones), 5 if h > 28 else 3)
    wd = {"L": 44, "M": 28, "S": 14}[kind]
    if tone != "o":
        for k in range({"L": 9, "M": 5, "S": 2}[kind]): brush_tree(R(-wd, wd), R(3, 8), R(.55, .85))
def brush_tree(x, y, s):
    """A trunk and a few dabs of the brush."""
    path(f"M{n(x)} {n(y)}l{n(R(-.8, .8))} {n(-6 * s)}", "none", "#33261a", .7)
    d = "".join(f"M{n(x + R(-3, 3) * s)} {n(y - R(4.5, 10) * s)}h.1" for _ in range(6))
    path(d, "none", random.choice(("#26402f", "#33513a", "#2b4a45")), 3 * s, 'opacity=".85"')
KINDS = {"L": 7, "M": 7, "S": 6}
def mountain_symbols():
    for tone in "bgo":
        for kind, count in KINDS.items():
            for v in range(count): add(f'<g id="p{tone}{kind}{v}" stroke-linecap="round" stroke-linejoin="round">'); {"ridges": painted, "crags": hills}.get(LOOK, massif)(kind, tone); add("</g>")
def pine(x, y, s, tone):
    add(f'<use href="#pine{tone}" transform="translate({n(x)} {n(y)}) scale({s:.2f})"/>')
def use(k, x, y, s=1, flip=False, extra=""):
    add(f'<use href="#{k}" transform="translate({n(x)} {n(y)}) scale({"-" if flip else ""}{s:g} {s:g})"{extra}/>')

def ger_symbol(k, band):
    add(f'<g id="{k}" stroke="{INK}" stroke-width=".9" stroke-linejoin="round" stroke-linecap="round">')
    path("M-20 0C-20.500 -7 -20 -11 -19 -14C-12 -20 -7 -23.500 -4 -25L4 -25C7 -23.500 12 -20 19 -14C20 -11 20.500 -7 20 0C12 2.500 -12 2.500 -20 0Z", "#efe3c4", INK, 0.93)
    path("M-19 -14C-10 -11.500 10 -11.500 19 -14L18.500 -10.500C9 -8 -9 -8 -18.500 -10.500Z", band, "none")
    path("M-19 -14C-10 -11.500 10 -11.500 19 -14M-12 -19L-15 -13M12 -19L15 -13M-5 -24L-7 -12.500M5 -24L7 -12.500M-20 -5C-14 -3.500 -10 -3 -6 -3M20 -5C14 -3.500 10 -3 6 -3", "none", INK, 0.50, 'opacity=".6"')
    path("M-5 1.700L-4.300 -9.500H4.300L5 1.700Z", "#dcc89c", INK, 0.68); path("M-3 1.200L-2.700 -7.500H2.700L3 1.200", "none", CINNABAR, .9)
    path("M-4.500 -25C-3 -28 3 -28 4.500 -25Z", CINNABAR, INK, 0.68); add("</g>")

def roof(x, y, w, h, col):
    """A curved roof with turned-up corners, its ridge h above y."""
    a, r = w / 2, w * .27
    path(f"M{n(x-a-5)} {n(y-5)}C{n(x-a+2)} {n(y-1)} {n(x-r-3)} {n(y-h*.45)} {n(x-r)} {n(y-h)}L{n(x+r)} {n(y-h)}C{n(x+r+3)} {n(y-h*.45)} {n(x+a-2)} {n(y-1)} {n(x+a+5)} {n(y-5)}C{n(x+a)} {n(y+2)} {n(x-a)} {n(y+2)} {n(x-a-5)} {n(y-5)}Z", col, INK, 0.93)
    for i in range(-3, 4): path(f"M{n(x+i*r/3.6)} {n(y-h+1)}L{n(x+i*a/4.1)} {n(y-1)}", "none", INK, 0.43, 'opacity=".45"')
    path(f"M{n(x-r-3)} {n(y-h-2)}L{n(x-r)} {n(y-h)}H{n(x+r)}L{n(x+r+3)} {n(y-h-2)}", "none", GOLD, 2.4, 'stroke-linecap="round"')
def rampart(x0, x1, y, h, col="#bfa273"):
    d, s, t = f"M{n(x0)} {n(y)}V{n(y-h)}", 5, x0
    while t < x1 - .1: d += f"h2.500v-3.500h{n(s-2.5)}v3.500"; t += s
    path(d + f"V{n(y)}Z", col, INK, 0.87)
    for k in (.33, .66): path(f"M{n(x0+2)} {n(y-h*k)}H{n(x1-2)}", "none", INK, 0.43, 'stroke-dasharray="7 3" opacity=".4"')
def symbols():
    ger_symbol("ger", AZURE); ger_symbol("ger2", MALACHITE); ger_symbol("ger3", "#b27a2c")
    add('<g id="tipi">')       # the birch-bark tents of the forest peoples
    path("M-15 0L-1 -31L1 -31L15 0C7 3 -7 3 -15 0Z", "#dcc89c", INK, 0.93); path("M-4 -34L6 -22M4 -34L-6 -22M0 -36V-26", "none", INK, 0.81)
    path("M-4 1.800L0 -14L4 1.800Z", "#5b4327", INK, 0.62); path("M-11 -8L-4 -10M11 -8L4 -10M-7 -17L-2 -19M7 -17L2 -19", "none", INK, 0.50, 'opacity=".6"'); add("</g>")
    for k in "01":
        add(f'<g id="pine{k}" stroke-linecap="round">')
        for q in range(3): brush_tree(R(-9, 9), R(-3, 1), R(1.2, 1.9))
        add("</g>")
    add('<g id="grass">'); path("M-6 0C-7 -4 -8 -6 -10 -8M-2 0C-2 -5 -3 -8 -4 -11M2 0C2 -5 4 -8 5 -10M6 0C7 -3 9 -5 11 -6", "none", "#5b6433", 1.3, 'stroke-linecap="round"'); add("</g>")
    add('<g id="dune">'); path("M-30 0C-18 -2 -10 -12 0 -13C8 -10 16 -1 32 0", "none", "#8a5a28", 1.6, 'stroke-linecap="round"'); path("M0 -13C-3 -8 2 -5 -4 0M-9 -8C-10 -5 -8 -3 -12 0M8 -8C8 -5 11 -3 9 0", "none", "#8a5a28", .9, 'opacity=".7"'); add("</g>")
    add('<g id="horse">')      # a horse at the gallop, facing right
    leg = lambda p: path(d_line(p), "none", "currentColor", 3.1, 'stroke-linejoin="round" stroke-linecap="round"')
    leg([(-15, -19), (-22, -12), (-31, -9), (-35, -5)]); leg([(-13, -18), (-17, -9), (-26, -5), (-29, 0)])
    leg([(13, -19), (24, -14), (32, -16), (37, -13)]); leg([(12, -18), (20, -9), (28, -9), (33, -5)])
    path(d_smooth([(-20, -26), (-10, -31), (2, -29), (11, -31), (19, -39), (25, -46), (27, -50), (30, -46), (36, -41), (41, -36), (39, -33), (33, -35), (28, -36), (23, -28), (19, -19), (10, -16), (-2, -18), (-11, -16), (-20, -18)], True), "currentColor")
    path("M26 -48C18 -47 12 -41 7 -32C13 -33 19 -38 26 -48Z", "currentColor"); path("M22 -47C14 -48 6 -42 0 -40M18 -43C10 -43 6 -38 -1 -35", "none", "currentColor", 2.2, 'stroke-linecap="round"')
    path("M-19 -27C-28 -34 -38 -30 -49 -33C-40 -25 -32 -23 -20 -21Z", "currentColor"); add("</g>")
    add('<g id="standard">')   # the white standard with nine tails
    path("M0 0V-62", "none", TEXT, 1.61, 'stroke-linecap="round"'); path("M0 -62L-3.500 -69L0 -80L3.500 -69Z", GOLD, INK, 0.74)
    for i in range(9):
        a = (i - 4) / 4; path(f"M{n(a*11)} -57C{n(a*17)} -48 {n(a*16)} -40 {n(a*19)} {n(-30+abs(a)*5)}", "none", INK, 2.85, 'stroke-linecap="round"'); path(f"M{n(a*11)} -57C{n(a*17)} -48 {n(a*16)} -40 {n(a*19)} {n(-30+abs(a)*5)}", "none", "#f3ead2", 2.8, 'stroke-linecap="round"')
    add(f'<ellipse cx="0" cy="-58" rx="13" ry="4" fill="{GOLD}" stroke="{INK}" stroke-width=".8"/></g>')
    add('<g id="capital">'); rampart(-46, 46, 0, 19)
    for x in (-40, 40): rampart(x - 9, x + 9, 0, 26); roof(x, -28, 22, 11, MALACHITE)
    path("M-22 -19V-34H22V-19Z", "#b0402b", INK, 0.87); path("M-13 -19V-34M-4.500 -19V-34M4.500 -19V-34M13 -19V-34", "none", INK, 0.62)
    roof(0, -33, 54, 14, "#b5873a"); path("M-13 -47V-56H13V-47Z", "#b0402b", INK, 0.81); path("M-5 -47V-56M5 -47V-56", "none", INK, 0.62); roof(0, -55, 36, 14, "#b5873a")
    path("M-7 0V-9C-7 -14 7 -14 7 -9V0Z", INK); add("</g>")
    add('<g id="city">'); rampart(-25, 25, 0, 14); path("M-12 -14V-23H12V-14Z", "#b0402b", INK, 0.74); path("M-4 -14V-23M4 -14V-23", "none", INK, 0.56); roof(0, -22, 32, 13, "#4d6f78"); path("M-5 0V-6C-5 -10 5 -10 5 -6V0Z", INK); add("</g>")
    add('<g id="pass" stroke-linecap="round">')
    if STYLE.get("ridges"): ridge(-30, 0, 28, 37, "0", [(.1, 1, .36), (-.45, .6, .26)]); ridge(31, 0, 28, 40, "0", [(-.1, 1, .36), (.45, .6, .26)])
    elif LOOK == "crags":
        for q in ((-27, 0, 22, 37, 0), (28, 0, 22, 41, 0), (-38, 2, 14, 18, 1), (40, 2, 14, 19, 1)): crag(*q, 4)
    else:
      for q in ((-26, 0, 17, 36, 0), (27, 0, 17, 40, 0), (-36, 2, 11, 17, 1), (38, 2, 11, 18, 1)): lobe(*q, 4)
    rampart(-14, 14, 0, 17); roof(0, -19, 24, 11, "#4d6f78"); path("M-5 0V-8C-5 -12 5 -12 5 -8V0Z", INK); add("</g>")
    add('<g id="battle">')     # crossed sabres
    for f in (1, -1):
        add(f'<g transform="scale({f} 1)">'); path("M-15 -2C-4 -8 9 -19 14 -35C17 -20 5 -5 -11 2Z", "#f3ead2", INK, 0.93); path("M-17 -7L-8 4", "none", GOLD, 3.4, 'stroke-linecap="round"'); path("M-13 -1L-20 5", "none", CINNABAR, 4, 'stroke-linecap="round"'); add("</g>")
    add("</g>")
    add('<g id="banner">')     # a standard with streamers of black yak tail
    path("M0 0V-62", "none", TEXT, 1.61, 'stroke-linecap="round"'); path("M0 -62L-3.500 -69L0 -80L3.500 -69Z", GOLD, INK, 0.74)
    for i in range(7): a = (i - 3) / 3; path(f"M{n(a*10)} -57C{n(a*16)} -48 {n(a*13)} -40 {n(a*16)} {n(-29+abs(a)*6)}", "none", "#2f2620", 3.1, 'stroke-linecap="round"')
    add(f'<ellipse cx="0" cy="-58" rx="12" ry="3.800" fill="{CINNABAR}" stroke="{INK}" stroke-width=".8"/></g>')
    add('<g id="cart" stroke-linejoin="round" stroke-linecap="round">')   # a cart with a cover of black felt
    path("M20 -9L38 -5M18 -13H-22", "none", "#5b4327", 2.2); path("M-22 -13C-25 -34 21 -34 18 -13Z", "#2f2620", INK, .9)
    path("M-11 -14C-13 -21 -12 -26 -9 -28.500M4 -14C5 -21 5 -26 3 -28.500", "none", "#b9a98a", .8, 'opacity=".7"')
    for x in (-11, 8): add(f'<circle cx="{x}" cy="-8" r="8.500" fill="none" stroke="{INK}" stroke-width="2"/>'); path("".join(f"M{x} -8l{n(8*math.cos(a))} {n(8*math.sin(a))}" for a in np.arange(8) * math.pi / 4), "none", INK, .7)
    add("</g>")
    add('<g id="forest" stroke-linecap="round" stroke-linejoin="round">')
    for q in ((-34, -3, .8), (30, -4, .86), (-14, 0, 1.06), (12, 2, .94)): tall_pine(*q)
    add("</g>")
    add('<g id="sacred" stroke-linecap="round">')
    if STYLE.get("ridges"):
        ridge(-4, -8, 74, 52, "2", [(-.45, .8, .3), (.4, .75, .3)], .5); ridge(0, -3, 62, 86, "0", [(0, 1, .27), (-.42, .5, .2), (.45, .46, .2)]); ridge(-22, 2, 40, 27, "1", [(-.1, 1, .34), (.45, .6, .24)]); ridge(26, 3, 38, 23, "1", [(.1, 1, .34), (-.4, .7, .24)])
    elif LOOK == "crags":
        for q in ((-32, -6, 28, 44, 1), (33, -6, 27, 40, 1), (0, -6, 36, 86, 0), (-19, 0, 26, 36, 1), (21, 1, 25, 29, 0), (-46, 2, 20, 18, 0), (47, 2, 19, 16, 1), (0, 5, 26, 13, 1)): crag(*q, 6)
    else:
      for q in ((-30, -4, 24, 38, 1), (31, -4, 23, 34, 1), (0, -4, 31, 86, 0), (-17, 0, 22, 34, 0), (20, 1, 21, 28, 1), (-44, 1, 16, 17, 2), (46, 1, 15, 15, 2)): lobe(*q, 7)
    for k in range(12): brush_tree(R(-52, 52), R(2, 6), R(.8, 1.1))
    add("</g>")
    add('<g id="lake">'); add(f'<ellipse cx="0" cy="-9" rx="25" ry="10" fill="#54807c" stroke="{INK}" stroke-width="1"/>'); path("M-15 -11q4 -3 8 0t8 0M-4 -6q4 -3 8 0t8 0", "none", "#dcebe4", 1.3, 'stroke-linecap="round"'); path("M-24 -13C-25 -19 -27 -21 -28 -23M-21 -14C-21 -20 -22 -23 -22 -27M23 -13C24 -19 26 -21 28 -24", "none", "#4c6b35", 1.6, 'stroke-linecap="round"'); add("</g>")
    add('<g id="tower">'); path("M-5.500 3L-4.500 -9H4.500L5.500 3Z", "#bfa273", INK, 0.74); path("M-7 -9H7V-12.500H4V-10.500H2V-12.500H-2V-10.500H-4V-12.500H-7Z", "#bfa273", INK, 0.68); path("M-1.500 -2V-5H1.500V-2Z", INK); add("</g>")

def mist(x, y, w, h, op):
    op = round(min(op * STYLE["mist"], 1), 2); h *= max(STYLE["mist"], 1) ** .6
    if op: add(f'<ellipse cx="{n(x)}" cy="{n(y)}" rx="{n(w)}" ry="{n(h)}" fill="url(#mist)" opacity="{op}"/>')
def seal(x, y, size, chars, white=False):
    """A square seal; the characters read down, from the right."""
    k, m = size / 2, len(chars) // 2
    add(f'<g opacity=".86"><rect x="{n(x)}" y="{n(y)}" width="{size}" height="{size}" rx="3" fill="{SEAL if white else "none"}" stroke="{SEAL}" stroke-width="{n(size*.055)}"/>')
    for i, c in enumerate(chars): letters(c, x + size * (.71 if i < m else .29), y + k * (i % m) + k * .86, KAI, size * .42, hide("#ecdcb4") if white else SEAL, halo=None)
    add("</g>")

# ---------------------------------------------------------------- the land
gx, gy = np.meshgrid(np.arange(B - 30, W - B + 31, 5), np.arange(B - 30, H - B + 31, 5))
lon, lat = inv(gx - B + X0, Y1 - gy + B)
elev = map_coordinates(M.MAIN[0], M.MAIN[1](lon, lat), order=1, mode="nearest")
grid = lambda a, x, y: a[int(np.clip((y - gy[0, 0]) / 5, 0, a.shape[0] - 1)), int(np.clip((x - gx[0, 0]) / 5, 0, a.shape[1] - 1))]
relief = gaussian_filter(maximum_filter(elev, 11) - minimum_filter(elev, 11), 3)
dry = np.zeros_like(elev)
for lo, la, sx, sy, k in ((104, 42.7, 560, 190, 1), (95, 42.2, 420, 200, .95), (87, 45, 260, 170, .8), (100.5, 39.8, 330, 130, .8), (107.5, 39.2, 190, 130, .6), (112, 43.8, 280, 130, .6)):
    cx, cy = to_map(lo, la); dry = np.maximum(dry, k * np.exp(-((gx - cx) / sx) ** 2 - ((gy - cy) / sy) ** 2))
dry = gaussian_filter(dry + gaussian_filter(np.random.default_rng(7).normal(0, 1, elev.shape), 9) * .8, 6)

land = unary_union([g for _, g in M.LAND])
sea_ll = box(105, 32, 136, 46).segmentize(.25).difference(land).union(Polygon([(118.0, 38.2), (118.25, 37.95), (118.5, 37.65), (118.85, 37.3), (119.6, 37.2), (119.6, 38.5), (118.0, 38.5)]))
sea = unary_union([q for q in polys(project(sea_ll).buffer(0).intersection(WINDOW.buffer(20))) if q.area > 60]).simplify(.8)
lakes = [(p, project(g).buffer(0).simplify(.7)) for p, g in M.LAKES if not (p["featurecla"] == "Reservoir" or p["name"] in ("Songhua Hu", "Ulansuhai Nur"))]
lakes = [g for p, g in lakes if g.intersects(WINDOW) and g.area > 90]
rivers = []
for p, g in M.RIVERS:
    if p["featurecla"] not in ("River", "Lake Centerline"): continue
    if p["name"] == "Huang": g = g.difference(box(113.6, 34, 116.2, 37)).difference(box(118.55, 37, 120, 39))
    w = {1: 6.5, 2: 5.5, 3: 5.5, 4: 4.6, 6: 4.2}.get(int(p["scalerank"]), 3.2)
    if p["name"] == "Huang": w = 7.5
    if p["name"] in ("Onon", "Herlen", "Orhon"): w = 4.4
    for q in lines(g):
        k = LineString(pts(q.coords)).intersection(WINDOW.buffer(15))
        rivers += [(w, s.simplify(1.6)) for s in lines(k)]
for g in (M.TUUL, M.KHALKHA, M.ORSHUUN):
    k = pts(g.coords); k = np.column_stack([gaussian_filter(k[:, i], 1.6, mode="nearest") for i in (0, 1)]); rivers.append((3.6, LineString(k).simplify(1.6)))
L = {k: LineString(pts(v)) for k, v in M.LINES.items()}
taken = []                               # areas that mountains and trees must leave free

# ---------------------------------------------------------------- what is named
P = {p["name"]: p for p in M.PLACES}
# id, kind, the stops. sources.csv names the texts. The towns are placed from general knowledge.
ZHONGDU, SUPREME, DATONG, XUANDE, FUZHOU = (116.34, 39.88), (126.97, 45.49), (113.29, 40.09), (115.05, 40.61), (114.71, 41.15)
ROADS = [
    ("supreme-capital", "road", [ZHONGDU, (116.66, 39.91), (117.07, 39.98), (117.40, 40.04), (117.75, 39.88), (118.70, 39.74), (118.87, 39.89), (119.77, 40.0), (120.75, 40.62), (121.13, 41.10), (121.80, 41.60), (123.43, 41.80), (124.04, 42.53), (125.18, 44.43), SUPREME]),
    ("taizhou", "road", [SUPREME, (122.70, 45.40)]),
    ("south", "road", [ZHONGDU, (115.97, 39.48), (114.99, 38.51), (114.57, 38.14), (114.35, 36.1)]),
    ("yidu", "road", [ZHONGDU, (116.83, 38.30), (118.48, 36.68)]),
    ("gubeikou", "road", [ZHONGDU, (116.65, 40.13), (116.84, 40.37), (117.15, 40.69), (119.13, 41.57), (118.93, 42.28), (118.5, 43.3), (119.39, 43.95)]),
    ("juyong", "road", [ZHONGDU, (116.07, 40.29), (115.22, 40.38), XUANDE, (114.72, 41.03), FUZHOU]),
    ("western-capital", "road", [XUANDE, (114.09, 40.42), (113.75, 40.36), DATONG]),
    ("steppe", "trail", [FUZHOU, (115.2, 41.5), (116.35, 43.35), (117.9, 47.75), (117.25, 48.6)]),
    ("kerulen", "trail", [(117.25, 48.6), (109.35, 46.78)]),
    ("tuula", "trail", [(109.35, 46.78), (107.6, 46.72), (105.7, 47.1), (104.9, 47.72)]),
]
def river_bank(name, off, ends):
    """The line that keeps off kilometres south of a river, between two points."""
    r = shapely.line_merge(unary_union([LineString(pts(q.coords)) for p, g in M.RIVERS if p["name"] == name for q in lines(g)])); r = max(lines(r), key=lambda q: q.length)
    a, b = (Point(p) for p in pts(ends)); low = substring(r, *sorted((r.project(a), r.project(b)))); q = np.array([low.interpolate(t).coords[0] for t in np.linspace(0, low.length, int(low.length / 6))])
    q = LineString(np.column_stack([gaussian_filter(q[:, i], 3.5, mode="nearest") for i in (0, 1)])); q = max((q.parallel_offset(off, k) for k in ("left", "right")), key=lambda g: g.centroid.y)
    q = max(lines(q), key=lambda g: g.length); p = list(q.simplify(1.5).coords); p = p if p[0][0] > p[-1][0] else p[::-1]
    return LineString([a.coords[0]] + [c for c in p if c[0] < a.x - 12 and c[0] > b.x + 6] + [b.coords[0]])
# name on the map, name in places.csv or (lon, lat), symbol, size, its shift, side of the label
PLACES = [
    ("Zhongdu", "Zhongdu (Beijing)", "capital", 1.15, 52, 36, "b"), ("Western Capital", "Western Capital (Datong)", "city", 1.15, -10, 14, "b"),
    ("Northern Capital", "Northern Capital (Daming)", "city", 1.15, 0, 0, "b"), ("Eastern Capital", "Eastern Capital (Liaoyang)", "city", 1.15, 0, 0, "b"),
    ("Supreme Capital", "Supreme Capital (Huining)", "city", 1.15, 0, 0, "b"), ("Linhuang", "Linhuang", "city", 1, 0, 0, "b"), ("Taizhou", "Taizhou", "city", 1, 0, 0, "b"),
    ("Xianping", "Xianping", "city", 1, 0, 0, "b"), ("Zhongxing", "Zhongxing", "capital", 1, -10, 6, "b"), ("Qara Qoto", "Qara Qoto", "city", 1, 0, 0, "b"),
    ("Zhending", "Zhending", "city", 1, 0, 0, "b"), ("Huanzhou", "Huanzhou", "city", 1, 0, 0, "t"), ("Yehu Ridge", "Yehu Ridge 1211", "battle", 1, -28, 6, "l"),
    ("Juyong Pass", "Juyong Pass", "pass", 1, -2, -14, "t"),
    ("Burqan Qaldun", "Burqan Qaldun", "sacred", 1, 0, 0, "b"), ("Great Assembly 1206", (110.4, 48.75), "standard", 1, 14, -30, "t"),
    ("Blue Lake", "Blue Lake", "lake", 1, -30, 6, "l"), ("Dalan Baljut", "Dalan Baljut", "battle", 1, 48, 2, "r"),
    ("Ködö'e Aral", "Ködö'e Aral", "banner", .8, 0, 2, "b"), ("Black Forest", (106.75, 47.62), "forest", 1, 26, 50, "b"), ("Lake Baljuna", "Lake Baljuna", "lake", 1, -6, 0, "l"),
    ("Qalaqaljit Sands", "Qalaqaljit Sands 1203", "battle", 1, 0, 8, "l"), ("Dalan Nemürges", "Dalan Nemürges 1202", "battle", 1, 0, 26, "l"),
    ("Bu'ura Steppe", (106.58, 49.97), "battle", 1, 0, 6, "b"), ("Bayidaraq", "Bayidaraq", "battle", 1, 0, 0, "b"),
]
# people, lon, lat, size, angle, bend, tents, their number, side of the camp (below or above)
PEOPLES = [
    ("Naiman", 91.6, 46.75, 56, 12, -14, "ger", 4, 62), ("Kereyit", 104.9, 46.35, 56, -6, 14, "ger2", 4, 66), ("Merkit", 106.6, 51.05, 50, -8, 12, "ger3", 3, 56),
    ("Mongols", 113.0, 47.25, 58, -12, 12, "ger", 4, 66), ("Tatars", 114.0, 45.6, 54, -8, 14, "ger3", 4, 62), ("Onggirat", 118.7, 48.55, 38, -8, 10, "ger2", 2, 46),
    ("Jalayir", 115.2, 50.05, 38, -12, 8, "ger", 2, 46), ("Tayichi'ut", 111.9, 50.75, 40, -14, 10, "ger2", 2, 46), ("Uriangqai", 105.8, 48.7, 32, -4, 8, "ger2", 2, 42),
    ("Oyirat", 98.6, 50.1, 46, 0, 12, "tipi", 3, 54), ("Kirgisut", 93.6, 51.75, 42, 2, 12, "tipi", 3, 50), ("Tumat", 102.9, 52.0, 32, -2, 10, "tipi", 2, 44),
    ("Barqun", 110.5, 52.35, 32, -6, 10, "tipi", 2, 44), ("Önggüt", 111.3, 42.65, 38, -6, 10, "ger3", 2, 46),
]
STATES = [("The Jin Empire", 123.6, 44.35, 62, -13, -10, CINNABAR, 7), ("Western Xia", 103.2, 40.45, 58, 4, 12, "#1d4a3a", 8), ("Uighurs", 91.5, 42.55, 44, 4, 10, "#7a3b12", 5), ("Koryo", 125.5, 39.45, 30, -8, 0, "#5b4327", 2)]
WATERS = [("Selengge", 103.0, 49.75, 8, 24), ("Orqon", 103.35, 47.9, -72, 23), ("Tu'ula", 105.35, 47.55, 26, 23), ("Onan", 113.4, 49.75, -48, 24), ("Kelüren", 114.0, 48.0, -14, 24), ("Ergüne", 119.7, 50.95, -64, 24),
          ("Yellow River", 109.4, 40.15, 4, 27), ("Irtysh", 88.6, 47.5, 10, 24), ("Shira Mören", 120.4, 42.95, -8, 23), ("Liao", 122.7, 42.0, -60, 23), ("Nonni", 124.6, 47.3, -76, 24), ("Khalkha", 119.3, 47.75, 30, 21),
          ("Lake Baikal", 106.9, 52.4, -48, 28), ("Hulun Lake", 116.35, 48.85, -8, 23), ("Buir Lake", 116.2, 48.15, -8, 21), ("Bohai Sea", 119.7, 38.85, -8, 36)]
RANGES = [("Altai Mountains", 94.6, 45.7, 27, 31), ("Khangai Mountains", 98.6, 47.75, 14, 30), ("Khingan Range", 121.4, 48.1, -58, 29), ("Yin Mountains", 107.6, 41.55, -4, 25)]

add(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t"><title id="t">The Greatest of Khans: the steppe and the Jin Empire about 1200</title>')
add("<defs>")
for k, cols in enumerate([[hide(c) for c in p] for p in STYLE["peaks"]]):
    add(f'<linearGradient id="m{k}" x1="0" y1="0" x2="0" y2="1">' + "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in zip((0, .3, .58, .8), cols)) + f'<stop offset="1" stop-color="{cols[3]}" stop-opacity="0"/></linearGradient>')
add('<radialGradient id="mist"><stop offset="0" stop-color="#dcc592" stop-opacity=".95"/><stop offset=".45" stop-color="#d8bf8a" stop-opacity=".6"/><stop offset="1" stop-color="#d0b57c" stop-opacity="0"/></radialGradient>')
add('<linearGradient id="sea" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#7d8f6b"/><stop offset="1" stop-color="#3f6460"/></linearGradient>')
add('<radialGradient id="vig" cx=".5" cy=".5" r=".72"><stop offset=".62" stop-color="#3a2a12" stop-opacity="0"/><stop offset="1" stop-color="#3a2a12" stop-opacity=".55"/></radialGradient>')
add('<pattern id="scales" width="44" height="22" patternUnits="userSpaceOnUse"><g fill="none" stroke="#d9d9b4" stroke-width=".7">' +
    "".join(f'<path d="M{x-r} {y}A{r} {r} 0 0 1 {x+r} {y}"/>' for x, y in ((22, 22),) for r in (21, 14, 7)) + "".join(f'<path d="M{x-r} {y}A{r} {r} 0 0 1 {x+r} {y}"/>' for x, y in ((0, 11), (44, 11)) for r in (7,)) + "</g></pattern>")
add('<pattern id="silk" width="6" height="6" patternUnits="userSpaceOnUse"><path d="M0 1.500H6M0 4.500H6" stroke="#4a3213" stroke-width=".5" opacity=".13"/><path d="M1.500 0V6M4.500 0V6" stroke="#f3e0ae" stroke-width=".5" opacity=".14"/></pattern>')
add(f'<clipPath id="window"><rect x="{B}" y="{B}" width="{W-2*B}" height="{H-2*B}"/></clipPath>')
add('<linearGradient id="band"><stop offset="0" stop-color="#dcc592" stop-opacity="0"/><stop offset=".25" stop-color="#dcc592" stop-opacity=".8"/><stop offset=".75" stop-color="#dcc592" stop-opacity=".8"/><stop offset="1" stop-color="#dcc592" stop-opacity="0"/></linearGradient>')
add(f'<linearGradient id="bank" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{hide(STYLE["peaks"][1][0])}" stop-opacity=".75"/><stop offset="1" stop-color="{hide(STYLE["peaks"][1][1])}" stop-opacity=".05"/></linearGradient>')
symbols(); mountain_symbols()
if LOOK == "ridges": curls()
if LOOK != "peaks":
    for v in range(4): add(f'<g id="tall{v}" stroke-linecap="round" stroke-linejoin="round">'); tall_pine(0, 0, 1); add("</g>")
add("@GLYPHS@"); add("</defs>")
add('<g clip-path="url(#window)">')
add(f'<g id="ground"><rect x="{B}" y="{B}" width="{W-2*B}" height="{H-2*B}" fill="{hide(STYLE["ground"][0])}"/>')
cg = contourpy.contour_generator(gx, gy, dry, fill_type="OuterOffset")
levels = np.linspace(.1, .95, 9)
c0, c1 = (np.array([int(c[k:k + 2], 16) for k in (0, 2, 4)]) for c in STYLE["ground"])
for i, lv in enumerate(levels):
    c = c0 + (c1 - c0) * (i + 1) / len(levels)
    ps, os_ = cg.filled(lv, 1e9)
    g = unary_union([Polygon(p[o[0]:o[1]]).buffer(0) for p, o in zip(ps, os_)]).simplify(4)
    if not g.is_empty: path(d_geom(g, True), "%%%02x%02x%02x" % tuple(int(v) for v in c))
add("</g>")

inner, xia = M.LINES["inner"], M.LINES["xia"]
jin = M.LINES["jin_ne"][:4] + inner + xia[8:18] + [[102, 34], [123.4, 34], [123.6, 39.5], [124.4, 40.05], [127.6, 39.8], [140, 39.8]]
main, out = out, []; add = out.append    # a list of its own: it is drawn over the scenery, which keeps clear of it
add('<g id="realms">'); edges = []
for name, ring, col in (("jin", jin, CINNABAR), ("western-xia", xia, "#1f6358")):
    g = Polygon(pts(ring)).buffer(0).intersection(WINDOW.buffer(60)); add(f'<g id="realm-{name}" fill="{col}">')
    for w, op in ((32, .16), (20, .20), (9, .30)):     # three steps from pale to deep, only along the border
        e = g.difference(g.buffer(-w)).difference(sea.buffer(3)); edges.append(e); path(d_geom(e), col, extra=f'opacity="{op}" fill-rule="evenodd"')
    add("</g>")
b = L["xia"]; path(d_line(b.coords, True), "none", "#1f6358", 3, 'stroke-dasharray="1 9" stroke-linecap="round"')
add("</g>"); realms, out = out, main; add = out.append; edges = unary_union([e for e in edges])

if STYLE.get("grid"):                    # squares of 100 li, as on the Yu ji tu; a li was then about 560 m
    q = STYLE["grid"]; path("".join(f"M{x} {B}V{H-B}" for x in range(B, W - B, q)) + "".join(f"M{B} {y}H{W-B}" for y in range(B, H - B, q)), "none", TEXT, .7, 'id="grid" opacity=".34"')
add('<g id="water" stroke-linejoin="round" stroke-linecap="round">')
for w, extra in ((26, .22), (15, .3), (7, .45)): path(d_geom(sea.buffer(w).simplify(1.5)), "#6d8468", extra=f'opacity="{extra}"')
path(d_geom(sea), "url(#sea)", COAST, 1.1); path(d_geom(sea.buffer(-9).simplify(1)), "url(#scales)", extra='opacity=".5"')
if LOOK != "peaks":
    for wd, op in ((62, .10), (34, .13)): path("".join(d_smooth(k.coords) for w, k in rivers), "none", "#6d8468", wd, f'opacity="{op}"')
for w, k in rivers: path(d_smooth(k.coords), "none", "#2c3f38", w * .9 + 1.4)
for w, k in rivers: path(d_smooth(k.coords), "none", "#9db597", w * .9)
for g in lakes:
    path(d_geom(g), "url(#sea)", COAST, 1.1)
    if g.area > 1500: path(d_geom(g.buffer(-4)), "url(#scales)", extra='opacity=".45"')
add("</g>")
water = unary_union([sea.buffer(6)] + [g.buffer(5) for g in lakes])
rwater = unary_union([k.buffer(w / 2 + 3) for w, k in rivers])

# Names first, in a list of their own, so that the scenery can leave room for them.
main, out = out, []; add = out.append
def on(o):
    global out, add
    out = o; add = o.append
labels = []
def note(kind, g, pad=5): labels.append((kind, g)); taken.append(g.buffer(pad))
card = (B + 34, H - B - 554, 690, 520)        # title and key
taken.append(box(card[0] - 14, card[1] - 20, card[0] + card[2] + 14, card[1] + card[3] + 20)); 
compass = (W - B - 185, H - B - 175)
add('<g id="walls" stroke-linejoin="round" stroke-linecap="round">')
def mound(x, y, w, h, rot=0):
    """A short stretch of old earth bank, seen from the side."""
    top = [(-w * .52, 2), (-w * .42, -h * R(.6, .8))] + [(w * u, -h * R(.8, 1.05)) for u in (-.28, -.12, .05, .2, .31)] + [(w * .42, -h * R(.5, .8)), (w * .52, 2)]
    add(f'<g transform="translate({n(x)} {n(y)}) rotate({n(rot)})">'); path(d_smooth(top) + f"Q0 5 {n(-w*.5)} 2Z", "#b99358"); path(d_smooth(top), "none", INK, 1.3, 'opacity=".85"')
    path("".join(f"M{n(u * w)} {n(-h * .5)}l{n(R(-1.5, 1.5))} {n(h * R(.35, .55))}" for u in (-.34, -.2, -.06, .08, .22, .34)), "none", INK, .8, 'opacity=".5"'); add("</g>")
def old_wall(g, ruin):
    """A row of mounds. In a ruin they are low, and stretches are missing."""
    step = 37; ts = np.arange(10, g.length - 5, step); row = []
    for i, t in enumerate(ts):
        if ruin and i % 4 == 3: continue
        a, b = g.interpolate(t - 8), g.interpolate(t + 8); e = math.degrees(math.atan2(b.y - a.y, b.x - a.x)); e = (e + 90) % 180 - 90; q = g.interpolate(t); row.append((q.y, q.x, max(min(e, 28), -28)))
    for y, x, e in sorted(row): mound(x, y + 4, R(33, 37) if ruin else 38.5, R(7, 8) if ruin else R(9, 10), e)
for k in ("north", "outer"):
    add(f'<g id="wall-{k}" {source("wall-" + k)}' + (' opacity=".8">' if k == "north" else ">")); old_wall(L[k], k == "north"); add("</g>"); taken.append(L[k].buffer(13))
wall = L["inner"]; d = d_smooth(wall.coords); mid = Point(to_map(116.34, 39.88))
ditch = max((wall.parallel_offset(9.5, k) for k in ("left", "right")), key=lambda q: q.distance(mid))   # on the side away from the capital
for q in lines(ditch): path(d_smooth(q.simplify(1).coords), "none", INK, 3.4, 'opacity=".55"')
path(d, "none", INK, 9); path(d, "none", "#cdb083", 7.4); path(d, "none", "#8a5a28", 7, 'stroke-dasharray=".8 5" stroke-linecap="butt" opacity=".55"'); path(d, "none", "#efe3c4", 1.5, 'opacity=".7"')
for t in np.arange(8, wall.length, 74): q = wall.interpolate(t); use("tower", q.x, q.y + 3, 1.35)
taken.append(wall.buffer(16)); add("</g>")
taken.append(edges.buffer(7))            # no mountain or tree stands on the colour of a border

# Roads. The stops are in the texts; the way between two stops is the easiest one over the land of today.
steep = np.hypot(*np.gradient(elev, 5000)); hard = 1 + (steep / .012) ** 1.6 + 60 * shapely.contains_xy(unary_union([sea] + lakes).buffer(4), gx, gy)
swerve = gaussian_filter(np.random.default_rng(1124).normal(0, 1, elev.shape), 5); hard *= np.exp(.45 * swerve / swerve.std())   # so that the ways over flat land are not ruled lines
def way(stops):
    cell = lambda p: tuple(int(np.clip(round((v - o) / 5), 0, m - 1)) for v, o, m in ((p[1], gy[0, 0], gx.shape[0]), (p[0], gx[0, 0], gx.shape[1])))
    p, q = pts(stops), []
    for a, b in zip(p[:-1], p[1:]):
        r, _ = route_through_array(hard, cell(a), cell(b), fully_connected=True, geometric=True); r = np.array([(gx[i, j], gy[i, j]) for i, j in r], float); r[0], r[-1] = a, b
        if len(r) > 6: r[1:-1] = np.column_stack([gaussian_filter(r[:, k], 1.8, mode="nearest") for k in (0, 1)])[1:-1]
        q += list(r[:-1])
    return LineString(q + [p[-1]]).simplify(1.2)
def draw_road(g, kind):
    d = "".join(d_smooth(k.coords) for k in lines(g))
    if kind == "road": path(d, "none", INK, 5.4, 'opacity=".62"'); path(d, "none", "#f3ead2", 3)
    else: path(d, "none", SILK, 5, 'opacity=".55"'); path(d, "none", "#5b4327", 2.6, 'stroke-dasharray="11 7" opacity=".9"')
add('<g id="roads" stroke-linejoin="round" stroke-linecap="round">')
for name, kind, stops in ROADS:
    g = way(stops) if name != "kerulen" else river_bank("Herlen", 13, stops)
    g = g.intersection(WINDOW.buffer(5)); add(f'<g id="road-{name}" {source("road-" + name)} data-kind="{kind}">'); draw_road(g, kind); add("</g>"); taken.append(g.buffer(7))
for t, lo, la, rot in (("to the Southern Capital", 113.3, 37.05, 0), ("to Yidu", 119.05, 36.98, 0)): note(t, letters(t, *map(float, to_map(lo, la)), ITALIC, 22, "#5b4327", rot=rot), 2)
add("</g>")

add('<g id="places">')
SIZE = {"capital": (54, 72), "city": (28, 38), "pass": (39, 40), "battle": (21, 37), "banner": (20, 81), "forest": (52, 62), "sacred": (62, 87), "standard": (20, 81), "lake": (28, 27)}
for name, src, sym, s, dx, dy, side in PLACES:
    lo, la = (float(P[src]["lon"]), float(P[src]["lat"])) if isinstance(src, str) and src in P else (src if not isinstance(src, str) else next((float(p["lon"]), float(p["lat"])) for p in M.PLACES if p["name"].startswith(src)))
    tx, ty = to_map(lo, la); x, y = tx + dx, ty + dy + 8
    k = "place-" + slug(name); add(f'<g id="{k}" {source(k)} data-kind="{sym}" data-lon="{lo}" data-lat="{la}" data-x="{n(tx)}" data-y="{n(ty)}">')
    if math.hypot(dx, dy) > 12: path(f"M{n(tx)} {n(ty)}L{n(x)} {n(y-8)}", "none", TEXT, 1.8, 'stroke-dasharray="3 3"'); add(f'<circle cx="{n(tx)}" cy="{n(ty)}" r="4" fill="{CINNABAR}" stroke="{SILK}" stroke-width="1.500"/>')
    use(sym, x, y, s)
    hw, hh = SIZE[sym]; hw *= s; hh *= s
    big = sym == "capital"; fs = 40 if big else 29 if sym in ("city", "pass") else 32 if sym == "sacred" else 28
    col = CINNABAR if sym in ("battle", "capital", "standard") else INK
    lx, ly, an = {"b": (x, y + fs * .86, "middle"), "t": (x, y - hh - 9, "middle"), "l": (x - hw - 7, y - hh * .5 + fs * .25, "end"), "r": (x + hw + 7, y - hh * .5 + fs * .25, "start")}[side]
    note(name, letters(name, lx, ly, CAPS if big or sym in ("sacred", "standard") else ROMAN, fs, col, an), 3)
    g = box(x - hw, y - hh, x + hw, y + 3); note("icon " + name, g, 3); add("</g>")
add("</g>")
add('<g id="states">')
for name, lo, la, fs, rot, bend, col, tr in STATES:
    add(f'<g {source("state-" + slug(name))}>'); note(name, letters(name, *map(float, to_map(lo, la)), CAPS, fs, col, rot=rot, bend=bend, track=tr, hw=.13), 2); add("</g>")
add('</g><g id="peoples">')
for name, lo, la, fs, rot, bend, sym, k, dy in PEOPLES:
    x, y = map(float, to_map(lo, la)); add(f'<g {source("people-" + slug(name))}>')
    note(name, letters(name, x, y, CAPS, fs, "#3b2413" if sym != "tipi" else "#234a36", rot=rot, bend=bend, track=fs * .09, hw=.16), 2)
    s = 1.15 if k > 2 else 1; step = 46 * s
    for i in range(k):
        cx, cy = x + (i - (k - 1) / 2) * step, y + dy + (0 if i % 2 else 9) + math.sin(math.radians(rot)) * (i - (k - 1) / 2) * step
        use(sym, cx, cy, s * (1 if i % 2 else .88)); note("icon " + name, box(cx - 21 * s, cy - 35 * s, cx + 21 * s, cy + 2), 3)
    if k == 4: e = -2.75 if name == "Naiman" else 2.75; cx, cy = x + e * step, y + dy + 9 + math.sin(math.radians(rot)) * e * step; use("cart", cx, cy, 1.1, e < 0); note("icon " + name, box(cx - 30, cy - 34, cx + 30, cy + 2), 3)
    add("</g>")
add('</g><g id="names">')
for name, lo, la, rot, fs in WATERS: source("water-" + slug(name)); note(name, letters(name, *map(float, to_map(lo, la)), ITALIC, fs, "#f3ecd6" if name in ("Bohai Sea",) else "#123c47", rot=rot, halo="#4a6b62" if name == "Bohai Sea" else SILK), 1)
for name, lo, la, rot, fs in RANGES: source("range-" + slug(name)); note(name, letters(name, *map(float, to_map(lo, la)), ITALIC, fs, "#5b3a1a", rot=rot, track=2), 2)
source("range-gobi"); note("Gobi", letters("G O B I", *map(float, to_map(105.4, 43.5)), CAPS, 70, "#6b3f14", rot=2, track=14, op=.85), 4)
add("</g>")
names = out
bad = [(a[0], b[0]) for i, a in enumerate(labels) for b in labels[i + 1:] if a[1].intersection(b[1]).area > 12 and a[0].replace("icon ", "") != b[0].replace("icon ", "")]
print("overlaps:", bad)
print("hidden by the key or the frame:", [k for k, g in labels if g.intersects(taken[0]) or not WINDOW.buffer(-8).contains(g)])

# Horses run free in the open steppe.
on([]); add('<g id="horses">')
for lo, la, k, f in ((109.6, 45.2, 3, 1), (100.6, 45.1, 2, -1), (117.6, 45.7, 2, -1)):
    x, y = map(float, to_map(lo, la))
    for i in range(k):
        hx, hy = x + i * 62 - 60, y + (i % 2) * 26
        add(f'<g color="{("#6b3a1c", "#2f2620", "#a8793f")[i % 3]}">'); use("horse", hx, hy, 1, f < 0); add("</g>"); taken.append(box(hx - 52, hy - 54, hx + 52, hy + 6))
add("</g>"); horses = out

# ---------------------------------------------------------------- mountains, trees, grass and dunes
free = prep(unary_union(taken)); wet = prep(water); river = prep(rwater)
scenery, placed = [], []
# A slow swell opens valleys, so that the peaks gather in ranges and do not cover the land evenly.
swell = gaussian_filter(np.random.default_rng(12).normal(0, 1, elev.shape), 13); swell *= 150 / swell.std()
height, floor = relief + swell, np.full(relief.shape, 540.0)
# These ranges are broad and low, so the rule alone would leave them bare.
for ll in ([(119.6, 45.0), (120.8, 47.0), (121.9, 49.0), (122.6, 50.8)], [(106.6, 41.1), (109.0, 41.2), (111.4, 41.2)]):
    near = shapely.distance(LineString(pts(ll)), shapely.points(gx, gy)) < (125 if ll[0][0] > 115 else 80)
    height[near] += 400; floor[near] = 250
cand = [(height[i, j] + R(-120, 120), gx[i, j], gy[i, j]) for i in range(8, gx.shape[0] - 6, 3) for j in range(8, gx.shape[1] - 6, 3) if relief[i, j] > floor[i, j] and height[i, j] > 730]
def curl(x, y, w):
    """In the misty style, let a band of mist lie across the foot of the range."""
    if STYLE.get("ridges"):
        s = w / 135 * R(.85, 1.15); add(f'<use href="#curl{random.randrange(5)}" transform="translate({n(x + R(-.2, .2) * w)} {n(y + R(1, 5))}) scale({random.choice((1, -1)) * s:.2f} {min(s, 1.5):.2f})"/>')
SPAN = {"L": (118, 56), "M": (82, 34), "S": (44, 18)} if LOOK == "ridges" else {"L": (122, 60), "M": (86, 38), "S": (50, 18)} if LOOK == "crags" else {"L": (100, 66), "M": (66, 40), "S": (36, 20)}
FOOT = {"ridges": {"L": 80, "M": 58, "S": 28}, "crags": {"L": 64, "M": 46, "S": 30}}.get(LOOK, {"L": 57, "M": 40, "S": 27})   # half the drawn width
border = prep(edges)
for r, x, y in sorted(cand, reverse=True):
    first = "L" if r > 940 else "M" if r > 800 else "S"
    for kind in {"L": "LM", "M": "M", "S": "S"}[first]:   # where a large group has no room, try a smaller one
        if random.random() > (1 if kind == first == "L" else .5 if kind == "M" else .16): continue
        big = R(1.35, 1.75) + max(min(r, 2100) - 940, 0) / 2000 if kind == "L" else R(1.35, 1.75) if kind == "M" else R(1.2, 1.6)
        w, h = SPAN[kind][0] * big, SPAN[kind][1] * big
        q = np.array(placed or [(-9e9, 0, 0, 0)])
        if np.any((abs(x - q[:, 0]) < (w + q[:, 2]) * .40) & (abs(y - q[:, 1]) < (h + q[:, 3]) * .37)): continue
        body = Polygon([(x - w * .48, y + 5), (x - w * .2, y - h), (x + w * .2, y - h), (x + w * .48, y + 5)])
        if free.intersects(body) or wet.intersects(body) or river.intersects(box(x - w * .3, y - h * .4, x + w * .3, y)): continue
        foot = Polygon([(x - FOOT[kind] * big, y + 9 * big), (x - w * .3, y - h), (x + w * .3, y - h), (x + FOOT[kind] * big, y + 9 * big)])
        if border.intersects(foot): continue          # no mountain stands on the colour of a border
        placed.append((x, y, w, h)); e = grid(elev, x, y); tone = "o" if grid(dry, x, y) > .62 and e < 2300 else "b" if e > 1900 else "g"
        k = f"p{tone}{kind}{random.randrange(KINDS[kind])}"
        scenery.append((y, lambda k=k, x=x, y=y, w=w, h=h, big=big, f=random.choice((1, -1)): (mist(x + R(-20, 20), y + 4, w * .8, h * .26, .75), add(f'<use href="#{k}" transform="translate({n(x)} {n(y)}) scale({f * big:.2f} {big:.2f})"/>'), kind != "S" and curl(x, y, w)))) 
        break
hills = prep(unary_union([box(x - w * .5, y - h, x + w * .5, y + 3) for x, y, w, h in placed]))
def scatter(count, gap, ok, size, make):
    done = []
    for _ in range(count):
        x, y = R(B + 14, W - B - 14), R(B + 30, H - B - 8)
        if not ok(x, y) or (done and np.any(np.all(abs(np.array(done) - (x, y)) < (gap, gap * .55), axis=1))): continue
        g = box(x - size[0], y - size[1], x + size[0], y + 2)
        if free.intersects(g) or wet.intersects(g) or river.intersects(g) or hills.intersects(g): continue
        done.append((x, y)); make(x, y)
def lonlat(x, y): return inv(x - B + X0, Y1 - y + B)
def wooded(x, y):
    lo, la = lonlat(x, y); return (la > 50.1 and grid(dry, x, y) < .3) or (lo > 120.7 and la > 46.8 and lo < 123.2) or (lo > 125.6 and la < 46.5 and la > 41) or (lo > 105.5 and lo < 111 and la > 48.6)
def grove(x, y):
    if LOOK != "peaks" and random.random() < .4:
        for q in range(random.choice((1, 2, 2))): a, b = x + q * 15 - 7, y + R(-5, 4); scenery.append((b, lambda q=(random.randrange(4), a, b, R(.62, .8)): use(f"tall{q[0]}", q[1], q[2], round(q[3], 2))))
        return
    t = random.choice("001")
    for _ in range(random.choice((1, 2, 2))): a, b = x + R(-15, 15), y + R(-7, 5); scenery.append((b, lambda q=(a, b, R(.8, 1.15), t): pine(*q)))
taken.append(box(W - B - 130, B, W - B, B + 190)); free = prep(unary_union(taken))
scatter(5200, 46, wooded, (24, 34), grove)
scatter(2600, 74, lambda x, y: grid(dry, x, y) < .42 and not wooded(x, y), (13, 14), lambda x, y: scenery.append((y, lambda: use("grass", x, y, 1.2))))
scatter(2200, 84, lambda x, y: grid(dry, x, y) > .62, (36, 16), lambda x, y: scenery.append((y, lambda: use("dune", x, y, 1.1))))
if STYLE.get("ridges"):                  # bands of mist drift over the open country too
    scatter(700, 330, lambda x, y: grid(dry, x, y) < .5, (95, 22), lambda x, y: scenery.append((y - 40, lambda: add(f'<use href="#curl{random.randrange(5)}" transform="translate({n(x)} {n(y)}) scale({random.choice((1, -1)) * R(1.1, 1.5):.2f} 1.5)"/>'))))
if LOOK == "crags":                      # low green land, like the banks and islets of the painting
    def bank(x, y):
        w = R(52, 96); top = [(x + w * u, y - 9 * (1 - u * u) ** .8 * R(.75, 1.15)) for u in np.linspace(-1, 1, 9)]; low = [(x + w * u, y + 4 * (1 - u * u)) for u in np.linspace(.8, -.8, 5)]
        def make():
            path(d_smooth(top + low, True), "url(#bank)"); path(d_smooth(top[1:-1]), "none", MLINE, .7, 'opacity=".45"')
            path("".join(f"M{n(x + R(-.7, .7) * w)} {n(y - R(5, 9))}h.1" for _ in range(9)), "none", "#1c2b1e", 2.4, 'stroke-linecap="round" opacity=".6"')
        scenery.append((y - 60, make))
    scatter(1500, 205, lambda x, y: grid(dry, x, y) < .42, (84, 15), bank)
on(main); add('<g id="scenery">')
for _, f in sorted(scenery, key=lambda s: s[0]): f()
add("</g>"); out.extend(realms); out.extend(horses); out.extend(names)
print("mountains", len(placed), "scenery", len(scenery))

if STYLE.get("speckle"):                 # worn stone: pits and a few cracks
    q = random.Random(1136); spots = lambda k: "".join(f"M{q.uniform(B, W-B):.0f} {q.uniform(B, H-B):.0f}h.1" for _ in range(k))
    for k, w, op in ((2600, 1.4, .4), (700, 2.6, .3), (90, 5, .22)): path(spots(k), "none", TEXT, w, f'stroke-linecap="round" opacity="{op}"')
    for _ in range(7):
        x, y, a = q.uniform(B, W - B), q.uniform(B, H - B), q.uniform(0, 6.3); p = [(x, y)]
        for _ in range(q.randrange(9, 22)): a += q.uniform(-.5, .5); x += 26 * math.cos(a); y += 26 * math.sin(a); p.append((x, y))
        path(d_line(p), "none", TEXT, 1.3, 'opacity=".38"')
add('<g id="seals">')
seal(W - B - 112, B + 34, 78, "可汗之汗"); seal(W - B - 96, B + 126, 46, "草原", True)
add("</g>")
add(f'<rect x="{B}" y="{B}" width="{W-2*B}" height="{H-2*B}" fill="url(#silk)"/><rect x="{B}" y="{B}" width="{W-2*B}" height="{H-2*B}" fill="url(#vig)"/>')

# ---------------------------------------------------------------- compass
cx, cy = compass; add(f'<g id="compass" stroke-linejoin="round"><circle cx="{cx}" cy="{cy}" r="96" fill="{SILK}" stroke="{INK}" stroke-width="2.500"/><circle cx="{cx}" cy="{cy}" r="88" fill="none" stroke="{GOLD}" stroke-width="5"/><circle cx="{cx}" cy="{cy}" r="52" fill="none" stroke="{INK}" stroke-width="1.200"/>')
path(f"M{cx} {cy-36}L{cx+6.5} {cy}L{cx} {cy+36}L{cx-6.5} {cy}Z", "#f8f0dc", INK, 1.3); path(f"M{cx} {cy+36}L{cx+6.5} {cy}H{cx-6.5}Z", CINNABAR, INK, 1.3)   # the needle was said to point south
add(f'<circle cx="{cx}" cy="{cy}" r="3.500" fill="{GOLD}" stroke="{INK}" stroke-width="1"/>')
for c, a in zip("北東南西", (0, 90, 180, 270)): q = math.radians(a); letters(c, cx + 69 * math.sin(q), cy - 69 * math.cos(q) + 10.5, KAI, 28, CINNABAR if c == "南" else INK, halo=None)
north = math.atan2(*(np.array(to_map(*[v for v in (lonlat(cx, cy)[0], lonlat(cx, cy)[1] + 1)])) - np.array([cx, cy])) * np.array([1, -1]))
add("</g>")
c = out.index(next(o for o in out if o.startswith('<g id="compass"'))); out[c] = out[c].replace('<g id="compass"', f'<g id="compass" transform="rotate({math.degrees(north):.1f} {cx} {cy})"')
letters("N", cx + 112 * math.sin(north), cy - 112 * math.cos(north) + 11, CAPS, 34, "#f3ecd6", halo="#3f6460")

# ---------------------------------------------------------------- title and key
x, y, w, h = card; add('<g id="key">')
path(f"M{x} {y}H{x+w}V{y+h}H{x}Z", "#dcc593", INK, 1.6); add(f'<rect x="{x+9}" y="{y+9}" width="{w-18}" height="{h-18}" fill="none" stroke="{CINNABAR}" stroke-width="3"/>')
for yy in (y, y + h):                      # the rollers of a scroll
    add(f'<rect x="{x-18}" y="{yy-11}" width="{w+36}" height="22" rx="9" fill="{CINNABAR}" stroke="{INK}" stroke-width="2.400"/>'); path(f"M{x-8} {yy-4}H{x+w+8}", "none", "#e58a6a", 2.5, 'stroke-linecap="round" opacity=".8"')
    for xx in (x - 24, x + w + 24): add(f'<rect x="{xx-9}" y="{yy-15}" width="18" height="30" rx="6" fill="{GOLD}" stroke="{INK}" stroke-width="2.200"/>')
letters("The Greatest of Khans", x + w / 2, y + 78, CAPS, 59, CINNABAR, halo=None); letters("The steppe and the Jin Empire about the year 1200", x + w / 2, y + 117, ITALIC, 26, INK, halo=None)
path(f"M{x+60} {y+136}H{x+w-60}", "none", GOLD, 3)
KEY = [("capital", .62, "Capital"), ("city", 1, "Walled town"), ("pass", .72, "Mountain pass"), ("battle", 1, "Battle or raid"), ("ger", 1, "Steppe people"), ("tipi", 1, "Forest people"), ("lake", 1, "Storied lake"), ("banner", .55, "Gathering place"), ("tower", 1.7, "Border wall"), ("oldwall", 1, "Old earth wall"), ("road", 1, "Road"), ("trail", 1, "Steppe trail")]
for i, (k, s, t) in enumerate(KEY):
    kx, ky = x + 68 + (i % 3) * 214, y + 194 + (i // 3) * 68
    if k == "tower": path(f"M{kx-26} {ky-3}H{kx+30}", "none", INK, 13); path(f"M{kx-26} {ky-3}H{kx+30}", "none", "#cdb083", 9.5); path(f"M{kx-26} {ky-3}H{kx+30}", "none", "#8a5a28", 9, 'stroke-dasharray=".8 5" opacity=".55"')
    if k == "oldwall":
        for q in (-20, 19): mound(kx + q, ky, 39, 10)
    elif k in ("road", "trail"): add('<g stroke-linecap="round">'); draw_road(LineString([(kx - 28, ky + 1), (kx - 10, ky - 9), (kx + 8, ky - 9), (kx + 28, ky - 17)]), k); add("</g>")
    else: use(k, kx, ky, s)
    letters(t, kx + 40, ky - 6, ROMAN, 21, INK, "start", halo=None)
kx, ky = x + 60, y + h - 40
for i in range(5): add(f'<rect x="{kx+i*100}" y="{ky}" width="100" height="9" fill="{(TEXT, "#f8f0dc")[i % 2]}" stroke="{TEXT}" stroke-width="1.600"/>')
letters("0", kx, ky - 8, ROMAN, 22, INK, halo=None); letters("500 km", kx + 500, ky - 8, ROMAN, 22, INK, halo=None)
add("</g></g>")

# ---------------------------------------------------------------- frame, after the Yingzao Fashi (1103)
# Graded blue borders, a white line, and the winding water pattern called "incense seal" (juan 14 and 33).
AZ, MA, POWDER = ("#2c4c61", "#44708a", "#86a7b3", "#cfd6c8"), ("#45594a", "#6b8468", "#99ad8b", "#c8cda6"), "#ece2c6"
E, C = 16, (B - 38 - 2) / 7              # width of the graded borders, and of the winding band
add(f'<g id="frame" {source("style-frame")}>'); path(f"M0 0H{W}V{H}H0ZM{B} {B}V{H-B}H{W-B}V{B}Z", POWDER, extra='fill-rule="evenodd"')
def ring(a, w, col): add(f'<rect x="{n(a+w/2)}" y="{n(a+w/2)}" width="{n(W-2*a-w)}" height="{n(H-2*a-w)}" fill="none" stroke="{col}" stroke-width="{n(w)}"/>')
for i, c in enumerate(AZ): ring(2 + i * E / 4, E / 4 + .3, c); ring(B - 2 - (i + 1) * E / 4, E / 4 + .3, c)     # dark outside, pale towards the pattern
ring(0, 2, INK); ring(B - 2, 2, INK); ring(2 + E, .9, INK); ring(B - 3 - E, .9, INK)
I = 2 + E + 3                             # where the pattern begins
# One endless band on a grid of 7 by 7, traced from the plate: in from the left, round to the middle, and out again.
SEAL_PATH = [(0, 6), (6, 6), (6, 1), (2, 1), (2, 4), (4, 4), (4, 3), (3, 3), (3, 2), (5, 2), (5, 5), (1, 5), (1, 0), (7, 0)]
FOLDS = [(1, 0, 1), (2, 1, 1), (3, 2, 1), (4, 4, -1), (5, 5, -1), (6, 6, -1)]     # corners that are folded, dark in the plate
def winding(k):
    """The pattern k times, drawn flat and quiet."""
    g = C; X, Y = lambda v: n(v * g), lambda v: n(I + v * C); d, t = f"M{X(.5)} {Y(0)}", ""
    for i in range(k):
        d += "".join(f"L{X(i * 7 + (a + .5 if a < 7 or i < k - 1 else 7))} {Y(b + .5)}" for a, b in SEAL_PATH)
        for a, b, q in FOLDS: a, b = (a, b) if q > 0 else (a + 1, b + 1); t += f"M{X(i * 7 + a)} {Y(b)}h{n(q * g)}L{X(i * 7 + a)} {Y(b + q)}Z"
    path(f"M0 {n(I)}h{n(k * 7 * C)}v{n(7 * C)}H0Z", MA[1]); path(d, "none", MA[0], C, 'stroke-linejoin="miter"'); path(d, "none", MA[2], C - 2.6, 'stroke-linejoin="miter"'); path(t, MA[0])
M_ = I + 7 * C + 3                       # the pattern stops at the corner flowers
for i, (L_, tr) in enumerate(((W - 2 * M_, f"translate({M_} 0)"), (W - 2 * M_, f"translate({W-M_} {H}) rotate(180)"), (H - 2 * M_, f"translate({W} {M_}) rotate(90)"), (H - 2 * M_, f"translate(0 {H-M_}) rotate(-90)"))):
    add(f'<g transform="{tr}">'); path(f"M0 {n(I)}H{n(L_)}V{n(I+7*C)}H0Z", MA[1])     # a plain green field, darker at its edges
    for a, w, c in ((0, 4, MA[0]), (4, 5, MA[2])):
        for y in (I + a, I + 7 * C - a - w): path(f"M0 {n(y+w/2)}H{n(L_)}", "none", c, w)
    k = 3; r = k * 7 * C                  # the pattern only near the corners, like the ends of a painted beam
    winding(k); add(f'<g transform="translate({n(L_ - r)} 0)">'); winding(k); add("</g>")
    for x in (r, L_ - r): path(f"M{n(x)} {n(I)}v{n(7*C)}", "none", POWDER, 5); path(f"M{n(x-2.5)} {n(I)}v{n(7*C)}M{n(x+2.5)} {n(I)}v{n(7*C)}", "none", INK, .9)
    path(f"M0 {n(I)}H{n(L_)}V{n(I+7*C)}H0Z", "none", INK, 1.4); add("</g>")
q = 7 * C / 2
def calyx(r): return d_smooth([(r * k * math.cos(a), r * k * math.sin(a)) for j in range(4) for t, k in ((-.62, .80), (-.42, .93), (-.18, .94), (0, 1.05), (.18, .94), (.42, .93), (.62, .80)) for a in (j * math.pi / 2 + t,)], True)
for cx in (I + q, W - I - q):             # in the corners, a flower in the shape of a persimmon calyx
    for cy in (I + q, H - I - q):
        add(f'<g transform="translate({n(cx)} {n(cy)})">'); path(f"M{n(-q)} {n(-q)}H{n(q)}V{n(q)}H{n(-q)}Z", MA[0], INK, 1.4); path(f"M{n(-q+4)} {n(-q+4)}H{n(q-4)}V{n(q-4)}H{n(-q+4)}Z", MA[1], MA[2], 1.2)
        for r, c in ((.93, POWDER), (.88, AZ[0]), (.76, AZ[1]), (.64, AZ[2]), (.53, AZ[3])): path(calyx(q * r), c)
        for m, r0, c in ((8, .33, MA[0]), (8, .27, MA[1])): path("".join(f"M0 0C{n(q*r0*1.3*math.cos(a-.5))} {n(q*r0*1.3*math.sin(a-.5))} {n(q*r0*1.5*math.cos(a-.12))} {n(q*r0*1.5*math.sin(a-.12))} {n(q*r0*1.5*math.cos(a))} {n(q*r0*1.5*math.sin(a))}C{n(q*r0*1.5*math.cos(a+.12))} {n(q*r0*1.5*math.sin(a+.12))} {n(q*r0*1.3*math.cos(a+.5))} {n(q*r0*1.3*math.sin(a+.5))} 0 0Z" for a in np.arange(m) * math.pi / 4), c, POWDER, .8)
        add(f'<circle r="{n(q*.13)}" fill="{GOLD}" stroke="{INK}" stroke-width=".8"/></g>')
add("</g></svg>")
svg = "\n".join(out).replace("@GLYPHS@", "".join(f'<path id="{i}" d="{d}"/>' for i, d in GLYPHS.values()))
svg = recolour(svg, NAME)
for k in ("land-relief land-coast land-yellow-river land-lakes wall-line wall-form realm-jin realm-western-xia symbol-ger symbol-forest-tent symbol-cart symbol-banner symbol-white-standard symbol-swords symbol-capital symbol-city symbol-pass "
          "symbol-lake scenery-horses scenery-trees scenery-pines scenery-grass scenery-dunes scenery-camps style-mountains style-crags style-banks style-borders style-mist style-silk style-colours style-frame style-seals style-directions style-letters title").split(): source(k)
if USED != set(SOURCES): sys.exit(f"sources.csv: no row for {sorted(USED - set(SOURCES))}, nothing drawn for {sorted(set(SOURCES) - USED)}")
if NAME == "mist":
    GROUPS = [("place", "Places"), ("people", "Peoples"), ("state", "States"), ("water", "Waters"), ("range", "Mountains and desert"), ("land", "The land"), ("wall", "Walls"), ("realm", "Borders"), ("road", "Roads"), ("symbol", "Symbols"), ("scenery", "Scenery"), ("style", "Style"), ("title", "Title")]
    with open(os.path.join(M.HERE, "sources_intro.md"), encoding="utf-8") as f: md = f.read()
    count = {b: sum(q["basis"] == b for q in SOURCES.values()) for b in ("checked", "measured", "seen", "general", "guess", "invented")}
    md = md.replace("@COUNTS@", ", ".join(f"{v} {b}" for b, v in count.items()))
    loose = [i for i, q in SOURCES.items() if (q["basis"] in ("guess", "invented") or q["position"] == "guess") and not q["made_up"] and i not in ("land-yellow-river",)]
    if loose: sys.exit(f"sources.csv: say what is made up for {loose}")
    md = md.replace("@MADEUP@", "\n".join(f"- **{q['shown']}:** {q['made_up']}." for q in SOURCES.values() if q["made_up"]))
    for g, t in GROUPS:
        md += f"\n## {t}\n\n| On the map | Basis | Position | What it rests on | Doubts and choices |\n| --- | --- | --- | --- | --- |\n"
        md += "".join(f"| {q['shown']} | {q['basis']} | {q['position']} | {q['source']} | {q['doubt']} |\n" for i, q in SOURCES.items() if i.split("-")[0] == g)
    with open(os.path.join(M.HERE, "sources.md"), "w", encoding="utf-8") as f: f.write(md)
    print("sources:", count)
name = "illustrated-map.svg" if NAME == "mist" else f"candidates/{NAME}.svg"
os.makedirs(os.path.join(M.HERE, "candidates"), exist_ok=True)
with open(os.path.join(M.HERE, name), "w") as f: f.write(svg)
print(name, len(svg) // 1024, "KB", W, "x", H)
