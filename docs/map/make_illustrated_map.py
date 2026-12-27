"""Draw illustrated-map.svg: the map of make_map.py as a painted scroll.

Everything is vector and made by this script. Land, water, walls, places and peoples come
from the same data as make_map.py, and the mountains stand where the elevation data has
rugged country. Trees, grass, dunes, clouds, camps and horses are decoration.

    build/map-env/bin/python docs/map/make_illustrated_map.py [folder for downloaded data]

One unit is one kilometre. Each place is a group with an id (place-zhongdu) and data-lon,
data-lat, so that a program can find it.
"""
import math, os, random, re, tarfile, unicodedata
import numpy as np
import shapely
import matplotlib
from matplotlib.ft2font import FT2Font, Kerning
from matplotlib.path import Path as MP
from matplotlib.textpath import TextPath
from scipy.ndimage import gaussian_filter, map_coordinates, maximum_filter, minimum_filter
from shapely import affinity
from shapely.geometry import LineString, MultiPolygon, Point, Polygon, box
from shapely.ops import unary_union
from shapely.prepared import prep
import contourpy
import make_map as M

random.seed(1206)
R = random.uniform
X0, Y0, X1, Y1 = -1450, -900, 1680, 905
B = 105                                    # width of the frame
W, H = X1 - X0 + 2 * B, Y1 - Y0 + 2 * B
AEA = "+proj=aea +lat_1=42 +lat_2=50 +lat_0=45 +lon_0=107 +datum=WGS84 +units=km"
fwd = M.Transformer.from_crs("EPSG:4326", AEA, always_xy=True).transform
inv = M.Transformer.from_crs(AEA, "EPSG:4326", always_xy=True).transform
WINDOW = box(B, B, W - B, H - B)
INK, SILK, CINNABAR, GOLD, AZURE, MALACHITE = "#2a2420", "#ecd9ab", "#a5301f", "#d3a349", "#1f5c7a", "#3f8a6b"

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
    if halo: add(f'<g fill="none" stroke="{halo}" stroke-width="{hw*EM:.0f}" stroke-linejoin="round" opacity=".85">{uses}</g>')
    add(f'<g fill="{fill}">{uses}</g></g>')
    return unary_union(areas).convex_hull

# ---------------------------------------------------------------- things to draw
def mountain(x, y, w, h, snow, tone):
    """One peak in the blue and green manner: colour at the top, bare silk at the foot."""
    peaks = [(0, 1, .5)]
    if w > 62: peaks = [(-.27, R(.55, .72), .3), (.28, R(.5, .7), .3)] + peaks
    for cx, ph, hw in peaks:
        px, pw, hh = x + cx * w, hw * w, h * ph
        prof = [(-1, 0), (-.74, .2), (-.5, .45), (-.27, .74), (-.1, .95), (.06, 1), (.2, .84), (.42, .52), (.68, .25), (1, 0)]
        q = [(px + (a + R(-.04, .04)) * pw, y - (b + (R(-.05, .05) if 0 < b < 1 else 0)) * hh) for a, b in prof]
        d = d_smooth(q)
        path(d + "Z", f"url(#m{tone})")
        if snow and hw == .5:
            cap = [q[3], q[4], q[5], q[6]]; low = [(q[6][0] + 1, q[6][1] + hh * .05), (px + .1 * pw, y - .72 * hh), (px + .02 * pw, y - .82 * hh), (px - .1 * pw, y - .68 * hh)]
            path(d_smooth(cap + low, True), "#f7f1e1", "none")
        for s, e, bow in ((-.02, -.36, -.06), (.07, .12, .05), (.1, .5, .1), (-.12, -.62, -.05)):  # folds
            t0, t1 = R(.86, .93), R(.18, .42)
            path(d_smooth([(px + s * pw, y - t0 * hh), (px + ((s + e) / 2 + bow) * pw, y - (t0 + t1) / 2 * hh), (px + e * pw * .8, y - t1 * hh * .8)]), "none", "#173f4d", 1.1, 'stroke-linecap="round" opacity=".5"')
        edge = d if hw == .5 else d_smooth(q[:8] if cx < 0 else q[4:])   # hide the inner foot of a shoulder
        path(edge, "none", INK, 1.9 if hw == .5 else 1.4, 'stroke-linecap="round"')
        path(d_smooth([(a + 2.2, b + 3) for a, b in q[1:5]]), "none", "#e7c777", 1.1, 'opacity=".8"')

PEAKS = 5
def mountain_symbols():
    for tone in range(4):
        for snow in ((0, 1) if tone == 0 else (0,)):
            for big in (0, 1):
                for v in range(PEAKS):
                    add(f'<g id="p{tone}{snow}{big}{v}">'); w = 100 if big else 55; mountain(0, 0, w, w * .76, snow, tone); add("</g>")
def pine(x, y, s, tone):
    add(f'<use href="#pine{tone}" transform="translate({n(x)} {n(y)}) scale({s:.2f})"/>')
def use(k, x, y, s=1, flip=False, extra=""):
    add(f'<use href="#{k}" transform="translate({n(x)} {n(y)}) scale({"-" if flip else ""}{s:g} {s:g})"{extra}/>')

def ger_symbol(k, band):
    add(f'<g id="{k}" stroke="{INK}" stroke-width="1.5" stroke-linejoin="round" stroke-linecap="round">')
    path("M-20 0C-20.500 -7 -20 -11 -19 -14C-12 -20 -7 -23.500 -4 -25L4 -25C7 -23.500 12 -20 19 -14C20 -11 20.500 -7 20 0C12 2.500 -12 2.500 -20 0Z", "#f8f0dc", INK, 1.5)
    path("M-19 -14C-10 -11.500 10 -11.500 19 -14L18.500 -10.500C9 -8 -9 -8 -18.500 -10.500Z", band, "none")
    path("M-19 -14C-10 -11.500 10 -11.500 19 -14M-12 -19L-15 -13M12 -19L15 -13M-5 -24L-7 -12.500M5 -24L7 -12.500M-20 -5C-14 -3.500 -10 -3 -6 -3M20 -5C14 -3.500 10 -3 6 -3", "none", INK, .8, 'opacity=".6"')
    path("M-4.500 1.700V-9.500H4.500V1.700Z", CINNABAR, INK, 1.1); path("M0 1.500V-9", "none", GOLD, .9)
    path("M-4.500 -25C-3 -28 3 -28 4.500 -25Z", CINNABAR, INK, 1.1); add("</g>")

def roof(x, y, w, h, col):
    """A curved roof with turned-up corners, its ridge h above y."""
    a, r = w / 2, w * .27
    path(f"M{n(x-a-5)} {n(y-5)}C{n(x-a+2)} {n(y-1)} {n(x-r-3)} {n(y-h*.45)} {n(x-r)} {n(y-h)}L{n(x+r)} {n(y-h)}C{n(x+r+3)} {n(y-h*.45)} {n(x+a-2)} {n(y-1)} {n(x+a+5)} {n(y-5)}C{n(x+a)} {n(y+2)} {n(x-a)} {n(y+2)} {n(x-a-5)} {n(y-5)}Z", col, INK, 1.5)
    for i in range(-3, 4): path(f"M{n(x+i*r/3.6)} {n(y-h+1)}L{n(x+i*a/4.1)} {n(y-1)}", "none", INK, .7, 'opacity=".45"')
    path(f"M{n(x-r-3)} {n(y-h-2)}L{n(x-r)} {n(y-h)}H{n(x+r)}L{n(x+r+3)} {n(y-h-2)}", "none", GOLD, 2.4, 'stroke-linecap="round"')
def rampart(x0, x1, y, h, col="#c9ab7c"):
    d, s, t = f"M{n(x0)} {n(y)}V{n(y-h)}", 5, x0
    while t < x1 - .1: d += f"h2.500v-3.500h{n(s-2.5)}v3.500"; t += s
    path(d + f"V{n(y)}Z", col, INK, 1.4)
    for k in (.33, .66): path(f"M{n(x0+2)} {n(y-h*k)}H{n(x1-2)}", "none", INK, .7, 'stroke-dasharray="7 3" opacity=".4"')
def symbols():
    ger_symbol("ger", AZURE); ger_symbol("ger2", MALACHITE); ger_symbol("ger3", "#c98a2e")
    add('<g id="tipi">')       # the birch-bark tents of the forest peoples
    path("M-15 0L-1 -31L1 -31L15 0C7 3 -7 3 -15 0Z", "#e6d5b0", INK, 1.5); path("M-4 -34L6 -22M4 -34L-6 -22M0 -36V-26", "none", INK, 1.3)
    path("M-4 1.800L0 -14L4 1.800Z", "#5b4327", INK, 1); path("M-11 -8L-4 -10M11 -8L4 -10M-7 -17L-2 -19M7 -17L2 -19", "none", INK, .8, 'opacity=".6"'); add("</g>")
    for k, c in (("0", "#2f6b52"), ("1", "#4c8059")):
        add(f'<g id="pine{k}">'); path("M0 0V-7", "none", "#4a3522", 2.2)
        path("M-8 -5C-4 -8 -3 -11 -2.500 -13L-6 -12C-3 -16 -2 -19 0 -25C2 -19 3 -16 6 -12L2.500 -13C3 -11 4 -8 8 -5C3 -3.500 -3 -3.500 -8 -5Z", c, "#1d3b30", 1); add("</g>")
    add('<g id="grass">'); path("M-6 0C-7 -4 -8 -6 -10 -8M-2 0C-2 -5 -3 -8 -4 -11M2 0C2 -5 4 -8 5 -10M6 0C7 -3 9 -5 11 -6", "none", "#6d7b3c", 1.3, 'stroke-linecap="round"'); add("</g>")
    add('<g id="dune">'); path("M-30 0C-18 -2 -10 -12 0 -13C8 -10 16 -1 32 0", "none", "#a8743a", 1.6, 'stroke-linecap="round"'); path("M0 -13C-3 -8 2 -5 -4 0M-9 -8C-10 -5 -8 -3 -12 0M8 -8C8 -5 11 -3 9 0", "none", "#a8743a", .9, 'opacity=".7"'); add("</g>")
    add('<g id="horse">')      # a horse at the gallop, facing right
    leg = lambda p: path(d_line(p), "none", "currentColor", 3.1, 'stroke-linejoin="round" stroke-linecap="round"')
    leg([(-15, -19), (-22, -12), (-31, -9), (-35, -5)]); leg([(-13, -18), (-17, -9), (-26, -5), (-29, 0)])
    leg([(13, -19), (24, -14), (32, -16), (37, -13)]); leg([(12, -18), (20, -9), (28, -9), (33, -5)])
    path(d_smooth([(-20, -26), (-10, -31), (2, -29), (11, -31), (19, -39), (25, -46), (27, -50), (30, -46), (36, -41), (41, -36), (39, -33), (33, -35), (28, -36), (23, -28), (19, -19), (10, -16), (-2, -18), (-11, -16), (-20, -18)], True), "currentColor")
    path("M26 -48C18 -47 12 -41 7 -32C13 -33 19 -38 26 -48Z", "currentColor"); path("M22 -47C14 -48 6 -42 0 -40M18 -43C10 -43 6 -38 -1 -35", "none", "currentColor", 2.2, 'stroke-linecap="round"')
    path("M-19 -27C-28 -34 -38 -30 -49 -33C-40 -25 -32 -23 -20 -21Z", "currentColor"); add("</g>")
    add('<g id="standard">')   # the white standard with nine tails
    path("M0 0V-62", "none", INK, 2.6, 'stroke-linecap="round"'); path("M0 -62L-3.500 -69L0 -80L3.500 -69Z", GOLD, INK, 1.2)
    for i in range(9):
        a = (i - 4) / 4; path(f"M{n(a*11)} -57C{n(a*17)} -48 {n(a*16)} -40 {n(a*19)} {n(-30+abs(a)*5)}", "none", INK, 4.6, 'stroke-linecap="round"'); path(f"M{n(a*11)} -57C{n(a*17)} -48 {n(a*16)} -40 {n(a*19)} {n(-30+abs(a)*5)}", "none", "#fbf6e8", 2.8, 'stroke-linecap="round"')
    add(f'<ellipse cx="0" cy="-58" rx="13" ry="4" fill="{GOLD}" stroke="{INK}" stroke-width="1.300"/></g>')
    add('<g id="capital">'); rampart(-46, 46, 0, 19)
    for x in (-40, 40): rampart(x - 9, x + 9, 0, 26); roof(x, -28, 22, 11, MALACHITE)
    path("M-22 -19V-34H22V-19Z", "#d9583c", INK, 1.4); path("M-13 -19V-34M-4.500 -19V-34M4.500 -19V-34M13 -19V-34", "none", INK, 1)
    roof(0, -33, 54, 14, "#c8902c"); path("M-13 -47V-56H13V-47Z", "#d9583c", INK, 1.3); path("M-5 -47V-56M5 -47V-56", "none", INK, 1); roof(0, -55, 36, 14, "#c8902c")
    path("M-7 0V-9C-7 -14 7 -14 7 -9V0Z", INK); add("</g>")
    add('<g id="city">'); rampart(-25, 25, 0, 14); path("M-12 -14V-23H12V-14Z", "#d9583c", INK, 1.2); path("M-4 -14V-23M4 -14V-23", "none", INK, .9); roof(0, -22, 32, 13, "#4d6f78"); path("M-5 0V-6C-5 -10 5 -10 5 -6V0Z", INK); add("</g>")
    add('<g id="pass">'); path(d_smooth([(-38, 0), (-31, -20), (-24, -34), (-16, -22), (-8, 0)]), "url(#m1)", INK, 1.5); path(d_smooth([(8, 0), (17, -25), (25, -39), (32, -20), (39, 0)]), "url(#m1)", INK, 1.5)
    rampart(-14, 14, 0, 17); roof(0, -19, 24, 11, "#4d6f78"); path("M-5 0V-8C-5 -12 5 -12 5 -8V0Z", INK); add("</g>")
    add('<g id="battle">')     # crossed sabres
    for f in (1, -1):
        add(f'<g transform="scale({f} 1)">'); path("M-15 -2C-4 -8 9 -19 14 -35C17 -20 5 -5 -11 2Z", "#f3ead2", INK, 1.5); path("M-17 -7L-8 4", "none", GOLD, 3.4, 'stroke-linecap="round"'); path("M-13 -1L-20 5", "none", CINNABAR, 4, 'stroke-linecap="round"'); add("</g>")
    add("</g>")
    add('<g id="ovoo">')       # a cairn with blue silk
    path("M0 -20V-44M-1 -20L-9 -39M1 -20L9 -39", "none", "#5b4327", 1.8, 'stroke-linecap="round"')
    path("M0 -42C8 -45 11 -37 20 -40C14 -34 8 -35 0 -36ZM-8 -37C-15 -39 -17 -32 -24 -34C-19 -28 -13 -30 -7 -32Z", "#3f8fc0", INK, .9)
    for x, y, r in ((-13, -3, 6), (-4, -2, 6.5), (6, -2, 6), (14, -3, 5.5), (-8, -10, 6), (2, -10, 6.5), (10, -10, 5), (-3, -17, 5.5), (4, -18, 5)): add(f'<ellipse cx="{x}" cy="{y}" rx="{r}" ry="{r*.75:.1f}" fill="#b9a98a" stroke="{INK}" stroke-width="1.200"/>')
    add("</g>")
    add('<g id="sacred">'); path(d_smooth([(-62, 0), (-45, -17), (-32, -38), (-17, -62), (-3, -86), (8, -81), (18, -58), (33, -36), (46, -16), (62, 0)]), "url(#m0)", INK, 2.2)
    path(d_smooth([(-17, -62), (-3, -86), (8, -81), (18, -58), (9, -64), (3, -54), (-5, -66)], True), "#f7f1e1", INK, 1)
    path("M-8 -60C-16 -40 -25 -24 -36 -8M2 -52C0 -34 4 -20 -4 -4M14 -56C18 -36 28 -20 36 -7", "none", "#173f4d", 1.3, 'opacity=".55" stroke-linecap="round"')
    add('</g>')
    add('<g id="lake">'); add(f'<ellipse cx="0" cy="-9" rx="25" ry="10" fill="#4e92a8" stroke="{INK}" stroke-width="1.600"/>'); path("M-15 -11q4 -3 8 0t8 0M-4 -6q4 -3 8 0t8 0", "none", "#dcebe4", 1.3, 'stroke-linecap="round"'); path("M-24 -13C-25 -19 -27 -21 -28 -23M-21 -14C-21 -20 -22 -23 -22 -27M23 -13C24 -19 26 -21 28 -24", "none", "#4c6b35", 1.6, 'stroke-linecap="round"'); add("</g>")
    add('<g id="tower">'); path("M-5.500 3L-4.500 -9H4.500L5.500 3Z", "#cdb083", INK, 1.2); path("M-7 -9H7V-12.500H4V-10.500H2V-12.500H-2V-10.500H-4V-12.500H-7Z", "#cdb083", INK, 1.1); path("M-1.500 -2V-5H1.500V-2Z", INK); add("</g>")

def spiral(x, y, r, turn=1.6, start=0, sgn=1):
    return d_smooth([(x + r * (1 - t) ** .8 * math.cos(start + sgn * t * turn * 2 * math.pi), y + r * (1 - t) ** .8 * math.sin(start + sgn * t * turn * 2 * math.pi)) for t in np.linspace(0, .93, 16)])
def cloud(x, y, s, flip=1, op=.95):
    """An auspicious cloud: scalloped edge, curls within, a long tail."""
    blobs = [(-62, 4, 20), (-36, -9, 26), (-2, -20, 33), (34, -8, 27), (62, 4, 19)]
    base = unary_union([Point(a, b).buffer(r, 24) for a, b, r in blobs] + [box(-66, 4, 66, 23).buffer(1)])
    base = base.intersection(box(-200, -100, 200, 20))
    tail = Polygon([(60, 20), (95, 19), (128, 12), (150, 14), (120, 3), (88, 9), (62, 6)])
    g = affinity.translate(affinity.scale(unary_union([base, tail]), flip * s, s, origin=(0, 0)), x, y)
    add(f'<g opacity="{op}">'); path(d_geom(g.simplify(.3)), "#f6ecd2", "#1f5c7a", 2.2 * s, 'stroke-linejoin="round"')
    for a, b, r in blobs:
        path(spiral(x + flip * a * s, y + b * s, r * .66 * s, 1.4, math.pi * .9 if flip > 0 else .1, flip), "none", "#3c7f96", 1.9 * s, 'stroke-linecap="round" opacity=".75"')
    add("</g>"); return g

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
    ("Ködö'e Aral", "Ködö'e Aral", "ovoo", 1, 0, -6, "b"), ("Lake Baljuna", "Lake Baljuna", "lake", 1, -6, 0, "l"),
    ("Qalaqaljit Sands", "Qalaqaljit Sands 1203", "battle", 1, 0, 8, "l"), ("Dalan Nemürges", "Dalan Nemürges 1202", "battle", 1, 0, 26, "l"),
    ("Bu'ura Steppe", "Merkit raid (Bu'ura Steppe)", "battle", 1, 0, 6, "b"), ("Bayidaraq", "Bayidaraq", "battle", 1, 0, 0, "b"),
]
# people, lon, lat, size, angle, bend, tents, their number, side of the camp (below or above)
PEOPLES = [
    ("Naiman", 91.6, 46.75, 56, 12, -14, "ger", 4, 62), ("Kereyit", 104.9, 46.35, 56, -6, 14, "ger2", 4, 66), ("Merkit", 106.6, 51.05, 50, -8, 12, "ger3", 3, 56),
    ("Mongols", 113.0, 47.25, 58, -12, 12, "ger", 4, 66), ("Tatars", 114.0, 45.6, 54, -8, 14, "ger3", 4, 62), ("Onggirat", 118.7, 48.55, 38, -8, 10, "ger2", 2, 46),
    ("Jalayir", 115.2, 50.05, 38, -12, 8, "ger", 2, 46), ("Tayichi'ut", 111.9, 50.75, 40, -14, 10, "ger2", 2, 46), ("Uriangqai", 105.8, 48.7, 32, -4, 8, "ger2", 2, 42),
    ("Oyirat", 98.6, 50.1, 46, 0, 12, "tipi", 3, 54), ("Kirgisut", 93.6, 51.75, 42, 2, 12, "tipi", 3, 50), ("Tumat", 102.9, 52.0, 32, -2, 10, "tipi", 2, 44),
    ("Barqun", 110.5, 52.35, 32, -6, 10, "tipi", 2, 44), ("Önggüt", 111.3, 42.65, 38, -6, 10, "ger3", 2, 46),
]
STATES = [("The Jin Empire", 123.6, 44.35, 62, -13, -10, CINNABAR, 7), ("Western Xia", 103.2, 40.45, 58, 4, 12, "#1f6358", 8), ("Uighurs", 91.5, 42.55, 44, 4, 10, "#7a3b12", 5), ("Koryo", 125.5, 39.45, 30, -8, 0, "#5b4327", 2)]
WATERS = [("Selengge", 103.0, 49.75, 8, 24), ("Orqon", 103.35, 47.9, -72, 23), ("Tu'ula", 105.35, 47.55, 26, 23), ("Onan", 113.4, 49.75, -48, 24), ("Kelüren", 114.0, 48.0, -14, 24), ("Ergüne", 119.7, 50.95, -64, 24),
          ("Yellow River", 109.4, 40.15, 4, 27), ("Irtysh", 88.6, 47.5, 10, 24), ("Shira Mören", 120.4, 42.95, -8, 23), ("Liao", 122.7, 42.0, -60, 23), ("Nonni", 124.6, 47.3, -76, 24), ("Khalkha", 119.3, 47.75, 30, 21),
          ("Lake Baikal", 106.9, 52.4, -48, 28), ("Hulun Lake", 116.35, 48.85, -8, 23), ("Buir Lake", 116.2, 48.15, -8, 21), ("Bohai Sea", 119.7, 38.85, -8, 36)]
RANGES = [("Altai Mountains", 94.6, 45.7, 27, 31), ("Khangai Mountains", 98.6, 47.75, 14, 30), ("Khingan Range", 121.4, 48.1, -58, 29), ("Yin Mountains", 107.6, 41.55, -4, 25)]

add(f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {W} {H}" role="img" aria-labelledby="t"><title id="t">The Greatest of Khans: the steppe and the Jin Empire about 1200</title>')
add("<defs>")
for k, (a, b, c) in enumerate((("#1d5f86", "#4b9a94", "#d8bd82"), ("#2f7f6d", "#77ab78", "#dcc288"), ("#2a6f8b", "#5da583", "#dcc288"), ("#6d8c5a", "#a9ad6c", "#e0c78d"))):
    add(f'<linearGradient id="m{k}" x1="0" y1="0" x2="0" y2="1"><stop offset="0" stop-color="{a}"/><stop offset=".5" stop-color="{b}"/><stop offset=".86" stop-color="{c}"/><stop offset="1" stop-color="{c}" stop-opacity="0"/></linearGradient>')
add('<linearGradient id="sea" x1="0" y1="0" x2="1" y2="1"><stop offset="0" stop-color="#5f9fa8"/><stop offset="1" stop-color="#1f5c7a"/></linearGradient>')
add('<radialGradient id="vig" cx=".5" cy=".5" r=".72"><stop offset=".62" stop-color="#6b3f16" stop-opacity="0"/><stop offset="1" stop-color="#6b3f16" stop-opacity=".42"/></radialGradient>')
add('<pattern id="scales" width="44" height="22" patternUnits="userSpaceOnUse"><g fill="none" stroke="#e6efe2" stroke-width="1.300">' +
    "".join(f'<path d="M{x-r} {y}A{r} {r} 0 0 1 {x+r} {y}"/>' for x, y in ((22, 22),) for r in (21, 14, 7)) + "".join(f'<path d="M{x-r} {y}A{r} {r} 0 0 1 {x+r} {y}"/>' for x, y in ((0, 11), (44, 11)) for r in (7,)) + "</g></pattern>")
add('<pattern id="silk" width="6" height="6" patternUnits="userSpaceOnUse"><path d="M0 1.500H6M0 4.500H6" stroke="#7a5423" stroke-width=".5" opacity=".16"/><path d="M1.500 0V6M4.500 0V6" stroke="#fff6dc" stroke-width=".5" opacity=".3"/></pattern>')
add(f'<clipPath id="window"><rect x="{B}" y="{B}" width="{W-2*B}" height="{H-2*B}"/></clipPath>')
symbols(); mountain_symbols()
add("@GLYPHS@"); add("</defs>")
add('<g clip-path="url(#window)">')
add(f'<g id="ground"><rect x="{B}" y="{B}" width="{W-2*B}" height="{H-2*B}" fill="#c3bd80"/>')
cg = contourpy.contour_generator(gx, gy, dry, fill_type="OuterOffset")
levels = np.linspace(.1, .95, 9)
c0, c1 = np.array([0xc3, 0xbd, 0x80]), np.array([0xe6, 0xbf, 0x80])
for i, lv in enumerate(levels):
    c = c0 + (c1 - c0) * (i + 1) / len(levels)
    ps, os_ = cg.filled(lv, 1e9)
    g = unary_union([Polygon(p[o[0]:o[1]]).buffer(0) for p, o in zip(ps, os_)]).simplify(4)
    if not g.is_empty: path(d_geom(g, True), "#%02x%02x%02x" % tuple(int(v) for v in c))
add("</g>")

add('<g id="realms">')
inner, xia = M.LINES["inner"], M.LINES["xia"]
jin = M.LINES["jin_ne"][:4] + inner + xia[8:18] + [[102, 34], [123.4, 34], [123.6, 39.5], [124.4, 40.05], [127.6, 39.8], [140, 39.8]]
for name, ring, col in (("jin", jin, CINNABAR), ("western-xia", xia, "#1f6358")):
    g = Polygon(pts(ring)).buffer(0).intersection(WINDOW.buffer(30))
    path(d_geom(g), col, extra=f'id="realm-{name}" opacity=".10"')
    for w, op in ((34, .10), (18, .12)): path(d_geom(g.difference(g.buffer(-w))), col, extra=f'opacity="{op}" fill-rule="evenodd"')
b = L["xia"]; path(d_smooth(list(b.coords) + [b.coords[0]]), "none", "#1f6358", 3, 'stroke-dasharray="1 9" stroke-linecap="round"')
add("</g>")

add('<g id="water" stroke-linejoin="round" stroke-linecap="round">')
for w, extra in ((26, .22), (15, .3), (7, .45)): path(d_geom(sea.buffer(w).simplify(1.5)), "#4e92a8", extra=f'opacity="{extra}"')
path(d_geom(sea), "url(#sea)", INK, 2.4); path(d_geom(sea.buffer(-9).simplify(1)), "url(#scales)", extra='opacity=".5"')
for w, k in rivers: path(d_smooth(k.coords), "none", "#1b4a60", w + 1.8)
for w, k in rivers: path(d_smooth(k.coords), "none", "#5fa3b3", w - .4)
for g in lakes:
    path(d_geom(g), "url(#sea)", "#1b4a60", 2)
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
card = (B + 34, H - B - 486, 690, 452)        # title and key
taken.append(box(card[0] - 14, card[1] - 20, card[0] + card[2] + 14, card[1] + card[3] + 20)); 
compass = (W - B - 185, H - B - 175)
add('<g id="walls" stroke-linejoin="round" stroke-linecap="round">')
for k in ("north", "outer"):
    d = d_smooth(L[k].coords); path(d, "none", INK, 6.5, 'opacity=".75"'); path(d, "none", "#c9a26a", 4); path(d, "none", INK, 5, 'stroke-dasharray="1 15" stroke-linecap="butt" opacity=".7"'); taken.append(L[k].buffer(7))
d = d_smooth(L["inner"].coords); wall = L["inner"]
path(d, "none", INK, 13); path(d, "none", "#cdb083", 9.500); path(d, "none", INK, 9.500, 'stroke-dasharray="1.300 9" stroke-linecap="butt" opacity=".5"'); path(d, "none", "#a5301f", 1.8)
for t in np.arange(8, wall.length, 74): q = wall.interpolate(t); use("tower", q.x, q.y + 3, 1.35)
taken.append(wall.buffer(16)); add("</g>")

add('<g id="places">')
SIZE = {"capital": (54, 72), "city": (28, 38), "pass": (39, 40), "battle": (21, 37), "ovoo": (22, 45), "sacred": (62, 87), "standard": (20, 81), "lake": (28, 27)}
for name, src, sym, s, dx, dy, side in PLACES:
    lo, la = (float(P[src]["lon"]), float(P[src]["lat"])) if isinstance(src, str) and src in P else (src if not isinstance(src, str) else next((float(p["lon"]), float(p["lat"])) for p in M.PLACES if p["name"].startswith(src)))
    tx, ty = to_map(lo, la); x, y = tx + dx, ty + dy + 8
    slug = re.sub(r"[^a-z0-9]+", "-", unicodedata.normalize("NFD", name).encode("ascii", "ignore").decode().lower())
    add(f'<g id="place-{slug}" data-kind="{sym}" data-lon="{lo}" data-lat="{la}" data-x="{n(tx)}" data-y="{n(ty)}">')
    if math.hypot(dx, dy) > 12: path(f"M{n(tx)} {n(ty)}L{n(x)} {n(y-8)}", "none", INK, 1.8, 'stroke-dasharray="3 3"'); add(f'<circle cx="{n(tx)}" cy="{n(ty)}" r="4" fill="{CINNABAR}" stroke="{SILK}" stroke-width="1.500"/>')
    use(sym, x, y, s)
    hw, hh = SIZE[sym]; hw *= s; hh *= s
    big = sym == "capital"; fs = 40 if big else 29 if sym in ("city", "pass") else 32 if sym == "sacred" else 28
    col = CINNABAR if sym in ("battle", "capital", "standard") else INK
    lx, ly, an = {"b": (x, y + fs * .86, "middle"), "t": (x, y - hh - 9, "middle"), "l": (x - hw - 7, y - hh * .5 + fs * .25, "end"), "r": (x + hw + 7, y - hh * .5 + fs * .25, "start")}[side]
    note(name, letters(name, lx, ly, CAPS if big or sym in ("sacred", "standard") else ROMAN, fs, col, an), 3)
    g = box(x - hw, y - hh, x + hw, y + 3); note("icon " + name, g, 3); add("</g>")
add("</g>")
add('<g id="states">')
for name, lo, la, fs, rot, bend, col, tr in STATES: note(name, letters(name, *map(float, to_map(lo, la)), CAPS, fs, col, rot=rot, bend=bend, track=tr, hw=.13), 2)
add('</g><g id="peoples">')
for name, lo, la, fs, rot, bend, sym, k, dy in PEOPLES:
    x, y = map(float, to_map(lo, la))
    note(name, letters(name, x, y, CAPS, fs, "#3b2413" if sym != "tipi" else "#234a36", rot=rot, bend=bend, track=fs * .09, hw=.16), 2)
    s = 1.15 if k > 2 else 1; step = 46 * s
    for i in range(k):
        cx, cy = x + (i - (k - 1) / 2) * step, y + dy + (0 if i % 2 else 9) + math.sin(math.radians(rot)) * (i - (k - 1) / 2) * step
        use(sym, cx, cy, s * (1 if i % 2 else .88)); note("icon " + name, box(cx - 21 * s, cy - 35 * s, cx + 21 * s, cy + 2), 3)
add('</g><g id="names">')
for name, lo, la, rot, fs in WATERS: note(name, letters(name, *map(float, to_map(lo, la)), ITALIC, fs, "#f3ecd6" if name in ("Bohai Sea",) else "#17506b", rot=rot, halo="#2f6f88" if name == "Bohai Sea" else SILK), 1)
for name, lo, la, rot, fs in RANGES: note(name, letters(name, *map(float, to_map(lo, la)), ITALIC, fs, "#5b3a1a", rot=rot, track=2), 2)
note("Gobi", letters("G O B I", *map(float, to_map(105.4, 43.5)), CAPS, 70, "#8a5420", rot=2, track=14, op=.85), 4)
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
cand = [(relief[i, j] + R(-60, 60), gx[i, j], gy[i, j]) for i in range(8, gx.shape[0] - 6, 3) for j in range(8, gx.shape[1] - 6, 3) if relief[i, j] > 540]
for r, x, y in sorted(cand, reverse=True):
    e = grid(elev, x, y); w = 46 + min(max(r - 520, 0), 1400) / 1400 * 84; w *= R(.88, 1.12); h = w * R(.68, .84)
    if r < 760 and random.random() < .5: continue
    q = np.array(placed or [(-9e9, 0, 0, 0)])
    if np.any((abs(x - q[:, 0]) < (w + q[:, 2]) * .46) & (abs(y - q[:, 1]) < (h + q[:, 3]) * .40)): continue
    body = Polygon([(x - w * .55, y + 2), (x - w * .2, y - h), (x + w * .2, y - h), (x + w * .55, y + 2)])
    if free.intersects(body) or wet.intersects(body) or river.intersects(box(x - w * .3, y - h * .5, x + w * .3, y)): continue
    placed.append((x, y, w, h)); tone = 0 if e > 2300 else random.choice((0, 2)) if e > 1700 else random.choice((1, 2)) if grid(dry, x, y) < .55 else 3
    scenery.append((y, lambda k=f"p{tone}{int(e > 2900 and tone == 0)}{int(w > 70)}{random.randrange(PEAKS)}", x=x, y=y, sx=w / (100 if w > 70 else 55), sy=h / (76 if w > 70 else 41.8): add(f'<use href="#{k}" transform="translate({n(x)} {n(y)}) scale({sx:.2f} {sy:.2f})"/>')))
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
    t = random.choice("001")
    for _ in range(random.choice((2, 3, 3, 4))): a, b = x + R(-15, 15), y + R(-7, 5); scenery.append((b, lambda q=(a, b, R(.85, 1.25), t): pine(*q)))
scatter(5200, 46, wooded, (24, 34), grove)
scatter(2600, 74, lambda x, y: grid(dry, x, y) < .42 and not wooded(x, y), (13, 14), lambda x, y: scenery.append((y, lambda: use("grass", x, y, 1.2))))
scatter(2200, 84, lambda x, y: grid(dry, x, y) > .62, (36, 16), lambda x, y: scenery.append((y, lambda: use("dune", x, y, 1.1))))
on(main); add('<g id="scenery">')
for _, f in sorted(scenery, key=lambda s: s[0]): f()
add("</g>"); out.extend(horses); out.extend(names)
print("mountains", len(placed), "scenery", len(scenery))

add('<g id="clouds">')
for x, y, s, f in ((B + 60, B + 215, 1.15, 1), (B + 1180, B + 28, 1.0, 1), (W - B - 70, B + 60, 1.35, -1), (W - B - 330, B + 40, .9, 1), (W - B - 40, B + 330, 1.0, -1), (B + 40, B + 1150, 1.1, 1)):
    g = cloud(x, y, s, f); hid = [k for k, q in labels if q.intersects(g)]
    if hid: print("a cloud hides", hid)
add("</g>")
add(f'<rect x="{B}" y="{B}" width="{W-2*B}" height="{H-2*B}" fill="url(#silk)"/><rect x="{B}" y="{B}" width="{W-2*B}" height="{H-2*B}" fill="url(#vig)"/>')

# ---------------------------------------------------------------- compass
cx, cy = compass; add(f'<g id="compass" stroke-linejoin="round"><circle cx="{cx}" cy="{cy}" r="96" fill="{SILK}" stroke="{INK}" stroke-width="2.500"/><circle cx="{cx}" cy="{cy}" r="88" fill="none" stroke="{GOLD}" stroke-width="5"/><circle cx="{cx}" cy="{cy}" r="52" fill="none" stroke="{INK}" stroke-width="1.200"/>')
for i in range(16):
    a = i * math.pi / 8; r = 84 if i % 4 == 0 else 66 if i % 2 == 0 else 52
    if i % 2: path(d_line([(cx + 52 * math.sin(a), cy - 52 * math.cos(a)), (cx + 62 * math.sin(a), cy - 62 * math.cos(a))]), "none", INK, 1.6); continue
    for sg, col in ((1, CINNABAR if i % 4 == 0 else AZURE), (-1, "#f8f0dc")):
        b = a + sg * math.pi / 8 * (1 if i % 4 == 0 else .8); path(d_line([(cx, cy), (cx + r * math.sin(a), cy - r * math.cos(a)), (cx + 21 * math.sin(b), cy - 21 * math.cos(b))], True), col, INK, 1.2)
north = math.atan2(*(np.array(to_map(*[v for v in (lonlat(cx, cy)[0], lonlat(cx, cy)[1] + 1)])) - np.array([cx, cy])) * np.array([1, -1]))
add("</g>")
c = out.index(next(o for o in out if o.startswith('<g id="compass"'))); out[c] = out[c].replace('<g id="compass"', f'<g id="compass" transform="rotate({math.degrees(north):.1f} {cx} {cy})"')
letters("N", cx + 112 * math.sin(north), cy - 112 * math.cos(north) + 11, CAPS, 34, "#f3ecd6", halo="#1f5c7a")

# ---------------------------------------------------------------- title and key
x, y, w, h = card; add('<g id="key">')
path(f"M{x} {y}H{x+w}V{y+h}H{x}Z", "#f1e2bb", INK, 2.6); add(f'<rect x="{x+9}" y="{y+9}" width="{w-18}" height="{h-18}" fill="none" stroke="{CINNABAR}" stroke-width="3"/>')
for yy in (y, y + h):                      # the rollers of a scroll
    add(f'<rect x="{x-18}" y="{yy-11}" width="{w+36}" height="22" rx="9" fill="{CINNABAR}" stroke="{INK}" stroke-width="2.400"/>'); path(f"M{x-8} {yy-4}H{x+w+8}", "none", "#e58a6a", 2.5, 'stroke-linecap="round" opacity=".8"')
    for xx in (x - 24, x + w + 24): add(f'<rect x="{xx-9}" y="{yy-15}" width="18" height="30" rx="6" fill="{GOLD}" stroke="{INK}" stroke-width="2.200"/>')
letters("The Greatest of Khans", x + w / 2, y + 78, CAPS, 59, CINNABAR, halo=None); letters("The steppe and the Jin Empire about the year 1200", x + w / 2, y + 117, ITALIC, 26, INK, halo=None)
path(f"M{x+60} {y+136}H{x+w-60}", "none", GOLD, 3)
KEY = [("capital", .62, "Capital"), ("city", 1, "Walled town"), ("pass", .9, "Mountain pass"), ("battle", 1, "Battle or raid"), ("ger", 1, "Steppe people"), ("tipi", 1, "Forest people"), ("lake", 1, "Storied lake"), ("ovoo", .85, "Gathering place"), ("tower", 1.7, "Border wall")]
for i, (k, s, t) in enumerate(KEY):
    kx, ky = x + 68 + (i % 3) * 214, y + 194 + (i // 3) * 68
    if k == "tower": path(f"M{kx-26} {ky-3}H{kx+30}", "none", INK, 13); path(f"M{kx-26} {ky-3}H{kx+30}", "none", "#cdb083", 9.5); path(f"M{kx-26} {ky-3}H{kx+30}", "none", CINNABAR, 1.8)
    use(k, kx, ky, s); letters(t, kx + 40, ky - 6, ROMAN, 21, INK, "start", halo=None)
kx, ky = x + 60, y + h - 40
for i in range(5): add(f'<rect x="{kx+i*100}" y="{ky}" width="100" height="9" fill="{(INK, "#f8f0dc")[i % 2]}" stroke="{INK}" stroke-width="1.600"/>')
letters("0", kx, ky - 8, ROMAN, 22, INK, halo=None); letters("500 km", kx + 500, ky - 8, ROMAN, 22, INK, halo=None)
add("</g></g>")

# ---------------------------------------------------------------- frame: the Mongolian hammer pattern
add('<g id="frame">'); path(f"M0 0H{W}V{H}H0ZM{B} {B}V{H-B}H{W-B}V{B}Z", "#173f52", extra='fill-rule="evenodd"')
for a, sw, col in ((5, 5, GOLD), (17, 1.8, GOLD), (B - 15, 1.8, GOLD), (B - 4, 7, GOLD), (B, 2, INK)): add(f'<rect x="{a}" y="{a}" width="{W-2*a}" height="{H-2*a}" fill="none" stroke="{col}" stroke-width="{sw}"/>')
def key_band(L, y0):
    """Interlocking keys along a side of length L."""
    k = round(L / 78); g = L / k / 6; y = [y0 + i * 12 for i in range(5)]; d = ""
    for i in range(k):                     # a hook from above, and the same hook turned round from below
        x = lambda q: n((i * 6 + q) * g)
        d += f"M{x(0)} {y[4]}H{x(1)}V{y[0]}H{x(5)}V{y[3]}H{x(3)}V{y[1]}M{x(1)} {y[4]}H{x(6)}"
    return d
for L_, tr in ((W - 2 * B, f"translate({B} 0)"), (W - 2 * B, f"translate({W-B} {H}) rotate(180)"), (H - 2 * B, f"translate({W} {B}) rotate(90)"), (H - 2 * B, f"translate(0 {H-B}) rotate(-90)")):
    add(f'<g transform="{tr}">'); path(key_band(L_, 29), "none", GOLD, 4.6, 'stroke-linejoin="miter"'); add("</g>")
for cx, cy in ((B / 2, B / 2), (W - B / 2, B / 2), (B / 2, H - B / 2), (W - B / 2, H - B / 2)):   # endless knots
    a = B / 2 - 6; add(f'<g transform="translate({n(cx)} {n(cy)})"><rect x="{-a}" y="{-a}" width="{2*a}" height="{2*a}" fill="{CINNABAR}" stroke="{GOLD}" stroke-width="3.500"/><g transform="rotate(45) scale(.92)" stroke-linejoin="round">')
    knot = "M-10 -26V26M10 -26V26M-26 -10H26M-26 10H26M-10 -26H10M-10 26H10M-26 -10V10M26 -10V10"
    path(knot, "none", INK, 9, 'stroke-linecap="square"'); path(knot, "none", GOLD, 5.2, 'stroke-linecap="square"'); add("</g></g>")
add("</g></svg>")
svg = "\n".join(out).replace("@GLYPHS@", "".join(f'<path id="{i}" d="{d}"/>' for i, d in GLYPHS.values()))
with open(os.path.join(M.HERE, "illustrated-map.svg"), "w") as f: f.write(svg)
print("illustrated-map.svg", len(svg) // 1024, "KB", W, "x", H)
