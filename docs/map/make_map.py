"""Draw the maps in this folder.

    python -m venv build/map-env
    build/map-env/bin/pip install -r docs/map/requirements.txt
    build/map-env/bin/python docs/map/make_map.py [folder for downloaded data]

Open data is downloaded once: Natural Earth (rivers, lakes, coast), the Terrain Tiles
on AWS (elevation) and the EB Garamond font. See README.md for the sources of the history.
"""
import concurrent.futures as cf, csv, io, json, math, os, sys, tarfile, urllib.request
import numpy as np
from PIL import Image
from pyproj import Transformer
from scipy.ndimage import gaussian_filter, map_coordinates
from shapely.geometry import LineString, Polygon, box, shape
from skimage.graph import route_through_array
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib import font_manager as fm, patheffects as pe
from matplotlib.collections import PolyCollection
from matplotlib.colors import LightSource

HERE = os.path.dirname(os.path.abspath(__file__))
DATA = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, "../../build/map-data")
os.makedirs(os.path.join(DATA, "tiles"), exist_ok=True)
NE = "https://raw.githubusercontent.com/nvkelso/natural-earth-vector/master/geojson/"
FONT = "https://registry.npmjs.org/@expo-google-fonts/eb-garamond/-/eb-garamond-0.4.3.tgz"

def fetch(url, name):
    path = os.path.join(DATA, name)
    if not os.path.exists(path):
        data = urllib.request.urlopen(url, timeout=90).read()
        with open(f"{path}.{os.getpid()}", "wb") as f: f.write(data)
        os.replace(f.name, path)          # several maps may be drawn at the same time
    return path

def layer(name):
    with open(fetch(NE + name + ".geojson", name + ".json")) as f: feats = json.load(f)["features"]
    region = box(78, 32, 136, 58)
    out = []
    for f in feats:
        if f["geometry"]:
            g = shape(f["geometry"])
            if g.intersects(region): out.append((f["properties"], g.buffer(0).intersection(region) if "Poly" in g.geom_type else g.intersection(region)))
    return out

def dem(w, s, e, n, z):
    """Elevation mosaic and a sampler for longitude and latitude."""
    N = 2 ** z
    px = lambda lon, lat: ((np.asarray(lon) + 180) / 360 * N, (1 - np.arcsinh(np.tan(np.radians(lat))) / np.pi) / 2 * N)
    (x0, y0), (x1, y1) = [tuple(int(v) for v in px(*p)) for p in ((w, n), (e, s))]
    a = np.zeros(((y1 - y0 + 1) * 256, (x1 - x0 + 1) * 256), np.float32)
    def one(xy):
        x, y = xy
        p = fetch(f"https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png", f"tiles/{z}_{x}_{y}.png")
        t = np.asarray(Image.open(p).convert("RGB")).astype(np.float32)
        a[(y - y0) * 256:(y - y0 + 1) * 256, (x - x0) * 256:(x - x0 + 1) * 256] = t[..., 0] * 256 + t[..., 1] + t[..., 2] / 256 - 32768
    with cf.ThreadPoolExecutor(12) as ex: list(ex.map(one, [(x, y) for x in range(x0, x1 + 1) for y in range(y0, y1 + 1)]))
    pix = lambda lon, lat: ((px(lon, lat)[1] - y0) * 256, (px(lon, lat)[0] - x0) * 256)
    def back(r, c):
        X, Y = (np.asarray(c) + .5) / 256 + x0, (np.asarray(r) + .5) / 256 + y0
        return X / N * 360 - 180, np.degrees(np.arctan(np.sinh(np.pi * (1 - 2 * Y / N))))
    return a, pix, back

def trace(model, points):
    """Follow the valley floor between points on a river that the open data leaves out."""
    a, pix, back = model
    out = []
    for p, q in zip(points, points[1:]):
        (r0, c0), (r1, c1) = [tuple(int(v) for v in pix(*k)) for k in (p, q)]
        m = 25; R, C = min(r0, r1) - m, min(c0, c1) - m
        w = a[R:max(r0, r1) + m, C:max(c0, c1) + m]
        t = gaussian_filter(w, 12)
        path, _ = route_through_array(1 + np.exp(np.clip((w - t) / 18, -4, 5)), (r0 - R, c0 - C), (r1 - R, c1 - C), geometric=True)
        path = np.array(path)
        out += list(zip(*back(path[::2, 0] + R, path[::2, 1] + C)))
    return LineString(out)

# ---- fonts
tgz = fetch(FONT, "font.tgz")
with tarfile.open(tgz) as t:
    for m in t.getmembers():
        if m.name.endswith(".ttf"):
            p = os.path.join(DATA, os.path.basename(m.name))
            if not os.path.exists(p):
                with open(p, "wb") as f: f.write(t.extractfile(m).read())
face = lambda k: fm.FontProperties(fname=os.path.join(DATA, f"EBGaramond_{k}.ttf"))
REG, ITA, BOLD = face("500Medium"), face("500Medium_Italic"), face("700Bold")

LAND, RIVERS, LAKES = layer("ne_10m_land"), layer("ne_10m_rivers_lake_centerlines"), layer("ne_10m_lakes")
LINES = json.load(open(os.path.join(HERE, "lines.json")))
PLACES = list(csv.DictReader(open(os.path.join(HERE, "places.csv"))))
PEOPLES = list(csv.DictReader(open(os.path.join(HERE, "peoples.csv"))))
MAIN = dem(80, 34, 133, 57, 7)
TUUL = trace(MAIN, [(107.75, 48.35), (107.45, 47.85), (106.9, 47.9), (106.3, 47.5), (105.2, 47.87), (104.8, 48.93)])
KHALKHA = trace(MAIN, [(119.75, 47.1), (118.65, 47.63), (117.9, 47.88)])
ORSHUUN = trace(MAIN, [(117.72, 48.0), (117.75, 48.7), (117.5, 48.92)])
INK, BLUE, RED = "#2b2118", "#4d7d94", "#8e2f22"

def draw(out, model, bounds, lon0, size, key, title, sub, rivers, extras, peoples, s=1.0, bar=500, step=5):
    aea = f"+proj=aea +lat_1=42 +lat_2=50 +lat_0=45 +lon_0={lon0} +datum=WGS84 +units=km"
    fwd = Transformer.from_crs("EPSG:4326", aea, always_xy=True).transform
    inv = Transformer.from_crs(aea, "EPSG:4326", always_xy=True).transform
    x0, y0, x1, y1 = bounds
    W, H = size
    X, Y = np.meshgrid(np.linspace(x0, x1, W), np.linspace(y1, y0, H))
    lon, lat = inv(X, Y)
    a, pix, _ = model
    r, c = pix(lon, lat)
    z = map_coordinates(a, [r, c], order=1, mode="nearest")
    stops = [(-50, "#c9cfa6"), (150, "#d3d3aa"), (600, "#e2d9ae"), (1100, "#e9d8a6"), (1600, "#dcc08a"), (2200, "#c6a072"), (3000, "#b08a68"), (4200, "#efe8df")]
    rgb = np.stack([np.interp(z, [k for k, _ in stops], [int(v[i:i + 2], 16) / 255 for _, v in stops]) for i in (1, 3, 5)], -1)
    km = (x1 - x0) / W
    shade = LightSource(315, 45).hillshade(gaussian_filter(z, .7), vert_exag=6 if km > .5 else 3, dx=km * 1000, dy=km * 1000)
    rgb = np.clip(rgb * (.52 + .62 * shade[..., None]) + .02, 0, 1)
    fig = plt.figure(figsize=(W / 300, H / 300), dpi=300)
    ax = fig.add_axes([0, 0, 1, 1]); ax.set_xlim(x0, x1); ax.set_ylim(y0, y1); ax.axis("off")
    ax.imshow(rgb, extent=(x0, x1, y0, y1), interpolation="bilinear")
    halo = lambda w=2.2, c="#f6eed8": [pe.withStroke(linewidth=w * s, foreground=c, alpha=.85)]
    P = lambda pts: np.column_stack(fwd(*np.array(pts)[:, :2].T))
    polys = lambda g: [k for k in getattr(g, "geoms", [g]) if k.geom_type == "Polygon"]
    lines = lambda g: [k for k in getattr(g, "geoms", [g]) if k.geom_type == "LineString"]
    def text(t, lo, la, fp, fs, color=INK, rot=0, ha="center", va="center", hw=2.2, dx=0, dy=0, **k):
        x, y = fwd(lo, la)
        ax.annotate(t, (x, y), xytext=(dx * .5 * s, dy * .5 * s), textcoords="offset points", fontproperties=fp, fontsize=fs * .5 * s, color=color, rotation=rot, ha=ha, va=va, path_effects=halo(hw), zorder=9, **k)
    # sea
    dense = lambda b: box(*b).segmentize(.25)
    sea = dense((105, 32, 136, 46))
    for _, g in LAND: sea = sea.difference(g)
    # the Yellow River delta grew after 1855; the older shore is approximate
    sea = sea.union(Polygon([(118.0, 38.2), (118.25, 37.95), (118.5, 37.65), (118.85, 37.3), (119.6, 37.2), (119.6, 38.5), (118.0, 38.5)]))
    ax.add_collection(PolyCollection([P(q.exterior.coords) for q in polys(sea) if q.area > .002], facecolor="#a9c5c9", edgecolor=BLUE, linewidth=.6 * s, zorder=2))
    # states: soft tints, because the borders are approximate
    wall = LINES["inner"]
    xia = LINES["xia"]
    jin = [q for q in LINES["jin_ne"][:4]] + wall + xia[8:15] + [[107.6, 34], [123.4, 34], [123.6, 39.5], [124.4, 40.05], [127.6, 39.8], [140, 39.8]]
    for ring, col in ((jin, "#b5463a"), (xia, "#2f8074")):
        ax.add_collection(PolyCollection([P(ring)], facecolor=col, alpha=.13, edgecolor="none", zorder=1.5))
    for ring in (xia + xia[:1], jin[:5], [[123.6, 39.5], [124.4, 40.05], [127.6, 39.8], [130, 39.8]]):
        b = P(ring); ax.plot(b[:, 0], b[:, 1], color=INK, lw=1.0 * s, ls=(0, (1, 3)), alpha=.7, zorder=1.6)
    # water
    for p, g in RIVERS:
        if p["featurecla"] not in ("River", "Lake Centerline"): continue
        w = {1: 1.5, 2: 1.4, 3: 1.4, 4: 1.2, 6: 1.1}.get(int(p["scalerank"]), .85)
        if p["name"] == "Huang":  # drop the course cut after 1855, keep the old Qing River bed east of Dongping
            g = g.difference(box(113.6, 34, 116.2, 37)).difference(box(118.55, 37, 120, 39))
        for q in lines(g):
            k = P(q.coords); ax.plot(k[:, 0], k[:, 1], color=BLUE, lw=w * s, zorder=3, solid_capstyle="round")
    for g in (TUUL, KHALKHA, ORSHUUN):
        k = P(g.coords); k = np.column_stack([gaussian_filter(k[:, i], 1.2, mode="nearest") for i in (0, 1)])
        ax.plot(k[:, 0], k[:, 1], color=BLUE, lw=.9 * s, zorder=3)
    for p, g in LAKES:
        if p["featurecla"] == "Reservoir" or p["name"] in ("Songhua Hu", "Ulansuhai Nur"): continue  # modern
        ax.add_collection(PolyCollection([P(q.exterior.coords) for q in polys(g)], facecolor="#a9c5c9", edgecolor=BLUE, linewidth=.6 * s, zorder=4))
    # walls
    for k, lw, al in (("north", 1.3, .6), ("outer", 1.3, .6), ("inner", 2.2, .95)):
        b = P(LINES[k]); ax.plot(b[:, 0], b[:, 1], color=RED, lw=lw * s, alpha=al, zorder=5)
        ax.plot(b[:, 0], b[:, 1], color=RED, lw=lw * 2.6 * s, alpha=al, ls=(0, (.35, 1.6)), zorder=5)
    # graticule on the frame
    for lo in np.arange(80, 136, step):
        xs, ys = fwd(np.full(200, lo), np.linspace(33, 58, 200)); ax.plot(xs, ys, color=INK, lw=.3, alpha=.22, zorder=2.5)
    for la in np.arange(34, 58, step):
        xs, ys = fwd(np.linspace(78, 136, 300), np.full(300, la)); ax.plot(xs, ys, color=INK, lw=.3, alpha=.22, zorder=2.5)
    # names
    for n, lo, la, rot, fs in rivers: text(n, lo, la, ITA, fs, "#2f5f77", rot, hw=1.6)
    for n, lo, la, rot, fs, col in extras: text(n, lo, la, ITA, fs, col, rot, hw=1.5)
    colors = {"steppe": "#3a2a12", "forest": "#2e4a2b", "frontier": "#7a4a14", "state": RED}
    if peoples:
        for p in PEOPLES:
            t = p["name"]; t = "\u2009".join(t) if float(p["size"]) < 40 else "\u2002".join(t)
            text(t, float(p["lon"]), float(p["lat"]), BOLD, float(p["size"]), "#1f6358" if "XIA" in p["name"] else colors[p["side"]], float(p["rot"]), hw=2.6, alpha=.92)
    marks = {"capital": ("*", 150, RED), "city": ("s", 26, INK), "pass": ("^", 46, INK), "battle": ("X", 50, RED), "sacred": ("^", 80, "#2e4a2b"), "site": ("o", 22, INK)}
    for p in PLACES:
        if p["map"] not in (key, "both"): continue
        lo, la = float(p["lon"]), float(p["lat"]); x, y = fwd(lo, la)
        m, ms, col = marks[p["kind"]]
        ax.scatter([x], [y], marker=m, s=ms * s * s * .62, facecolor=col if p["certain"] == "yes" else "#f6eed8", edgecolor=col if p["certain"] != "yes" else "#f6eed8", linewidth=.8 * s, zorder=8)
        name = p["name"] + ("?" if p["certain"] == "disputed" else "")
        text(name, lo, la, BOLD if p["kind"] == "capital" else REG, 21 if p["kind"] == "capital" else 16.5, RED if p["kind"] in ("capital", "battle") else INK, ha=p["ha"], dx=float(p["dx"]), dy=float(p["dy"]))
    # frame, title, key
    fw, fh = x1 - x0, y1 - y0
    for d, lw in ((.004, 3), (.0075, .8)):
        ax.add_patch(plt.Rectangle((x0 + d * fw, y0 + d * fw), fw - 2 * d * fw, fh - 2 * d * fw, fill=False, ec=INK, lw=lw, zorder=12))
    bx, by, bw, bh = x0 + .018 * fw, y0 + .018 * fw, .25 * fw, .225 * fh
    ax.add_patch(plt.Rectangle((bx, by), bw, bh, fc="#f6eed8", ec=INK, lw=1.2, alpha=.95, zorder=10))
    T = lambda fx, fy, t, fp, fs, col=INK: ax.text(bx + fx * bw, by + fy * bh, t, fontproperties=fp, fontsize=fs * .5 * s, color=col, va="center", zorder=11)
    T(.04, .89, title, BOLD, 27); T(.04, .775, sub, ITA, 16)
    items = [("capital", "Capital"), ("city", "Town"), ("pass", "Pass"), ("battle", "Battle or raid"), ("site", "Other place")] + ([("sacred", "Sacred mountain")] if key == "main" else [])
    for i, (k, n) in enumerate(items):
        fx, fy = (.05, .36, .69)[i % 3], .655 - .115 * (i // 3)
        ax.scatter([bx + fx * bw], [by + fy * bh], marker=marks[k][0], s=marks[k][1] * .5 * s * s, color=marks[k][2], zorder=11); T(fx + .025, fy, n, REG, 14.5)
    ax.plot([bx + .04 * bw, bx + .10 * bw], [by + .415 * bh] * 2, color=RED, lw=2.2 * s, zorder=11); T(.12, .415, "Border wall and trench (thin: older or outer lines)", REG, 14.5)
    T(.04, .30, "Hollow marks and dotted borders are approximate.", ITA, 14.5)
    L = bar; sx, sy = bx + .04 * bw, by + .13 * bh
    for i in range(2): ax.add_patch(plt.Rectangle((sx + i * L / 2, sy), L / 2, .035 * bh, fc=INK if i == 0 else "#f6eed8", ec=INK, lw=.8, zorder=11))
    ax.text(sx + L + .015 * bw, sy + .017 * bh, f"{bar} km", fontproperties=REG, fontsize=8 * s, va="center", zorder=11, color=INK)
    fig.savefig(os.path.join(HERE, out), dpi=300, pil_kwargs={"quality": 93}); plt.close(fig)
    print(out, size, "km per pixel %.2f" % km)

G = "#6b4e2a"
if __name__ == "__main__":
    draw("steppe-and-jin.jpg", MAIN, (-1450, -900, 1680, 905), 107, (4500, 2595), "main", "The Steppe and the Jin Empire", "About 1200, with battles down to 1211",
         [("Selengge", 103.0, 49.55, 8, 15), ("Orqon", 103.55, 47.75, 70, 15), ("Tu'ula", 105.75, 47.75, 35, 15), ("Onan", 112.2, 48.95, 28, 15), ("Kelüren", 113.0, 47.95, 14, 15), ("Ergüne", 119.6, 50.75, 60, 15), ("Shilka", 117.6, 52.1, 25, 15), ("Yellow River", 109.6, 40.2, 0, 15), ("Yellow River", 110.05, 38.0, 80, 15), ("Irtysh", 88.75, 47.65, -14, 15), ("Shira Mören", 121.6, 43.75, 8, 14), ("Liao", 122.75, 42.1, 60, 14), ("Nonni", 124.35, 47.2, 80, 15), ("Sungari", 126.7, 43.95, -52, 14), ("Khalkha", 119.05, 47.72, -32, 13), ("Qing River", 117.0, 37.25, 42, 14)],
         [("Lake Baikal", 107.9, 53.35, 50, 18, "#2f5f77"), ("Lake Khövsgöl", 101.35, 51.05, 0, 14, "#2f5f77"), ("Uvs Lake", 92.75, 50.0, 0, 14, "#2f5f77"), ("Hulun Lake", 116.55, 49.0, 0, 14, "#2f5f77"), ("Buir Lake", 117.1, 47.95, 0, 14, "#2f5f77"), ("Bohai Sea", 119.6, 38.75, 0, 19, "#2f5f77"), ("Altai Mountains", 94.2, 46.05, -28, 19, G), ("Khangai Mountains", 99.0, 47.75, -18, 19, G), ("Khentii Mountains", 109.3, 49.7, 32, 16, G), ("Khingan Range", 120.9, 47.9, 62, 19, G), ("Sayan Mountains", 95.6, 52.15, -10, 16, G), ("Yin Mountains", 107.6, 41.75, 6, 15, G), ("vassals of Qara Khitai", 91.2, 42.75, 6, 15, RED), ("G\u2002O\u2002B\u2002I", 106.0, 43.6, 2, 34, G), ("Ordos", 108.9, 39.3, 0, 18, G), ("Koryo", 125.6, 39.35, 0, 17, G), ("Taihang Mountains", 113.4, 38.75, 62, 14, G)], True)
