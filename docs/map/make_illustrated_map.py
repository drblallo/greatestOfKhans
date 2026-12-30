"""Draw the map of make_map.py as a painted scroll, in one of the styles of styles.py.

Everything is vector and made by this script. Land, water, walls, places and peoples come
from the same data as make_map.py, and the mountains stand where the elevation data has
rugged country. Trees, grass, dunes, clouds, camps and horses are decoration.

    build/map-env/bin/python docs/map/make_illustrated_map.py [folder for downloaded data] [style]

The style "mist" is illustrated-map.svg; the others go to the folder candidates.

Where things come from is kept in sources.csv, not in comments here. Everything drawn must have a
row there: what it rests on, the passage, the doubts, and what is made up. The script stops if a row
is missing or left over, or if a guess does not say what is made up. It writes the table for reading
to sources.md. Places, peoples, states, waters, ranges, roads and herds are checked as they are
drawn. The rows for style, scenery and symbols are named in a list near the end: add to it by hand
when you draw something new. What the texts say is in ../references.md.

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
from shapely.geometry import LineString, MultiPoint, MultiPolygon, Point, Polygon, box
from shapely.ops import substring, unary_union
from skimage.graph import route_through_array
from shapely.prepared import prep
import contourpy
import make_map as M
import json
import hexes, regions
from shapely.ops import linemerge
from styles import STYLES, recolour

NAME = sys.argv[2] if len(sys.argv) > 2 else "scroll"
TEXTURE = sys.argv[3] if len(sys.argv) > 3 else "plain" if len(sys.argv) > 2 else "silk"       # "silk" lays the look of old silk over the whole picture
HEX = "hex" in sys.argv[4:]                # lay the hexes of the board over the picture, and write hexes.csv
REGIONS = "regions" in sys.argv[4:]        # the same with regions in place of hexes, and write regions.json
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
def lonlat(x, y): return inv(x - B + X0, Y1 - y + B)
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
def font(pkg, part, version="0.4.0"):
    tgz = M.fetch(f"https://registry.npmjs.org/@expo-google-fonts/{pkg}/-/{pkg}-{version}.tgz", pkg + ".tgz")
    with tarfile.open(tgz) as t:
        m = next(m for m in t.getmembers() if m.name.endswith(".ttf") and part in m.name)
        p = os.path.join(M.DATA, os.path.basename(m.name))
        with open(f"{p}.{os.getpid()}", "wb") as f: f.write(t.extractfile(m).read())
        os.replace(f.name, p)
    return M.fm.FontProperties(fname=p)
CAPS, ROMAN, ITALIC = font("marcellus-sc", "_400Regular.ttf", "0.4.1"), font("marcellus", "_400Regular.ttf", "0.4.1"), font("alegreya", "_500Medium_Italic.ttf", "0.4.2")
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
    fill = {INK: TEXT, CINNABAR: REDTEXT}.get(fill, fill); said, s = s, s.replace("'", "’")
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
    add(f'<g role="img" aria-label="{said}"' + (f' opacity="{op}"' if op != 1 else "") + ">")
    if halo: add(f'<g fill="none" stroke="{halo}" stroke-width="{hw*EM:.0f}" stroke-linejoin="round" opacity=".62">{uses}</g>')
    firm = "" if fp is ITALIC or fp is KAI else f' stroke="{fill}" stroke-width="{EM * .022:.0f}" stroke-linejoin="round"'; add(f'<g fill="{fill}"{firm}>{uses}</g></g>')
    return unary_union(areas).convex_hull

# ---------------------------------------------------------------- things to draw
SUN = (.72, .33)                        # the light comes from the upper left: a shadow runs this far right and down for each unit of height
SHADOWS, SHAPES, SPOT = [], {}, [0, 0, 1]   # all shadows, joined at the end into one even layer under everything; those of the symbols; where a hill stands
def ellipse(x, y, a, b): return affinity.translate(affinity.scale(Point(0, 0).buffer(1), a, b), x, y)
def put(g, x=0, y=0, k=1): SHADOWS.append(affinity.translate(affinity.scale(g, k, k, origin=(0, 0)), x, y))
def cast(outline, base=0, whole=False):
    """The shadow on the ground of something with this outline. With whole, of a solid block; otherwise strip by strip, as for a hill."""
    foot = [(x, base) for x, y in outline]; top = [(x + (base - y) * SUN[0], base + (base - y) * SUN[1]) for x, y in outline]
    g = MultiPoint(foot + top).convex_hull if whole else unary_union([MultiPoint([foot[i], foot[i + 1], top[i], top[i + 1]]).convex_hull.buffer(.01) for i in range(len(top) - 1)])
    name = next((m.group(1) for q in reversed(out[-60:]) for m in [re.match(r'<g id="([^"]+)"', q)] if m), None) if DEFINING else None
    if name: SHAPES[name] = unary_union([SHAPES.get(name, g), g])
    else: put(g, *SPOT)
DEFINING = False
def shade(d, op=.3):
    """A side that the light does not reach."""
    path(d, "#3a2a12", extra=f'opacity="{op}"')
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
        u, v, sg = u0, F(u0), 1; spur = [(cx + w * u, base - h * v)]
        for q in range(6): u += sg * R(.012, .05) * (1 if q % 3 else -.8); v -= k * R(.1, .15); spur.append((cx + w * u, base - h * max(v, 0)))
        edge = [(cx + w * q, base - h * F(q) * .99) for q in np.linspace(u0 + sg * wd * .8, u0, 6)]
        path(d_smooth(edge) + "L" + d_smooth(spur)[1:] + "Z", MLINE, extra='opacity=".2"')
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
def hill(cx, base, w, h, tone, tops, folds=3, line=.9, rough=.02):
    """One hill. tops lists summits as (place, height, reach to the left, reach to the right, roundness)."""
    us = np.linspace(-1, 1, 49); f = np.zeros(49)
    for u0, k, wl, wr, p in tops: f = np.maximum(f, k * np.exp(-(np.abs(us - u0) / np.where(us < u0, wl, wr)) ** p))
    f = gaussian_filter(f, 1.1) + gaussian_filter(np.array([R(-1, 1) for _ in us]), 1.3) * rough * 3; f = np.maximum(f, 0) * np.clip((1 - np.abs(us)) * 5, 0, 1); f /= f.max()
    F = lambda u: float(np.interp(u, us, f)); at = lambda u, v: (cx + w * u, base - h * v)
    crest = [at(u, v) for u, v in zip(us, f)]
    if line: cast(crest[::2], base)
    path(d_smooth(crest[::2] + [(cx + w * u, base + min(w * .07, 4.5) * (1 - u * u)) for u in (.7, .35, 0, -.35, -.7)]) + "Z", f"url(#m{tone})")
    if not line: return crest
    for u0, k, wl, wr, p in tops:          # folds run down from each summit, longer on its gentle side
        for sg, reach in ((-1, wl), (1, wr)):
            m = max(1, round(folds * reach / .34))
            for q in range(m):
                far = reach * 1.15 * (q + R(.25, .75)) / m; t1 = R(.55, .95); p_ = [(u0 + sg * far * t ** R(.6, .75), F(u0) * (1 - R(.05, .09)) - F(u0) * t * R(.66, .8)) for t in np.linspace(.06, t1, 6)]
                p_ = [at(u, v) for u, v in p_ if .04 < v < F(u) * .95 and abs(u) < .95]
                if len(p_) > 2: path(d_smooth(p_), "none", MLINE, R(.35, .8), f'opacity="{R(.28, .55):.2f}"')
    u0, k, wl, wr, p = tops[0]; sg, wl, wr = 1, wr, wr           # the side away from the light is dark
    side = [at(u, F(u)) for u in np.linspace(u0, u0 + sg * min(wl, wr) * 1.1, 8)]
    path(d_smooth(side) + "L" + d_smooth([at(u0 + sg * min(wl, wr) * a, F(u0) * v) for a, v in ((.8, .25), (.45, .45), (.2, .72), (0, 1))])[1:] + "Z", MLINE, extra='opacity=".32"')
    ink = [c for c, u, v in zip(crest, us, f) if v > .07]; path(d_smooth(ink), "none", MLINE, line, 'opacity=".85"')
    return crest
def wood(crest, many=1):
    """Small trees in one or two clumps on the crest."""
    d = {1.7: "", 2.6: ""}
    for _ in range(many):
        i = random.randrange(8, 36)
        for a, b in crest[i:i + random.randrange(3, 9)]:
            for q in range(random.choice((1, 1, 2))): d[random.choice((1.7, 2.6))] += f"M{n(a + R(-1.2, 1.2))} {n(b - .8 - q * 2)}h.1"
    for wd, q in d.items(): path(q, "none", "#1c2b1e", wd, 'opacity=".8"')
def feet(w, tone, k):
    """Blue and green knolls and trees at the foot."""
    for _ in range(k): x = R(-w, w); hill(x, R(3, 8), R(8, 17), R(6, 12), tone(), [(R(-.3, .3), 1, R(.5, .8), R(.5, .8), R(2, 2.8))], 1, .7)
    for _ in range(k): brush_tree(R(-w, w), R(6, 11), R(.5, .85))
HAZE, AT = [], ""                          # pale far hills, drawn behind every mountain; and where the group stands
def behind(*a):
    keep = out; on(HAZE); add(f'<g transform="{AT}">'); hill(*a); add("</g>"); on(keep)
def view(shape, tone):
    """A group of hills seen from the side. Every one on the map is drawn anew."""
    cool = tone != "o"; T = (lambda: random.choice("0015567")) if cool else (lambda: random.choice("34"))
    far = lambda x, w, h, tops: behind(x, -9, w, h, "8" if cool else "4", tops, 0, 0)
    blue, green = ("0", "1") if cool else ("3", "4"); lean = random.choice((1, -1))
    if shape == "tower":                   # one tall summit over falling shoulders
        far(lean * R(28, 40), 46, R(30, 44), [(0, 1, .4, .5, 2), (.5, .6, .3, .3, 2)])
        wood(hill(0, -6, 54, R(74, 92), blue, [(0, 1, .24, .3, 1.7), (-.38, R(.42, .6), .22, .2, 2.2), (.42, R(.3, .5), .2, .24, 2.2)], 4))
        hill(lean * -26, -1, 32, R(30, 40), green, [(R(-.2, .2), 1, .4, .45, 2.1), (.5, .6, .3, .3, 2)]); wood(hill(lean * 24, 1, 36, R(22, 32), T(), [(-lean * .3, 1, .45, .5, 2.4), (lean * .4, .55, .4, .4, 2)])); feet(56, T, 4)
    elif shape == "range":                 # a long spine that falls away to one side
        ks = [1, R(.72, .9), R(.5, .74), R(.34, .5), R(.18, .3)]; us = [-.62, -.3, .02, .36, .7]; q = [(lean * u, k, R(.17, .3), R(.17, .3), R(1.7, 2.6)) for u, k in zip(us, ks)]
        far(lean * -10, 96, R(44, 54), [(lean * -.2, 1, .4, .4, 2), (lean * .4, .7, .4, .4, 2)])
        wood(hill(0, -3, 112, R(50, 66), blue, q, 3), 2)
        wood(hill(lean * -34, 1, 48, R(26, 34), green, [(lean * -.1, 1, .4, .55, 2.2), (lean * .5, .55, .35, .35, 2.2)])); hill(lean * 30, 2, 52, R(15, 23), T(), [(lean * -.4, 1, .35, .6, 2.3), (lean * .35, .7, .4, .4, 2.3)]); feet(96, T, 5)
    elif shape == "dome":                  # a broad round hill with hills nested in it
        c = hill(0, -3, 62, R(44, 56), green, [(lean * -.08, 1, .52, .56, 2.7), (lean * .6, .5, .3, .3, 2.4)], 4)
        hill(lean * -9, 0, 45, R(30, 37), blue, [(0, 1, .52, .6, 2.6)], 3); hill(lean * 14, 2, 36, R(17, 23), green, [(0, 1, .55, .55, 2.5)], 2); wood(c, 2); feet(58, T, 3)
    elif shape == "twins":                 # two summits with a gap, and pale ones behind
        far(0, 70, R(52, 62), [(-.1, 1, .3, .3, 1.9), (.5, .7, .3, .3, 2)]); far(lean * -34, 40, 34, [(0, 1, .5, .5, 2)])
        wood(hill(lean * -25, -3, 38, R(48, 62), blue, [(lean * .1, 1, .34, .4, 1.9), (lean * -.45, .5, .28, .28, 2.2)], 4)); hill(lean * 26, -1, 40, R(34, 44), green, [(lean * -.05, 1, .4, .38, 2.2), (lean * .5, .6, .3, .3, 2.2)]); hill(0, 3, 34, R(13, 19), T(), [(0, 1, .6, .6, 2.4)], 2); feet(58, T, 3)
    elif shape == "knolls":                # a crowd of round knolls
        for x, y in sorted(((R(-46, 46), R(-8, 8)) for _ in range(8)), key=lambda q: q[1]): c = hill(x, y, R(18, 28), R(17, 32) * (1 - abs(x) / 110), T(), [(R(-.2, .2), 1, R(.45, .65), R(.45, .65), R(2.1, 2.9))], 2)
        wood(c); feet(52, T, 2)
    elif shape == "slope":                 # a steep face and a long back
        far(lean * 24, 60, R(24, 32), [(0, 1, .5, .5, 2)]); q = lambda a: (a, .8) if lean > 0 else (.8, a)
        wood(hill(0, -1, 66, R(38, 50), random.choice((blue, green)), [(lean * -.45, 1, *q(.2), 1.9), (lean * .05, R(.5, .62), *q(.3), 2.2)], 3), 2); hill(lean * 18, 3, 44, R(12, 20), T(), [(lean * -.2, 1, .5, .6, 2.4)], 2); feet(58, T, 3)
    elif shape == "low":                   # long low hills, one behind the other
        for k in range(3): c = hill(lean * (k * 19 - 19), k * 5 - 5, R(44, 62), R(11, 19), random.choice(("5", "6", "7") if cool else ("3", "4")), [(R(-.4, 0), 1, R(.35, .55), R(.45, .7), 2.2), (R(.3, .5), R(.5, .8), .4, .35, 2.2)], 1, .7)
        wood(c); feet(50, T, 1)
    else:                                  # a single small hill
        hill(0, 0, R(22, 32), R(14, 22), T(), [(R(-.3, .3), 1, R(.4, .6), R(.4, .6), R(2, 2.7))], 2); feet(20, T, 1)
VIEWS = {"tower": (62, 94), "range": (114, 70), "dome": (66, 58), "twins": (72, 66), "knolls": (62, 40), "slope": (72, 52), "low": (76, 26), "small": (32, 24)}   # half the width, and the height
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
KINDS = {"L": 11, "M": 10, "S": 8} if LOOK == "ridges" else {"L": 7, "M": 7, "S": 6}
def mountain_symbols():
    if LOOK == "crags": return            # there every mountain is drawn where it stands
    for tone in "bgo":
        for kind, count in KINDS.items():
            for v in range(count): add(f'<g id="p{tone}{kind}{v}" stroke-linecap="round" stroke-linejoin="round">'); {"ridges": painted}.get(LOOK, massif)(kind, tone); add("</g>")
def pine(x, y, s, tone):
    add(f'<use href="#pine{tone}" transform="translate({n(x)} {n(y)}) scale({s:.2f})"/>'); put(ellipse(7, 0, 11, 3), x, y, s)
def use(k, x, y, s=1, flip=False, extra=""):
    add(f'<use href="#{k}" transform="translate({n(x)} {n(y)}) scale({"-" if flip else ""}{s:g} {s:g})"{extra}/>')
    if k in SHAPES: put(SHAPES[k], x, y, s)

def ger_symbol(k, band):
    add(f'<g id="{k}" stroke="{INK}" stroke-width=".9" stroke-linejoin="round" stroke-linecap="round">')
    cast([(-20, 1), (-19, -14), (-4, -26), (4, -26), (19, -14), (20, 1)], 1, True)
    path("M-20 0C-20.500 -7 -20 -11 -19 -14C-12 -20 -7 -23.500 -4 -25L4 -25C7 -23.500 12 -20 19 -14C20 -11 20.500 -7 20 0C12 2.500 -12 2.500 -20 0Z", "#efe3c4", INK, 0.93)
    shade("M8 1.500C9 -5 10 -10 10 -12L5 -25C8 -23 13 -19 19 -14C20 -11 20.500 -7 20 0C17 1.200 12 1.500 8 1.500Z", .24)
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
    cast([(-15, 1), (-1, -33), (1, -33), (15, 1)], 1, True); path("M-15 0L-1 -31L1 -31L15 0C7 3 -7 3 -15 0Z", "#dcc89c", INK, 0.93); shade("M1 -31L15 0C12 1.500 9 2 6 2.200Z", .2); path("M-4 -34L6 -22M4 -34L-6 -22M0 -36V-26", "none", INK, 0.81)
    path("M-4 1.800L0 -14L4 1.800Z", "#5b4327", INK, 0.62); path("M-11 -8L-4 -10M11 -8L4 -10M-7 -17L-2 -19M7 -17L2 -19", "none", INK, 0.50, 'opacity=".6"'); add("</g>")
    for k in "01":
        add(f'<g id="pine{k}" stroke-linecap="round">')
        for q in range(3): brush_tree(R(-9, 9), R(-3, 1), R(1.2, 1.9))
        add("</g>")
    add('<g id="grass">'); path("M-6 0C-7 -4 -8 -6 -10 -8M-2 0C-2 -5 -3 -8 -4 -11M2 0C2 -5 4 -8 5 -10M6 0C7 -3 9 -5 11 -6", "none", "#5b6433", 1.3, 'stroke-linecap="round"'); add("</g>")
    add('<g id="dune">'); path("M-30 0C-18 -2 -10 -12 0 -13C8 -10 16 -1 32 0", "none", "#8a5a28", 1.6, 'stroke-linecap="round"'); path("M0 -13C-3 -8 2 -5 -4 0M-9 -8C-10 -5 -8 -3 -12 0M8 -8C8 -5 11 -3 9 0", "none", "#8a5a28", .9, 'opacity=".7"'); add("</g>")
    def grazing(x, y, s, col, flip):       # a horse with its head in the grass
        add(f'<g transform="translate({n(x)} {n(y)}) scale({-s if flip else s} {s})" color="{col}">')
        for a, b, c in ((-16, -19, -17), (-11, -17, -10), (9, -17, 8), (14, -18, 15)): path(f"M{a} {b}L{n((a + c) / 2 + 1)} -9L{c} 0", "none", "currentColor", 2.6, 'stroke-linecap="round" stroke-linejoin="round"')
        path(d_smooth([(-20, -26), (-10, -30), (0, -28), (9, -30), (17, -26), (24, -17), (29, -9), (33, -2), (30, 0), (26, -3), (21, -9), (16, -13), (9, -14), (-3, -14), (-12, -15), (-19, -18)], True), "currentColor", INK, .7)
        path("M8 -30C15 -31 24 -22 27 -13C21 -18 15 -23 8 -26Z", INK, extra='opacity=".6"'); path("M-19 -26C-26 -24 -24 -13 -27 -6C-21 -10 -21 -17 -18 -21Z", INK, extra='opacity=".75"'); path("M26 -13L25 -17.500L29 -13.500Z", "currentColor", INK, .5); add("</g>")
    def sheep(x, y, s, flip):
        add(f'<g transform="translate({n(x)} {n(y)}) scale({-s if flip else s} {s})">'); path("M-5 -3V1M-2 -3V1M3 -3V1M6 -3V1", "none", INK, 1.2); path("M-9 -5C-11 -9 -7 -12 -4 -11C-2 -14 3 -14 4 -11C8 -12 10 -9 8 -6C9 -3 5 -1 3 -2.500C0 -1 -3 -1 -5 -2.500C-8 -1.500 -10 -3 -9 -5Z", "#f3ead2", INK, .8); path("M8 -8C11 -8 14 -5 13 -2C11 -1 9 -3 7 -5Z", "#2f2620"); add("</g>")
    for k in ("horses", "herd"):
        add(f'<g id="{k}">'); path("M-60 8C-40 -4 -10 -7 12 -5C34 -6 52 0 60 8C30 15 -30 15 -60 8Z", "#5b6433", extra='opacity=".28"')
        for x in (-48, -20, 6, 34, 50): path(f"M{x} 10l-2 -5M{x+3} 10l0 -6M{x+6} 10l2.500 -5", "none", "#5b6433", 1.1)
        grazing(-26, -2, .72, "#6b3a1c", False); grazing(30, -5, .7, "#a8793f", True); grazing(4, 6, .82, "#2f2620", False)
        if k == "herd":
            for x, y, m, fl in ((-46, 6, .8, True), (-30, 11, .85, False), (38, 7, .8, False), (52, 3, .72, True), (47, 13, .85, True)): sheep(x, y, m, fl)
        add("</g>")
    add('<g id="standard">')   # the white standard with nine tails
    path("M0 0V-62", "none", TEXT, 1.61, 'stroke-linecap="round"'); path("M0 -62L-3.500 -69L0 -80L3.500 -69Z", GOLD, INK, 0.74)
    for i in range(9):
        a = (i - 4) / 4; path(f"M{n(a*11)} -57C{n(a*17)} -48 {n(a*16)} -40 {n(a*19)} {n(-30+abs(a)*5)}", "none", INK, 2.85, 'stroke-linecap="round"'); path(f"M{n(a*11)} -57C{n(a*17)} -48 {n(a*16)} -40 {n(a*19)} {n(-30+abs(a)*5)}", "none", "#f3ead2", 2.8, 'stroke-linecap="round"')
    add(f'<ellipse cx="0" cy="-58" rx="13" ry="4" fill="{GOLD}" stroke="{INK}" stroke-width=".8"/></g>')
    add('<g id="capital">'); cast([(-49, 0), (-49, -30), (-54, -33), (-40, -41), (-26, -33), (-31, -19), (-22, -19), (-32, -38), (-15, -47), (-13, -55), (-22, -60), (-10, -70), (10, -70), (22, -60), (13, -55), (15, -47), (32, -38), (22, -19), (31, -19), (26, -33), (40, -41), (54, -33), (49, -30), (49, 0)], 0, True); rampart(-46, 46, 0, 19)
    for x in (-40, 40): rampart(x - 9, x + 9, 0, 26); roof(x, -28, 22, 11, MALACHITE)
    path("M-22 -19V-34H22V-19Z", "#b0402b", INK, 0.87); path("M-13 -19V-34M-4.500 -19V-34M4.500 -19V-34M13 -19V-34", "none", INK, 0.62)
    roof(0, -33, 54, 14, "#b5873a"); path("M-13 -47V-56H13V-47Z", "#b0402b", INK, 0.81); path("M-5 -47V-56M5 -47V-56", "none", INK, 0.62); roof(0, -55, 36, 14, "#b5873a")
    shade("M11 -33H22V-19H11ZM6 -56H13V-47H6ZM43 -26H49V0H43ZM22 -19H31V0H22ZM-31 -19H-26V0H-31Z", .26); shade("M-22 -33H22V-29H-22ZM-13 -56H13V-53H-13ZM-49 -26H-31V-23H-49ZM31 -26H49V-23H31Z", .3)     # sides, and under the eaves
    path("M-7 0V-9C-7 -14 7 -14 7 -9V0Z", INK); add("</g>")
    add('<g id="city">'); cast([(-25, 0), (-25, -17), (-12, -17), (-20, -27), (-9, -36), (9, -36), (20, -27), (12, -17), (25, -17), (25, 0)], 0, True); rampart(-25, 25, 0, 14); path("M-12 -14V-23H12V-14Z", "#b0402b", INK, 0.74); path("M-4 -14V-23M4 -14V-23", "none", INK, 0.56); shade("M6 -23H12V-14H6ZM17 -14H25V0H17Z", .26); shade("M-12 -23H12V-20H-12Z", .3); roof(0, -22, 32, 13, "#4d6f78"); path("M-5 0V-6C-5 -10 5 -10 5 -6V0Z", INK); add("</g>")
    add('<g id="pass" stroke-linecap="round">')
    if STYLE.get("ridges"): ridge(-30, 0, 28, 37, "0", [(.1, 1, .36), (-.45, .6, .26)]); ridge(31, 0, 28, 40, "0", [(-.1, 1, .36), (.45, .6, .26)])
    elif LOOK == "crags":
        hill(-28, 0, 25, 37, "0", [(.1, 1, .4, .45, 2)]); hill(29, 0, 25, 42, "0", [(-.1, 1, .45, .4, 2)]); hill(-38, 3, 16, 17, "1", [(0, 1, .55, .55, 2.3)], 2); hill(41, 3, 16, 18, "1", [(0, 1, .55, .55, 2.3)], 2)
    else:
      for q in ((-26, 0, 17, 36, 0), (27, 0, 17, 40, 0), (-36, 2, 11, 17, 1), (38, 2, 11, 18, 1)): lobe(*q, 4)
    cast([(-14, 0), (-16, -24), (-6, -31), (6, -31), (16, -24), (14, 0)], 0, True); rampart(-14, 14, 0, 17); shade("M8 -17H14V0H8Z", .26); shade("M-14 -18H14V-14.500H-14Z", .28); roof(0, -19, 24, 11, "#4d6f78"); path("M-5 0V-8C-5 -12 5 -12 5 -8V0Z", INK); add("</g>")
    add('<g id="battle">')     # crossed sabres
    for f in (1, -1):
        add(f'<g transform="scale({f} 1)">'); path("M-15 -2C-4 -8 9 -19 14 -35C17 -20 5 -5 -11 2Z", "#f3ead2", INK, 0.93); path("M-17 -7L-8 4", "none", GOLD, 3.4, 'stroke-linecap="round"'); path("M-13 -1L-20 5", "none", CINNABAR, 4, 'stroke-linecap="round"'); add("</g>")
    add("</g>")
    add('<g id="banner">')     # a standard with streamers of black yak tail
    path("M0 0V-62", "none", TEXT, 1.61, 'stroke-linecap="round"'); path("M0 -62L-3.500 -69L0 -80L3.500 -69Z", GOLD, INK, 0.74)
    for i in range(7): a = (i - 3) / 3; path(f"M{n(a*10)} -57C{n(a*16)} -48 {n(a*13)} -40 {n(a*16)} {n(-29+abs(a)*6)}", "none", "#2f2620", 3.1, 'stroke-linecap="round"')
    add(f'<ellipse cx="0" cy="-58" rx="12" ry="3.800" fill="{CINNABAR}" stroke="{INK}" stroke-width=".8"/></g>')
    add('<g id="cart" stroke-linejoin="round" stroke-linecap="round">')   # a cart with a cover of black felt
    cast([(-22, 0), (-24, -22), (-10, -29), (8, -29), (19, -20), (18, 0)], 0, True); path("M20 -9L38 -5M18 -13H-22", "none", "#5b4327", 2.2); path("M-22 -13C-25 -34 21 -34 18 -13Z", "#2f2620", INK, .9)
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
        hill(-16, -9, 56, 56, "8", [(-.2, 1, .4, .4, 2)], 0, 0); wood(hill(0, -6, 60, 88, "0", [(0, 1, .27, .33, 1.7), (-.4, .52, .22, .22, 2.2), (.44, .42, .22, .24, 2.2)], 5)); hill(-28, 0, 36, 36, "1", [(-.1, 1, .45, .5, 2.2)]); hill(27, 1, 38, 28, "1", [(.1, 1, .5, .45, 2.3)]); hill(2, 5, 34, 14, "5", [(0, 1, .6, .6, 2.4)], 2)
    else:
      for q in ((-30, -4, 24, 38, 1), (31, -4, 23, 34, 1), (0, -4, 31, 86, 0), (-17, 0, 22, 34, 0), (20, 1, 21, 28, 1), (-44, 1, 16, 17, 2), (46, 1, 15, 15, 2)): lobe(*q, 7)
    for k in range(12): brush_tree(R(-52, 52), R(2, 6), R(.8, 1.1))
    add("</g>")
    add('<g id="lake">'); add(f'<ellipse cx="0" cy="-9" rx="25" ry="10" fill="#54807c" stroke="{INK}" stroke-width="1"/>'); path("M-15 -11q4 -3 8 0t8 0M-4 -6q4 -3 8 0t8 0", "none", "#dcebe4", 1.3, 'stroke-linecap="round"'); path("M-24 -13C-25 -19 -27 -21 -28 -23M-21 -14C-21 -20 -22 -23 -22 -27M23 -13C24 -19 26 -21 28 -24", "none", "#4c6b35", 1.6, 'stroke-linecap="round"'); add("</g>")
    add('<g id="tower">'); cast([(-5.500, 3), (-7, -12), (7, -12), (5.500, 3)], 3, True); path("M-5.500 3L-4.500 -9H4.500L5.500 3Z", "#bfa273", INK, 0.74); path("M-7 -9H7V-12.500H4V-10.500H2V-12.500H-2V-10.500H-4V-12.500H-7Z", "#bfa273", INK, 0.68); shade("M2 -9H4.500L5.500 3H2.500Z", .28); path("M-1.500 -2V-5H1.500V-2Z", INK); add("</g>")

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
card = (B + 34, H - B - 574, 690, 540)        # title and key
compass = (W - B - 172, H - B - 170)
def scrap(g):
    """A small lake that a tower, the key or the frame would half cover."""
    cover = unary_union([LineString(pts(M.LINES["inner"])).buffer(20), box(0, card[1] - 30, card[0] + card[2] + 40, H)])
    return cover.intersects(g) and g.difference(cover).area < 2500
lakes = [g for g in lakes if not scrap(g) and (g.area > 1500 or WINDOW.buffer(-6).contains(g))]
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
# Herds: id, longitude, latitude, with sheep or not
HERDS = [("saari", 107.26, 47.16, False), ("tungge", 118.2, 47.2, False), ("fuzhou", 114.2, 41.3, True), ("wuping", 120.1, 42.4, True), ("linhuang", 120.3, 43.8, True), ("taizhou", 122.4, 44.8, True)]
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
    ("Zhending", "Zhending", "city", 1, 0, 0, "b"), ("Huanzhou", "Huanzhou", "city", 1, -16, 0, "t"), ("Yehu Ridge", "Yehu Ridge 1211", "battle", 1, -28, 6, "l"),
    ("Juyong Pass", "Juyong Pass", "pass", 1, -2, -14, "t"),
    ("Burqan Qaldun", "Burqan Qaldun", "sacred", 1, 0, 0, "b"), ("Great Assembly 1206", (110.4, 48.75), "standard", 1, 14, -30, "r"),
    ("Blue Lake", "Blue Lake", "lake", 1, -30, 6, "l"), ("Dalan Baljut", "Dalan Baljut", "battle", 1, 48, 2, "r"),
    ("Ködö'e Aral", "Ködö'e Aral", "banner", .8, 0, 2, "b"), ("Black Forest", (106.75, 47.62), "forest", 1, 26, 50, "b"), ("Lake Baljuna", "Lake Baljuna", "lake", 1, -6, 0, "l"),
    ("Qalaqaljit Sands", "Qalaqaljit Sands 1203", "battle", 1, 0, -2, "l"), ("Dalan Nemürges", "Dalan Nemürges 1202", "battle", 1, 0, 26, "l"),
    ("Bu'ura Steppe", (106.58, 49.97), "battle", 1, 0, 6, "b"), ("Bayidaraq", "Bayidaraq", "battle", 1, 0, 0, "b"),
]
# people, lon, lat, size, angle, bend, tents, their number, side of the camp (below or above)
PEOPLES = [
    ("Naiman", 91.6, 46.75, 56, 12, -14, "ger", 4, 62), ("Kereyit", 104.9, 46.35, 56, -6, 14, "ger2", 4, 66), ("Merkit", 104.6, 50.95, 50, -8, 12, "ger3", 3, 56),
    ("Mongols", 113.0, 47.25, 58, -12, 12, "ger", 4, 66), ("Tatars", 113.2, 45.75, 54, -8, 14, "ger3", 4, 62), ("Onggirat", 118.7, 48.55, 38, -8, 10, "ger2", 2, 46),
    ("Jalayir", 115.2, 50.05, 38, -12, 8, "ger", 2, 46), ("Tayichi'ut", 111.9, 50.75, 40, -14, 10, "ger2", 2, 46), ("Uriangqai", 106.7, 48.6, 32, -4, 8, "ger2", 2, 42),
    ("Oyirat", 98.6, 50.1, 46, 0, 12, "tipi", 3, 54), ("Kirgisut", 93.6, 51.75, 42, 2, 12, "tipi", 3, 50), ("Tumat", 102.9, 52.0, 32, -2, 10, "tipi", 2, 44),
    ("Barqun", 110.5, 52.35, 32, -6, 10, "tipi", 2, 44), ("Önggüt", 111.3, 42.65, 38, -6, 10, "ger3", 2, 46),
]
STATES = [("The Jin Empire", 122.3, 44.2, 47, -13, -10, CINNABAR, 7), ("Western Xia", 103.2, 40.45, 58, 4, 12, "#1d4a3a", 8), ("Uighurs", 91.5, 42.55, 44, 4, 10, "#7a3b12", 5), ("Koryo", 126.6, 39.35, 30, -8, 0, "#5b4327", 2)]
WATERS = [("Selengge", 103.0, 49.75, 8, 24), ("Orqon", 103.35, 47.9, -72, 23), ("Tu'ula", 105.35, 47.55, 26, 23), ("Onan", 113.4, 49.75, -48, 24), ("Kelüren", 114.0, 48.0, -14, 24), ("Ergüne", 119.7, 50.95, -64, 24),
          ("Yellow River", 109.4, 40.15, 4, 27), ("Irtysh", 88.6, 47.5, 10, 24), ("Shira Mören", 120.4, 42.95, -8, 23), ("Liao", 122.7, 42.0, -60, 23), ("Nonni", 124.6, 47.3, -76, 24), ("Khalkha", 119.3, 47.75, 30, 21),
          ("Lake Baikal", 105.9, 52.55, -48, 28), ("Hulun Lake", 116.35, 48.85, -8, 23), ("Buir Lake", 116.9, 47.75, -8, 21), ("Bohai Sea", 119.7, 38.85, -8, 36)]
RANGES = [("Altai Mountains", 94.6, 45.7, 27, 31), ("Khangai Mountains", 98.6, 47.75, 14, 30), ("Khingan Range", 121.4, 48.1, -58, 29), ("Yin Mountains", 107.6, 41.55, -4, 25)]

add(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t"><title id="t">The Greatest of Khans: the steppe and the Jin Empire about 1200</title>')
add("<defs>")
for k, cols in enumerate([[hide(c) for c in p] for p in STYLE["peaks"]]):
    add(f'<linearGradient id="m{k}" x1="0" y1="0" x2="0" y2="1">' + "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in zip((0, .3, .58, .8), cols)) + f'<stop offset="1" stop-color="{cols[3]}" stop-opacity="{1 if LOOK == "crags" else 0}"/></linearGradient>')
if LOOK == "crags":                      # low blue, low green, blue over green, and pale far hills
    b, g, t = STYLE["peaks"][0], STYLE["peaks"][1], STYLE["peaks"][2]
    for k, cols, ops in ((5, (b[0], b[1], b[1], g[1]), (1, 1, 1, 1)), (6, (g[0], g[1], g[1], g[2]), (1, 1, 1, 1)), (7, (b[1], g[0], g[1], g[2]), (1, 1, 1, 1)), (8, (b[1], t[0], t[1], g[1]), (.5, .38, .2, 0))):
        add(f'<linearGradient id="m{k}" x1="0" y1="0" x2="0" y2="1">' + "".join(f'<stop offset="{o}" stop-color="{hide(c)}" stop-opacity="{p}"/>' for o, c, p in zip((0, .35, .7, 1), cols, ops)) + "</linearGradient>")
add('<radialGradient id="mist"><stop offset="0" stop-color="#dcc592" stop-opacity=".95"/><stop offset=".45" stop-color="#d8bf8a" stop-opacity=".6"/><stop offset="1" stop-color="#d0b57c" stop-opacity="0"/></radialGradient>')
add('<linearGradient id="sea" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#7d8f6b"/><stop offset="1" stop-color="#3f6460"/></linearGradient>')
add('<radialGradient id="vig" cx=".5" cy=".5" r=".72"><stop offset=".62" stop-color="#3a2a12" stop-opacity="0"/><stop offset="1" stop-color="#3a2a12" stop-opacity=".55"/></radialGradient>')
add('<pattern id="scales" width="44" height="22" patternUnits="userSpaceOnUse"><g fill="none" stroke="#d9d9b4" stroke-width=".7">' +
    "".join(f'<path d="M{x-r} {y}A{r} {r} 0 0 1 {x+r} {y}"/>' for x, y in ((22, 22),) for r in (21, 14, 7)) + "".join(f'<path d="M{x-r} {y}A{r} {r} 0 0 1 {x+r} {y}"/>' for x, y in ((0, 11), (44, 11)) for r in (7,)) + "</g></pattern>")
# Old silk, from noise: uneven threads (mostly along the scroll), stains, and flecks where the paint has worn off. No picture, no regular grid.
SILK_LAYERS = (("stain", ".0028 .0042", 4, 7, "#4a3213", 1.5, -.72), ("fade", ".0035 .003", 4, 23, "#f3e0ae", 1.3, -.62),
               ("weft", ".018 .42", 3, 11, "#4a3213", 1.5, -.62), ("gleam", ".014 .36", 3, 31, "#f3e0ae", 1.4, -.6),
               ("warp", ".5 .05", 2, 5, "#4a3213", .9, -.38), ("wear", ".035 .3", 4, 47, "#f3e0ae", 7, -4.95))
if TEXTURE == "silk":
    for k, freq, octaves, seed, c, gain, base in SILK_LAYERS:
        add(f'<filter id="silk-{k}" filterUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{H}" color-interpolation-filters="sRGB"><feTurbulence type="fractalNoise" baseFrequency="{freq}" numOctaves="{octaves}" seed="{seed}"/>'
            f'<feColorMatrix values="0 0 0 0 0  0 0 0 0 0  0 0 0 0 0  {gain} 0 0 0 {base}" result="a"/><feFlood flood-color="{c}"/><feComposite operator="in" in2="a"/></filter>')
add(f'<clipPath id="window"><rect x="{B}" y="{B}" width="{W-2*B}" height="{H-2*B}"/></clipPath>')
add('<linearGradient id="band"><stop offset="0" stop-color="#dcc592" stop-opacity="0"/><stop offset=".25" stop-color="#dcc592" stop-opacity=".8"/><stop offset=".75" stop-color="#dcc592" stop-opacity=".8"/><stop offset="1" stop-color="#dcc592" stop-opacity="0"/></linearGradient>')
add(f'<linearGradient id="bank" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{hide(STYLE["peaks"][1][0])}" stop-opacity=".75"/><stop offset="1" stop-color="{hide(STYLE["peaks"][1][1])}" stop-opacity=".05"/></linearGradient>')
DEFINING = True; symbols(); mountain_symbols(); DEFINING = False
if LOOK != "crags": SHAPES = {k: g for k, g in SHAPES.items() if k in "ger ger2 ger3 tipi cart tower city capital pass sacred".split()}
SHAPES |= {f"tall{v}": ellipse(10, 0, 17, 3.5) for v in range(4)} | {"forest": ellipse(12, -3, 52, 7)}
if LOOK == "ridges": curls()
if LOOK != "peaks":
    for v in range(4): add(f'<g id="tall{v}" stroke-linecap="round" stroke-linejoin="round">'); tall_pine(0, 0, 1); add("</g>")
# Soft edges are blurred, never built from steps of colour.
def soft(k): return f'filter="url(#soft-{k})"'
for k, dev in (("ground", 26), ("realm", 19), ("sea", 12), ("river", 13), ("shadow", 1.5)):
    add(f'<filter id="soft-{k}" filterUnits="userSpaceOnUse" x="0" y="0" width="{W}" height="{H}" color-interpolation-filters="sRGB"><feGaussianBlur stdDeviation="{dev}"/></filter>')
add("@GLYPHS@"); add("</defs>")
add('<g clip-path="url(#window)">')
add(f'<g id="ground"><rect x="{B}" y="{B}" width="{W-2*B}" height="{H-2*B}" fill="{hide(STYLE["ground"][0])}"/><g {soft("ground")}>')
cg = contourpy.contour_generator(gx, gy, dry, fill_type="OuterOffset")
levels = np.linspace(.1, .95, 9)
c0, c1 = (np.array([int(c[k:k + 2], 16) for k in (0, 2, 4)]) for c in STYLE["ground"])
for i, lv in enumerate(levels):
    c = c0 + (c1 - c0) * (i + 1) / len(levels)
    ps, os_ = cg.filled(lv, 1e9)
    g = unary_union([Polygon(p[o[0]:o[1]]).buffer(0) for p, o in zip(ps, os_)]).simplify(4)
    if not g.is_empty: path(d_geom(g, True), "%%%02x%02x%02x" % tuple(int(v) for v in c))
add("</g></g>")
def silk(name, layers): add(f'<g id="{name}">' + "".join(f'<rect width="{W}" height="{H}" filter="url(#silk-{k})" opacity="{o}"/>' for k, o in layers.items()) + "</g>")
if TEXTURE == "silk": silk("silk-under", dict(stain=.6, fade=.5, weft=.5, gleam=.45, warp=.5))     # most of the wear is in the bare silk, under the painting

inner, xia = M.LINES["inner"], M.LINES["xia"]
jin = M.LINES["jin_ne"][:4] + inner + xia[8:18] + [[102, 34], [123.4, 34], [123.6, 39.5], [124.4, 40.05], [127.6, 39.8], [140, 39.8]]
main, out = out, []; add = out.append    # a list of its own: it is drawn over the scenery, which keeps clear of it
add('<g id="realms">'); edges = []
for name, ring, col in (("jin", jin, CINNABAR), ("western-xia", xia, "#1f6358")):
    g = Polygon(pts(ring)).buffer(0).intersection(WINDOW.buffer(60)); e = g.difference(sea.buffer(3))
    add(f'<clipPath id="in-{name}"><path d="{d_geom(e)}" clip-rule="evenodd"/></clipPath><g id="realm-{name}" fill="{col}" clip-path="url(#in-{name})">')
    if NAME == "scroll" and name == "jin": main.append(f'<path d="{d_geom(e)}" fill="#b27a2c" opacity=".30" fill-rule="evenodd"/>')       # the whole land a little warmer: part of the ground, under water and scenery
    path(d_geom(WINDOW.buffer(60).difference(g).buffer(5)), col, extra=f'fill-rule="evenodd" opacity="{.55 if NAME == "scroll" else 1}" {soft("realm")}')     # what lies outside, blurred, shows as a glow along the border
    edges.append(e.difference(g.buffer(-32)))
    add("</g>")
b = L["xia"]; path(d_line(b.coords, True), "none", "#1f6358", 3, 'stroke-dasharray="1 9" stroke-linecap="round"')
add("</g>"); realms, out = out, main; add = out.append; edges = unary_union(edges); realm_jin = Polygon(pts(jin)).buffer(0)

if STYLE.get("grid"):                    # squares of 100 li, as on the Yu ji tu; a li was then about 560 m
    q = STYLE["grid"]; path("".join(f"M{x} {B}V{H-B}" for x in range(B, W - B, q)) + "".join(f"M{B} {y}H{W-B}" for y in range(B, H - B, q)), "none", TEXT, .7, 'id="grid" opacity=".34"')
add('<g id="water" stroke-linejoin="round" stroke-linecap="round">')
path(d_geom(sea.buffer(5).simplify(1)), "#6d8468", extra=soft("sea"))
path(d_geom(sea), "url(#sea)", COAST, 1.1); path(d_geom(sea.buffer(-9).simplify(1)), "url(#scales)", extra='opacity=".5"')
if LOOK != "peaks":
    path("".join(d_smooth(k.coords) for w, k in rivers), "none", "#6d8468", 36, f'opacity="{.13 if NAME == "scroll" else .3}" {soft("river")}')
add("@RIVERS@")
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
def note(kind, g, pad=5): labels.append((kind, g)); taken.append(g.buffer(pad)); kind.startswith("icon ") and taken.append(affinity.translate(g, 14, 10))
taken.append(box(card[0] - 14, card[1] - 20, card[0] + card[2] + 14, card[1] + card[3] + 20)); 
add('<g id="walls" stroke-linejoin="round" stroke-linecap="round">')
def rampart_line(g, wide, ruin=False):
    """A worn earth rampart along a line, its ends tapering into the ground."""
    ts = np.linspace(0, g.length, max(int(g.length / 9), 6)); p = np.array([g.interpolate(t).coords[0] for t in ts]); d = np.gradient(p, axis=0); d /= np.hypot(*d.T)[:, None]; nrm = np.column_stack([-d[:, 1], d[:, 0]])
    if nrm[:, 1].mean() < 0: nrm = -nrm    # the lower side
    taper = np.clip(np.minimum(ts, g.length - ts) / 13, 0, 1) ** (.45 if ruin else .6); rough = lambda k: gaussian_filter(np.array([R(-1, 1) for _ in ts]), .8) * k
    up, low = p - nrm * (wide * .5 * taper * (1 + rough(1.5 if ruin else .7)))[:, None], p + nrm * (wide * .5 * taper * (1 + rough(.35)))[:, None]; foot = p + nrm * (wide * 1.15 * taper)[:, None]
    put(Polygon(list(up) + list(foot[::-1])).buffer(0))
    path(d_smooth(list(up) + list(low[::-1]), True), "#b99358" if ruin else "#cdb083", INK, .7 if ruin else .9); mid = p + nrm * (wide * .12 * taper)[:, None]
    path(d_smooth(list(mid) + list(low[::-1]), True), "#8a5a28", extra='opacity=".38"')         # the face in shade
    path("".join(f"M{n(a)} {n(b)}l{n(c * wide * .4 + R(-1, 1))} {n(e * wide * .4)}" for (a, b), (c, e), t in zip(mid, nrm, taper) if t > .6 and random.random() < .7), "none", INK, .7, 'opacity=".45"')
    for q in range(int(g.length / (34 if ruin else 90))):      # grass has grown on it
        i = random.randrange(1, len(p) - 1); x, y = (up if random.random() < .6 else low)[i]; path(f"M{n(x-2)} {n(y+1)}l-1.500 -5M{n(x)} {n(y+1)}l.3 -6.500M{n(x+2)} {n(y+1)}l2 -4.500", "none", "#5b6433", .9)
def stub(x, y, s=1):
    """A small old beacon mound."""
    add(f'<g transform="translate({n(x)} {n(y)}) scale({s})">'); SPOT[:] = x, y, s; cast([(-8, 3), (-4, -9), (4, -9), (8, 3)], 3, True); SPOT[:] = 0, 0, 1; path("M-8 3C-6 0 -5 -6 -4 -8L-1.500 -8.700L1 -7.600L4 -8C5 -5 6 0 8 3C4 5 -4 5 -8 3Z", "#cdb083", INK, .9); path("M1.500 -7.600L4 -8C5 -5 6 0 8 3C6 4.500 3 4.500 2 4Z", "#8a5a28", extra='opacity=".4"'); add("</g>")
def old_wall(g, ruin):
    if not ruin:
        rampart_line(g, 7.5)
        for t in np.arange(100, g.length - 30, 132): q = g.interpolate(t); stub(q.x, q.y, 1.15)
        return
    t = 0
    while t < g.length - 30:               # what is left of it: stretches with gaps between them
        a = R(45, 125); q = substring(g, t, min(t + a, g.length)); rampart_line(LineString([(a_ + R(-2.2, 2.2), b_ + R(-2.2, 2.2)) for a_, b_ in (q.interpolate(k).coords[0] for k in np.linspace(0, q.length, 6))]), 8, True); t += a + R(20, 60)
        if random.random() < .5 and t < g.length: q = g.interpolate(t - 14); stub(q.x, q.y + 1, .85)
L["outer"] = max(lines(L["outer"].difference(LineString(pts(M.LINES["inner"])).buffer(26))), key=lambda q: q.length)
for k in ("north", "outer"):
    add(f'<g id="wall-{k}" {source("wall-" + k)}' + (' opacity=".85">' if k == "north" else ">")); [old_wall(q, k == "north") for q in lines(L[k].difference(rwater.buffer(7)) if k == "north" else L[k]) if q.length > 45]; add("</g>"); taken.append(L[k].buffer(13))
wall = L["inner"]; d = d_smooth(wall.coords); mid = Point(to_map(116.34, 39.88))
ditch = max((wall.parallel_offset(9.5, k) for k in ("left", "right")), key=lambda q: q.distance(mid))   # on the side away from the capital
for q in lines(ditch): path(d_smooth(q.simplify(1).coords), "none", INK, 3.4, 'opacity=".55"')
put(affinity.translate(wall.buffer(4.5), 6, 6)); path(d, "none", INK, 9); path(d, "none", "#cdb083", 7.4); path(d, "none", "#8a5a28", 7, 'stroke-dasharray=".8 5" stroke-linecap="butt" opacity=".55"'); path(d, "none", "#efe3c4", 1.5, 'opacity=".7"')
for t in np.arange(8, wall.length, 74): q = wall.interpolate(t); use("tower", q.x, q.y + 3, 1.35)
taken.append(wall.buffer(16)); add("</g>")
taken.append(edges.buffer(7))            # no mountain or tree stands on the colour of a border

# Roads. The stops are in the texts; the way between two stops is the easiest one over the land of today.
steep = np.hypot(*np.gradient(elev, 5000)); hard = 1 + (steep / .012) ** 1.6 + 60 * shapely.contains_xy(unary_union([sea] + lakes).buffer(4), gx, gy) + 4 * shapely.contains_xy(sea.buffer(17), gx, gy)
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
ways, kinds = [], []
add('<g id="roads" stroke-linejoin="round" stroke-linecap="round">')
for name, kind, stops in ROADS:
    g = way(stops) if name != "kerulen" else river_bank("Herlen", 13, stops)
    g = g.intersection(WINDOW.buffer(5)); add(f'<g id="road-{name}" {source("road-" + name)} data-kind="{kind}">@ROAD{len(ways)}@</g>'); kinds.append(kind); taken.append(g.buffer(7)); ways.append(g)
add("</g>")

# Where a name or a symbol may stand. Every spot has a cost: what it would cover, and how far it is from its place.
SEALS = B + 262
taken.append(box(W - B - 130, SEALS - 14, W - B, SEALS + 156)); taken.append(Point(compass).buffer(104))
BUSY = [(wall.buffer(16), 40), (L["outer"].buffer(17), 40), (L["north"].buffer(9), 25), (edges, 9), (unary_union(ways).buffer(5), 13), (rwater, 7), (unary_union([sea.boundary.buffer(5), sea]), 12), (unary_union(lakes).buffer(4), 14),
        (unary_union([box(card[0] - 24, card[1] - 24, card[0] + card[2] + 24, H), box(W - B - 130, SEALS - 10, W, SEALS + 150), box(compass[0] - 104, compass[1] - 128, compass[0] + 104, H), box(0, 0, W, H).difference(WINDOW.buffer(-12))]), 900)]
def dry_run(f):
    """What f would cover, without drawing it."""
    keep, dark = out, len(SHADOWS); on([]); g = f(); on(keep); del SHADOWS[dark:]; return g
def cost(g, near): return sum(w * m.intersection(g).area for m, w in near if m.intersects(g))
def around(g, reach, name=False): z = box(*g.bounds).buffer(reach + 5); return [(m.intersection(z), w * (.4 if name and i in (4, 5) else 1)) for i, (m, w) in enumerate(BUSY + [(unary_union([q for _, q in labels] or [Point(0, 0)]).buffer(7), 300)]) if m.intersects(z)]
def settle(g, reach, step, pull, name=False):
    """The best shift for something with the outline g."""
    near = around(g, reach, name); k = int(reach / step); spots = sorted((math.hypot(a, b), a, b) for a in np.arange(-k, k + 1) * step for b in np.arange(-k, k + 1) * step if math.hypot(a, b) <= reach); best = (9e99, 0, 0)
    for d, a, b in spots:
        if d * pull >= best[0]: break
        c = d * pull + cost(affinity.translate(g, a, b), near)
        if c < best[0]: best = (c, a, b)
    return best[1:]
add('<g id="places">')
SIZE = {"capital": (54, 72), "city": (28, 38), "pass": (39, 40), "battle": (21, 37), "banner": (20, 81), "forest": (52, 62), "sacred": (62, 87), "standard": (20, 81), "lake": (28, 27)}
spots = []
for name, src, sym, s, dx, dy, side in PLACES:                        # first the symbols
    lo, la = (float(P[src]["lon"]), float(P[src]["lat"])) if isinstance(src, str) and src in P else (src if not isinstance(src, str) else next((float(p["lon"]), float(p["lat"])) for p in M.PLACES if p["name"].startswith(src)))
    tx, ty = map(float, to_map(lo, la)); x, y = tx + dx, ty + dy + 8; hw, hh = SIZE[sym]; hw *= s; hh *= s; icon = box(x - hw, y - hh, x + hw, y + 3)
    if sym in ("battle", "standard", "banner", "forest"): a, b = settle(icon.buffer(3), 60, 4, 12); x += a; y += b; icon = affinity.translate(icon, a, b)
    spots.append((name, sym, s, side, lo, la, tx, ty, x, y, hw, hh, icon)); note("icon " + name, icon, 3)
    if math.hypot(x - tx, y - 8 - ty) > 12 and not icon.contains(Point(tx, ty)): note("dot " + name, Point(tx, ty).buffer(6), 3)
for name, sym, s, side, lo, la, tx, ty, x, y, hw, hh, icon in spots:    # then their names, on the side that is most free
    k = "place-" + slug(name); add(f'<g id="{k}" {source(k)} data-kind="{sym}" data-lon="{lo}" data-lat="{la}" data-x="{n(tx)}" data-y="{n(ty)}">')
    if "dot " + name in dict(labels):
        lead = LineString([(tx, ty), (x, y - hh / 2)]).difference(icon.buffer(3))
        if lead.length > 9: path(d_line(max(lines(lead), key=lambda q: q.length).coords), "none", TEXT, 1.8, 'stroke-dasharray="3 3"')
        add(f'<circle cx="{n(tx)}" cy="{n(ty)}" r="4" fill="{CINNABAR}" stroke="{SILK}" stroke-width="1.500"/>')
    use(sym, x, y, s); big = sym == "capital"; fs = 40 if big else 29 if sym in ("city", "pass") else 32 if sym == "sacred" else 28
    col = CINNABAR if sym in ("battle", "capital", "standard") else INK; face = CAPS if big or sym in ("sacred", "standard") else ROMAN; choice = []
    word = dry_run(lambda: letters(name, 0, 0, face, fs, col)); half = (word.bounds[2] - word.bounds[0]) / 2; near = around(box(x - hw - 2 * half, y - hh - 60, x + hw + 2 * half, y + 60), 60, True)
    for q, cx, cy in [("b", x + a * half, y + fs * .86 + b) for a in (0, -.3, .3, -.6, .6, -.85, .85) for b in (0, 6)] + [("t", x + a * half, y - hh - 9 - b) for a in (0, -.3, .3, -.6, .6, -.85, .85) for b in (0, 6)] + [(q, x + e * (hw + 9 + half), y - hh * v + fs * .25) for q, e in (("l", -1), ("r", 1)) for v in (.5, .2, .8, -.1, 1.1)]:
        choice.append((cost(affinity.translate(word, cx, cy), near) + (0 if q == side else 900) + abs(cx - x if q in "bt" else (cy - y + hh * .5) * 2) * 2, len(choice), cx, cy))
    _, _, cx, cy = min(choice); note(name, letters(name, cx, cy, face, fs, col), 3); add("</g>")
add('</g><g id="peoples">')
def camp(name, x, y, fs, rot, bend, sym, k, dy):
    """The name of a people over its tents. Returns what it covers."""
    done = [(name, letters(name, x, y, CAPS, fs, "#3b2413" if sym != "tipi" else "#234a36", rot=rot, bend=bend, track=fs * .09, hw=.16), 2)]
    s = 1.15 if k > 2 else 1; step = 46 * s
    for i in range(k):
        cx, cy = x + (i - (k - 1) / 2) * step, y + dy + (0 if i % 2 else 9) + math.sin(math.radians(rot)) * (i - (k - 1) / 2) * step
        use(sym, cx, cy, s * (1 if i % 2 else .88)); done.append(("icon " + name, box(cx - 21 * s, cy - 35 * s, cx + 21 * s, cy + 2), 3))
    if k == 4: e = -2.75 if name == "Naiman" else 2.75; cx, cy = x + e * step, y + dy + 9 + math.sin(math.radians(rot)) * e * step; use("cart", cx, cy, 1.1, e < 0); done.append(("icon " + name, box(cx - (46 if e < 0 else 30), cy - 34, cx + (30 if e < 0 else 46), cy + 2), 3))
    return done
for name, lo, la, fs, rot, bend, sym, k, dy in PEOPLES:
    x, y = map(float, to_map(lo, la)); add(f'<g {source("people-" + slug(name))}>'); rest = (fs, rot, bend, sym, k, dy)
    a, b = settle(unary_union([g.buffer(4) for _, g, _ in dry_run(lambda: camp(name, x, y, *rest))]), 100, 8, 14); a or b or None
    for q in camp(name, x + a, y + b, *rest): note(*q)
    print(f"camp {name}: moved {math.hypot(a, b):.0f} km"); add("</g>")
add('</g><g id="states">')
def write(name, lo, la, reach, pull, pad, *how, **more):
    """A name that may shift a little to stand free."""
    x, y = map(float, to_map(lo, la)); g = dry_run(lambda: letters(name, x, y, *how, **more)); a, b = settle(g.buffer(2), reach, 6, pull, True) if reach else (0, 0); note(name, letters(name, x + a, y + b, *how, **more), pad)
for name, lo, la, fs, rot, bend, col, tr in STATES: add(f'<g {source("state-" + slug(name))}>'); write(name, lo, la, 130, 5, 2, CAPS, fs, col, rot=rot, bend=bend, track=tr, hw=.13); add("</g>")
add('</g><g id="names">')
source("range-gobi"); write("G O B I", 105.4, 43.5, 60, 5, 4, CAPS, 66, "#6b3f14", rot=2, track=14, op=.85)
for name, lo, la, rot, fs in WATERS: source("water-" + slug(name)); write(name, lo, la, 0 if name == "Bohai Sea" else 72, 8, 2, ITALIC, fs, "#f3ecd6" if name == "Bohai Sea" else "#123c47", rot=rot, halo="#4a6b62" if name == "Bohai Sea" else SILK)
for name, lo, la, rot, fs in RANGES: source("range-" + slug(name)); write(name, lo, la, 80, 8, 2, ITALIC, fs, "#5b3a1a", rot=rot, track=2)
for t, lo, la in (("to the Southern Capital", 113.3, 37.05), ("to Yidu", 119.05, 36.98)): write(t, lo, la, 90, 8, 2, ITALIC, 22, "#5b4327")
add("</g>")
names = out
def shadow_layer(shapes):
    """The joined shadows, a little softer at the edge."""
    if STYLE.get("speckle") or not shapes: return ""
    g = unary_union(shapes).buffer(-1.2).buffer(3.4).buffer(-2.2); return piece(lambda: path(d_geom(g.simplify(.3)), "#3a2a12", extra=f'fill-rule="evenodd" opacity=".36" {soft("shadow")}'))
# A river or a road breaks off where a name crosses it.
under = [g.buffer(1) for k, g in labels if not k.startswith(("icon ", "dot "))]
def piece(f): keep = out; on([]); f(); g = "".join(out); on(keep); return g
def broken(k):
    cut = [g for g in under if k.intersection(g).length > 16]      # not where it only touches the edge of a name
    return [q for q in lines(k.difference(unary_union(cut))) if q.length > 14] if cut else [k]
def draw_rivers():
    for extra, col in ((1.4, "#2c3f38"), (0, "#9db597")):
        for w, k in rivers:
            for q in broken(k): path(d_smooth(q.coords), "none", col, w * .9 + extra)
LATER = {"@RIVERS@": piece(draw_rivers)} | {f"@ROAD{i}@": piece(lambda: [draw_road(q, kinds[i]) for q in broken(g)]) for i, g in enumerate(ways)}
bad = [(a[0], b[0]) for i, a in enumerate(labels) for b in labels[i + 1:] if a[1].intersection(b[1]).area > 12 and a[0].split(" ", 1)[-1] != b[0].split(" ", 1)[-1]]
print("overlaps:", bad)
for what, m, ok in (("wall", BUSY[0][0], ()), ("old wall", unary_union([BUSY[1][0], BUSY[2][0]]), ()), ("border", edges, ()), ("road", unary_union(ways).buffer(3), ()), ("river", rwater, ()), ("coast", sea.boundary.buffer(2), ()), ("lake", unary_union(lakes), ())): print(f"on a {what}:", sorted({k for k, g in labels if m.intersection(g).area > 25 and not k.startswith("dot")}))
print("hidden by the key or the frame:", [k for k, g in labels if g.intersects(taken[0]) or not WINDOW.buffer(-8).contains(g)])

# Herds graze only where a text puts them. Each stands on the nearest free ground.
on([]); add('<g id="herds">'); block = unary_union(taken + [sea.buffer(8)] + [g.buffer(8) for g in lakes] + [k.buffer(w) for w, k in rivers])
for name, lo, la, sheep in HERDS:
    tx, ty = map(float, to_map(lo, la)); spots = sorted(((math.hypot(a, b), tx + a, ty + b) for a in range(-200, 201, 8) for b in range(-200, 201, 8)))
    home = realm_jin if sheep else WINDOW.buffer(-20)      # the state herds stay in the Jin Empire
    d, x, y = next(q for q in spots if home.contains(Point(q[1], q[2])) and WINDOW.buffer(-20).contains(Point(q[1], q[2])) and not block.intersects(box(q[1] - 50, q[2] - 31, q[1] + 50, q[2] + 13)))
    print(f"herd {name}: {d:.0f} km from its point"); add(f'<g id="herd-{name}" {source("herd-" + name)} data-x="{n(tx)}" data-y="{n(ty)}">'); use("herd" if sheep else "horses", x, y, .86); add("</g>")
    g = box(x - 50, y - 31, x + 50, y + 13); taken.append(g); block = block.union(g)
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
cand = [(height[i, j] + R(-120, 120), gx[i, j], gy[i, j]) for i in range(8, gx.shape[0] - 6, 3 if LOOK != "crags" else 2) for j in range(8, gx.shape[1] - 6, 3 if LOOK != "crags" else 2) if relief[i, j] > floor[i, j] and height[i, j] > 730]
def curl(x, y, w):
    """In the misty style, let a band of mist lie across the foot of the range."""
    if STYLE.get("ridges"):
        s = w / 135 * R(.85, 1.15); add(f'<use href="#curl{random.randrange(5)}" transform="translate({n(x + R(-.2, .2) * w)} {n(y + R(1, 5))}) scale({random.choice((1, -1)) * s:.2f} {min(s, 1.5):.2f})"/>')
SPAN = {"L": (118, 56), "M": (82, 34), "S": (44, 18)} if LOOK == "ridges" else {"L": (122, 60), "M": (86, 38), "S": (50, 18)} if LOOK == "crags" else {"L": (100, 66), "M": (66, 40), "S": (36, 20)}
FOOT = {"ridges": {"L": 80, "M": 58, "S": 28}, "crags": {"L": 64, "M": 46, "S": 30}}.get(LOOK, {"L": 57, "M": 40, "S": 27})   # half the drawn width
border = prep(edges)
if LOOK == "crags":
    shapes, bodies = [], []
    for r, x, y in sorted(cand, reverse=True):
        near = [k for a, b, k in shapes if math.hypot(a - x, (b - y) * 1.6) < 330]
        want = ["tower", "range", "twins", "dome"] if r > 1250 else ["range", "twins", "dome", "slope", "knolls"] if r > 940 else ["slope", "knolls", "low", "dome"] if r > 810 else ["low", "slope", "small"]
        random.shuffle(want); want.sort(key=near.count)   # the neighbours should differ
        if r < 880 and random.random() > .6: continue
        for shape in want + (["slope", "knolls", "low", "small"] if r > 810 else ["low", "small"]):
            lone = lonlat(x, y)
            if shape == "small" and random.random() > (.55 if lone[0] > 118.5 and lone[1] > 44.3 else .03): continue        # few hills stand alone, but the low Khingan is made of them
            if shape == "low" and sum(k == "low" and math.hypot(a - x, (b - y) * 1.5) < 270 for a, b, k in shapes) > 1: continue
            big = R(.95, 1.5) + max(min(r, 2100) - 1000, 0) / 2600; w, h = VIEWS[shape]; w, h = w * big, h * big
            foot = Polygon([(x - w, y + 11 * big), (x - w * .95, y - h * .3), (x - w * .5, y - h), (x + w * .5, y - h), (x + w * .95, y - h * .3), (x + w, y + 11 * big)]); dark = Polygon([(x - w * .5, y + 4), (x + h * SUN[0], y + h * SUN[1] + 4), (x + w, y + 4)])
            if free.intersects(foot) or wet.intersects(foot) or border.intersects(foot) or border.intersects(dark) or free.intersects(dark) or river.intersects(foot): continue
            if any(abs(x - a) < (w + c) * .76 and (y - h * .86 < b + 7 * e if y > b else b - d * .86 < y + 7 * big) for a, b, c, d, e in bodies): continue   # no mountain hides the foot of another
            bodies.append((x, y, w, h, big)); shapes.append((x, y, shape)); placed.append((x, y, w * 2, h)); e = grid(elev, x, y); tone = "o" if grid(dry, x, y) > .62 and e < 2300 else "g"
            AT = f"translate({n(x)} {n(y)}) scale({big:.2f})"; keep = out; on([])
            if True:
                SPOT[:] = x, y, big; add(f'<g transform="{AT}" stroke-linecap="round" stroke-linejoin="round">'); view(shape, tone); add("</g>")
            SPOT[:] = 0, 0, 1; group = out; on(keep); scenery.append((y, lambda group=group: out.extend(group))); break
    cand = []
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
        scenery.append((y, lambda k=k, x=x, y=y, w=w, h=h, big=big, f=1 if LOOK == "ridges" else random.choice((1, -1)): (LOOK != "ridges" and cast([(x - w * .4, y), (x - w * .24, y - h * .45), (x - w * .06, y - h * .92), (x + w * .1, y - h * .8), (x + w * .26, y - h * .42), (x + w * .44, y)], y + 2), mist(x + R(-20, 20), y + 4, w * .8, h * .26, .75), add(f'<use href="#{k}" transform="translate({n(x)} {n(y)}) scale({f * big:.2f} {big:.2f})"/>'), kind != "S" and curl(x, y, w)))) 
        break
hills = prep(unary_union([box(x - w * .5, y - h, x + w * .5 + (h * .3 if LOOK == "crags" else 0), y + (h * .42 + 6 if LOOK == "crags" else 3)) for x, y, w, h in placed]))
ground = [(0, 0, 0, 0)]                  # what already stands in the open
def scatter(count, gap, ok, size, make):
    done = []
    for _ in range(count):
        x, y = R(B + 14, W - B - 14), R(B + 30, H - B - 8)
        if not ok(x, y) or (done and np.any(np.all(abs(np.array(done) - (x, y)) < (gap, gap * .55), axis=1))): continue
        g = box(x - size[0], y - size[1], x + size[0], y + 4); q = np.array(ground)
        if np.any((q[:, 0] < g.bounds[2]) & (q[:, 2] > g.bounds[0]) & (q[:, 1] < g.bounds[3]) & (q[:, 3] > g.bounds[1])): continue
        if free.intersects(g) or wet.intersects(g) or river.intersects(g) or hills.intersects(g): continue
        done.append((x, y)); ground.append(g.bounds); make(x, y)
def wooded(x, y):
    lo, la = lonlat(x, y); return (la > 50.1 and grid(dry, x, y) < .3) or (lo > 120.7 and la > 46.8 and lo < 123.2) or (lo > 125.6 and la < 46.5 and la > 41) or (lo > 105.5 and lo < 111 and la > 48.6)
def grove(x, y):
    if LOOK != "peaks" and random.random() < .4:
        for q in range(random.choice((1, 2, 2))): a, b = x + q * 15 - 7, y + R(-5, 4); scenery.append((b, lambda q=(random.randrange(4), a, b, R(.62, .8)): use(f"tall{q[0]}", q[1], q[2], round(q[3], 2))))
        return
    t = random.choice("001")
    for _ in range(random.choice((1, 2, 2))): a, b = x + R(-15, 15), y + R(-7, 5); scenery.append((b, lambda q=(a, b, R(.8, 1.15), t): pine(*q)))
free = prep(unary_union(taken))
if LOOK == "crags":                      # low green land, like the banks and islets of the painting
    def bank(x, y):
        w = R(52, 96); top = [(x + w * u, y - 9 * (1 - u * u) ** .8 * R(.75, 1.15)) for u in np.linspace(-1, 1, 9)]; low = [(x + w * u, y + 4 * (1 - u * u)) for u in np.linspace(.8, -.8, 5)]
        def make():
            path(d_smooth(top + low, True), "url(#bank)"); path(d_smooth(top[1:-1]), "none", MLINE, .7, 'opacity=".45"')
            path("".join(f"M{n(x + R(-.7, .7) * w)} {n(y - R(5, 9))}h.1" for _ in range(9)), "none", "#1c2b1e", 2.4, 'stroke-linecap="round" opacity=".6"')
        scenery.append((y - 60, make))
    scatter(1500, 205, lambda x, y: grid(dry, x, y) < .42, (98, 16), bank)
scatter(5200, 46, wooded, (36, 46) if LOOK != "peaks" else (24, 34), grove)
scatter(2600, 74, lambda x, y: grid(dry, x, y) < .42 and not wooded(x, y), (13, 14), lambda x, y: scenery.append((y, lambda: use("grass", x, y, 1.2))))
scatter(2200, 84, lambda x, y: grid(dry, x, y) > .62, (36, 16), lambda x, y: scenery.append((y, lambda: use("dune", x, y, 1.1))))
if STYLE.get("ridges"):                  # bands of mist drift over the open country too
    scatter(700, 330, lambda x, y: grid(dry, x, y) < .5, (95, 22), lambda x, y: scenery.append((y - 40, lambda: add(f'<use href="#curl{random.randrange(5)}" transform="translate({n(x)} {n(y)}) scale({random.choice((1, -1)) * R(1.1, 1.5):.2f} 1.5)"/>'))))
on(main); add('<g id="scenery">')
out.extend(HAZE); add("@SHADOWS@")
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
seal(W - B - 112, SEALS, 78, "可汗之汗"); seal(W - B - 96, SEALS + 92, 46, "草原", True)
add("</g>")
add(f'<rect x="{B}" y="{B}" width="{W-2*B}" height="{H-2*B}" fill="url(#vig)"/>')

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
layer, SHADOWS = SHADOWS, []; at = len(out)
KEY = [("capital", .56, "Capital"), ("city", .85, "Walled town"), ("pass", .62, "Mountain pass"), ("battle", 1, "Battle or raid"), ("ger", 1, "Steppe people"), ("tipi", 1, "Forest people"), ("lake", 1, "Storied lake"), ("banner", .55, "Gathering place"), ("tower", 1.5, "Border wall"), ("oldwall", 1, "Old earth wall"), ("road", 1, "Road"), ("trail", 1, "Steppe trail"), ("herd", .54, "Known pasture")]
for i, (k, s, t) in enumerate(KEY):
    kx, ky = x + 62 + (i % 3) * 216, y + 190 + (i // 3) * 63
    if k == "tower": path(f"M{kx-24} {ky-3}H{kx+26}", "none", INK, 13); path(f"M{kx-24} {ky-3}H{kx+26}", "none", "#cdb083", 9.5); path(f"M{kx-24} {ky-3}H{kx+26}", "none", "#8a5a28", 9, 'stroke-dasharray=".8 5" opacity=".55"')
    if k == "oldwall":
        rampart_line(LineString([(kx - 32, ky - 2), (kx - 8, ky - 7), (kx + 14, ky - 5), (kx + 34, ky - 9)]), 8, True); stub(kx + 4, ky - 6, 1.1)
    elif k in ("road", "trail"): add('<g stroke-linecap="round">'); draw_road(LineString([(kx - 28, ky + 1), (kx - 10, ky - 9), (kx + 8, ky - 9), (kx + 28, ky - 17)]), k); add("</g>")
    else: use(k, kx, ky, s)
    letters(t, kx + 40, ky - 6, ROMAN, 19, INK, "start", halo=None)
out.insert(at, shadow_layer(SHADOWS)); SHADOWS = layer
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
def fade(k, stops, where): add(f'<linearGradient id="{k}" {where}>' + "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in stops) + "</linearGradient>")
for i, (a, z) in enumerate(((2, 2 + E), (B - 2, B - 2 - E))):     # dark outside, pale towards the pattern
    lo, hi = min(a, z), max(a, z)
    for j, (x0, y0, x1, y1, shape) in enumerate(((0, a, 0, z, ((lo, lo), (W - lo, lo), (W - lo, hi), (lo, hi))), (0, H - a, 0, H - z, ((lo, H - lo), (W - lo, H - lo), (W - lo, H - hi), (lo, H - hi))),
                                                 (a, 0, z, 0, ((lo, lo), (hi, hi), (hi, H - hi), (lo, H - lo))), (W - a, 0, W - z, 0, ((W - lo, lo), (W - hi, hi), (W - hi, H - hi), (W - lo, H - lo))))):
        fade(f"edge{i}{j}", zip((0, .33, .7, 1), AZ), f'gradientUnits="userSpaceOnUse" x1="{n(x0)}" y1="{n(y0)}" x2="{n(x1)}" y2="{n(y1)}"')
        path("M" + "L".join(f"{n(x)} {n(y)}" for x, y in shape) + "Z", f"url(#edge{i}{j})")
RED = NAME == "scroll"                    # gold and red on dark green, the colours of the first painted version
rim = MA[3] if RED else MA[2]
fade("green", ((0, rim), (.2, MA[1]), (.8, MA[1]), (1, rim)), 'x1="0" y1="0" x2="0" y2="1"')
add('<radialGradient id="petal">' + "".join(f'<stop offset="{o}" stop-color="{c}"/>' for o, c in ((.42, AZ[3]), (.6, AZ[2]), (.78, AZ[1]), (1, AZ[0]))) + "</radialGradient>")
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
    add(f'<g transform="{tr}">'); path(f"M0 {n(I)}H{n(L_)}V{n(I+7*C)}H0Z", "url(#green)")     # a plain green field, paler at its edges
    k = 3; r = k * 7 * C                  # the pattern only near the corners, like the ends of a painted beam
    winding(k); add(f'<g transform="translate({n(L_ - r)} 0)">'); winding(k); add("</g>")
    for x in (r, L_ - r): path(f"M{n(x)} {n(I)}v{n(7*C)}", "none", POWDER, 5); path(f"M{n(x-2.5)} {n(I)}v{n(7*C)}M{n(x+2.5)} {n(I)}v{n(7*C)}", "none", INK, .9)
    path(f"M0 {n(I)}H{n(L_)}V{n(I+7*C)}H0Z", "none", INK, 1.4); add("</g>")
q = 7 * C / 2
def calyx(r): return d_smooth([(r * k * math.cos(a), r * k * math.sin(a)) for j in range(4) for t, k in ((-.62, .80), (-.42, .93), (-.18, .94), (0, 1.05), (.18, .94), (.42, .93), (.62, .80)) for a in (j * math.pi / 2 + t,)], True)
for cx in (I + q, W - I - q):             # in the corners, a flower in the shape of a persimmon calyx
    for cy in (I + q, H - I - q):
        add(f'<g transform="translate({n(cx)} {n(cy)})">'); path(f"M{n(-q)} {n(-q)}H{n(q)}V{n(q)}H{n(-q)}Z", MA[0], INK, 1.4); path(f"M{n(-q+4)} {n(-q+4)}H{n(q-4)}V{n(q-4)}H{n(-q+4)}Z", CINNABAR if RED else MA[1], MA[2], 1.2)
        for r, c in ((.93, POWDER), (.88, "url(#petal)")): path(calyx(q * r), c)
        for m, r0, c in ((8, .33, MA[0]), (8, .27, MA[1])): path("".join(f"M0 0C{n(q*r0*1.3*math.cos(a-.5))} {n(q*r0*1.3*math.sin(a-.5))} {n(q*r0*1.5*math.cos(a-.12))} {n(q*r0*1.5*math.sin(a-.12))} {n(q*r0*1.5*math.cos(a))} {n(q*r0*1.5*math.sin(a))}C{n(q*r0*1.5*math.cos(a+.12))} {n(q*r0*1.5*math.sin(a+.12))} {n(q*r0*1.3*math.cos(a+.5))} {n(q*r0*1.3*math.sin(a+.5))} 0 0Z" for a in np.arange(m) * math.pi / 4), c, POWDER, .8)
        add(f'<circle r="{n(q*.13)}" fill="{GOLD}" stroke="{INK}" stroke-width=".8"/></g>')
add("</g>")
if TEXTURE == "silk":
    # The names and the whole key are lifted above the silk and stay clean. Everything drawn, the compass and the seals lie under it.
    rest, text, i = [], [], 0
    while i < len(out):
        said = re.match('<g role="img" aria-label="([^"]*)"', out[i])
        if not said or said[1] == "N" or said[1] in "北東南西可汗之草原": rest.append(out[i]); i += 1; continue
        j = i
        while not out[j].endswith("</g></g>"): j += 1
        text += out[i:j + 1]; i = j + 1
    a = rest.index('<g id="key">'); b = next(k for k in range(a, len(rest)) if rest[k].startswith('<g id="frame"')) - 1
    assert rest[b] == "</g></g>"; key = ['<g clip-path="url(#window)">', *rest[a:b], "</g></g>"]; rest[a:b + 1] = ["</g>"]
    on(rest); silk("silk-over", dict(stain=.22, weft=.3, gleam=.26, warp=.3, wear=.4))
    if HEX or REGIONS:                   # over the painting, but under the names and the key
        kinds_of = {name: "town" if sym == "city" else sym for name, _, sym, *_ in PLACES}; icons = {}
        for k, g in labels:
            if k.startswith("icon "): icons.setdefault(k[5:], []).append(g)
        icons = [(k, kinds_of.get(k, "people"), *unary_union(g).centroid.coords[0]) for k, g in icons.items()]
        korea = box(*to_map(124.4, 39.9), W, H)
        hills = [box(x - w / 2, y - h, x + w / 2, y) for x, y, w, h in placed]
    if HEX:
        cells, left, top = hexes.survey(WINDOW, sea, card, hills, lambda x, y: grid(dry, x, y),
                                        realm_jin, Polygon(pts(xia)).buffer(0), korea.difference(realm_jin), wall, [L["outer"], *lines(L["north"])], list(zip(kinds, ways)), icons, lonlat)
        hexes.save(cells, os.path.join(M.HERE, "hexes.csv")); d = hexes.lines(cells, left, top); add('<g id="hexes" stroke-linecap="round">')
        path(d, "none", "#f3e0ae", 6.5, 'opacity=".34"'); path(d, "none", "#241c14", 2.8, 'opacity=".78"'); add("</g>")
    if REGIONS:
        rows = regions.read(M.HERE); spot = {k: (x, y) for k, _, x, y in icons}; tangut = Polygon(pts(xia)).buffer(0).difference(realm_jin); korea = box(to_map(124.1, 40)[0], to_map(124.4, 40.6)[1], W, H).difference(realm_jin)
        drawn = {k: unary_union([g for q, g in labels if q in (k, "icon " + k)]).buffer(9) for k in {q for q, _ in labels if q[:4] != "dot "}}
        beyond = max(polys(box(0, 1650, 1200, H).difference(unary_union([tangut, realm_jin]))), key=lambda g: g.bounds[2])   # south of Western Xia, not part of the game
        lands = dict(jin=realm_jin, xia=tangut, koryo=korea, steppe=box(-200, -200, W + 200, H + 200).difference(unary_union([realm_jin, tangut, korea])))
        corner = unary_union([box(0, card[1] - 11, card[0] + card[2] + 24, H), beyond]); old = unary_union([L["outer"], *lines(L["north"])])
        cells, inside = regions.grow(rows, gx, gy, relief, sea, lakes, rivers, [wall, L["outer"]], lands, corner, WINDOW, to_map, drawn)
        arcs, cells = regions.trace(cells, inside, gx, gy, len(rows)); found = regions.survey(rows, cells, arcs, gx, gy, dry, hills, lands, wall, old, rivers, lakes, list(zip(kinds, ways)), spot)
        # the lines: between realms the border itself, between others the one that grew. A wall is border enough
        borders = unary_union([lands[k].boundary for k in ("jin", "xia", "koryo")]).intersection(WINDOW.difference(unary_union([sea, corner]))).difference(wall.buffer(14))
        inner = [g.difference(L["outer"].buffer(9)) for a, b, g in arcs if a >= 0 and rows[a]["land"] == rows[b]["land"]]
        edge = [g for g in lines(linemerge([q for g in inner for q in lines(g)])) if g.length > 12] + lines(linemerge(lines(borders)) if hasattr(borders, "geoms") else borders)
        d = "".join(d_line(g.coords) for g in edge); add('<g id="regions" stroke-linecap="round" stroke-linejoin="round">')
        path(d, "none", "#f3e0ae", 11, 'opacity=".36"'); path(d, "none", hide("#3a1f12"), 4.6, 'opacity=".88"'); add("</g>")
        cut = lambda s: s.split(" ", 1) if len(s) > 13 and " " in s else [s]; NS = 29
        width = lambda s: sum(advance(CAPS, c, s[i + 1:i + 2]) * NS + 1.5 for i, c in enumerate(s))
        free = regions.spots(rows, cells, gx, gy, [g for _, g in labels] + [sea], cut, lambda ws: (max(map(width, ws)), 24 * len(ws) + 8 * (len(ws) - 1)), sea)
        whole, out, add = out, [], None; on(out)
        for q, f, (name, army) in zip(rows, found, free):
            f["army"] = [round(v, 1) for v in army]
            if name:
                ws = cut(q["name"])
                for i, s in enumerate(ws): letters(s, name[1], name[2] + 10 + (i - (len(ws) - 1) / 2) * 32, CAPS, NS, hide("#4a1f3a"), track=1.5, hw=.24)
        text += out; on(whole)
        with open(os.path.join(M.HERE, "regions.json"), "w", encoding="utf-8") as f: json.dump(found, f, ensure_ascii=False, indent=1); f.write("\n")
        regions.describe(rows, found, os.path.join(M.HERE, "regions.md"))
        with open(os.path.join(M.HERE, "outlines.json"), "w", encoding="utf-8") as f: json.dump(regions.outlines(rows, arcs, free), f); f.write("\n")
    out.extend(key); add('<g id="lettering">'); add("\n".join(text)); add("</g>")
add("</svg>")
LATER["@SHADOWS@"] = shadow_layer([unary_union(SHADOWS).difference(sea).intersection(WINDOW)]) if SHADOWS else ""
svg = "\n".join(out)
for k, v in LATER.items(): svg = svg.replace(k, v)
svg = svg.replace("@GLYPHS@", "".join(f'<path id="{i}" d="{d}"/>' for i, d in GLYPHS.values()))
svg = recolour(svg, NAME)
for k in ("land-relief land-coast land-yellow-river land-lakes wall-line wall-form realm-jin realm-western-xia symbol-ger symbol-forest-tent symbol-cart symbol-banner symbol-white-standard symbol-swords symbol-capital symbol-city symbol-pass "
          "symbol-lake scenery-trees scenery-pines scenery-grass scenery-dunes scenery-camps style-mountains style-crags style-banks style-borders style-shadows style-mist style-silk style-colours style-frame style-seals style-directions style-letters title hexes-grid hexes-ground hexes-lines").split(): source(k)
if USED != set(SOURCES): sys.exit(f"sources.csv: no row for {sorted(USED - set(SOURCES))}, nothing drawn for {sorted(set(SOURCES) - USED)}")
loose = [i for i, q in SOURCES.items() if (q["basis"] in ("guess", "invented") or q["position"] == "guess") and not q["made_up"] and i not in ("land-yellow-river",)]
if loose: sys.exit(f"sources.csv: say what is made up for {loose}")
if NAME == "scroll" and TEXTURE == "silk" and not HEX and not REGIONS:
    GROUPS = [("place", "Places"), ("people", "Peoples"), ("state", "States"), ("water", "Waters"), ("range", "Mountains and desert"), ("land", "The land"), ("wall", "Walls"), ("realm", "Borders"), ("road", "Roads"), ("symbol", "Symbols"), ("herd", "Pastures"), ("scenery", "Scenery"), ("style", "Style"), ("title", "Title"), ("hexes", "Hexes of the board")]
    with open(os.path.join(M.HERE, "sources_intro.md"), encoding="utf-8") as f: md = f.read()
    count = {b: sum(q["basis"] == b for q in SOURCES.values()) for b in ("checked", "measured", "seen", "general", "guess", "invented")}
    md = md.replace("@COUNTS@", ", ".join(f"{v} {b}" for b, v in count.items()))
    md = md.replace("@MADEUP@", "\n".join(f"- **{q['shown']}:** {q['made_up']}." for q in SOURCES.values() if q["made_up"]))
    for g, t in GROUPS:
        md += f"\n## {t}\n\n| On the map | Basis | Position | What it rests on | Doubts and choices |\n| --- | --- | --- | --- | --- |\n"
        md += "".join(f"| {q['shown']} | {q['basis']} | {q['position']} | {q['source']} | {q['doubt']} |\n" for i, q in SOURCES.items() if i.split("-")[0] == g)
    with open(os.path.join(M.HERE, "sources.md"), "w", encoding="utf-8") as f: f.write(md)
    print("sources:", count)
MAIN = NAME == "scroll" and TEXTURE == "silk"
name = "board.svg" if HEX else "board-regions.svg" if REGIONS else "illustrated-map.svg" if MAIN else f"candidates/{NAME}.svg" if TEXTURE == "plain" else f"candidates/{NAME}-{TEXTURE}.svg"
os.makedirs(os.path.join(M.HERE, "candidates"), exist_ok=True)
with open(os.path.join(M.HERE, name), "w") as f: f.write(svg)
print(name, len(svg) // 1024, "KB", W, "x", H)
