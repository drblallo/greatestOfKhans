"""The hexes of the board: where they are, and what the map shows in each of them.

21 columns and 14 rows, with a corner at the top. Rows 1, 3, 5... stand half a hex further right.
The size was chosen so that the grid fills the map and every marked place and people has a hex of its own.
"""
import csv, math
from shapely.geometry import LineString, Point, Polygon, box
from shapely.ops import unary_union
from shapely import affinity

COLUMNS, ROWS, WIDTH = 21, 14, 145.0            # one unit of the map is a kilometre
SIDE = WIDTH / math.sqrt(3)
# East, south-east, south-west, west, north-west, north-east: (column, row) steps for even and for odd rows
STEPS = (((1, 0), (0, 1), (-1, 1), (-1, 0), (-1, -1), (0, -1)), ((1, 0), (1, 1), (0, 1), (-1, 0), (0, -1), (1, -1)))

def centre(c, r, left, top): return left + WIDTH * (c + .5 + (r % 2) / 2), top + SIDE * (1 + 1.5 * r)
def shape(c, r, left, top):
    x, y = centre(c, r, left, top)
    return Polygon([(x + SIDE * math.sin(math.radians(60 * i)), y - SIDE * math.cos(math.radians(60 * i))) for i in range(6)])
def neighbour(c, r, k):
    a, b = STEPS[r % 2][k]; c, r = c + a, r + b
    return (c, r) if 0 <= c < COLUMNS and 0 <= r < ROWS else None

def survey(window, sea, card, hills, dry, jin, xia, korea, wall, old_walls, roads, icons, lonlat):
    """What is in each hex. hills are the drawn mountains; dry(x, y) says how much of a desert a spot is."""
    x0, y0, x1, y1 = window.bounds; left, top = x0 + (x1 - x0 - WIDTH * (COLUMNS + .5)) / 2, y0 + (y1 - y0 - SIDE * (1.5 * ROWS + .5)) / 2
    key = box(card[0] - 24, card[1] - 11, card[0] + card[2] + 24, card[1] + card[3] + 11); hills = unary_union(hills); rows = {}
    for r in range(ROWS):
        for c in range(COLUMNS):
            h = shape(c, r, left, top); x, y = centre(c, r, left, top); part = lambda g: h.intersection(g).area / h.area
            land = h.difference(sea); spot = land.representative_point() if not land.is_empty else h.centroid
            if land.contains(h.centroid): spot = h.centroid
            what = "off" if part(key) > .3 else "sea" if part(sea) > .6 else "mountain" if part(hills) > .3 else "desert" if dry(spot.x, spot.y) > .5 else "plain"
            realm = "jin" if jin.contains(spot) else "xia" if xia.contains(spot) else "koryo" if korea.contains(spot) else "steppe"
            lo, la = lonlat(x, y); rows[c, r] = dict(id=r * COLUMNS + c, column=c, row=r, x=round(x, 1), y=round(y, 1), lon=round(float(lo), 2), lat=round(float(la), 2), ground=what, realm="" if what in ("off", "sea") else realm, place="", kind="", people="", wall="", old_wall="", road="", trail="")
    where = lambda x, y: min(rows, key=lambda q: (rows[q]["x"] - x) ** 2 + (rows[q]["y"] - y) ** 2)
    for name, kind, x, y in icons:
        q = rows[where(x, y)]; col = "people" if kind == "people" else "place"
        assert not q["place"] and not q["people"], f"{name} shares a hex with {q['place'] or q['people']}"
        assert q["ground"] not in ("off", "sea"), f"{name} stands off the board"
        q["ground"] = {"sacred": "mountain", "forest": "forest"}.get(kind, q["ground"])
        if kind == "town" and q["realm"] == "steppe": q["realm"] = "jin"      # Huanzhou, a Jin town just outside the wall as measured
        q[col] = name; q["kind"] = kind if col == "place" else q["kind"]
    for q in rows:                               # a wall between two hexes: it crosses the way from one centre to the other
        for k in range(6):
            o = neighbour(*q, k)
            if o is None or "off" in (rows[q]["ground"], rows[o]["ground"]) or "sea" in (rows[q]["ground"], rows[o]["ground"]): continue
            way = LineString([(rows[q]["x"], rows[q]["y"]), (rows[o]["x"], rows[o]["y"])])
            if way.crosses(wall): rows[q]["wall"] += str(k)
            if any(way.crosses(g) for g in old_walls): rows[q]["old_wall"] += str(k)
    towns = [(x, y, where(x, y)) for _, kind, x, y in icons if kind in ("town", "capital", "pass", "battle")]
    for kind, line in roads:                     # a road joins the hexes that it runs through; near a town it is in the hex of the town
        g = line.intersection(window); g = max(g.geoms, key=lambda e: e.length) if hasattr(g, "geoms") else g; runs = []
        for i in range(int(g.length // 3) + 1):
            p = g.interpolate(i * 3); near = min(towns, key=lambda t: (t[0] - p.x) ** 2 + (t[1] - p.y) ** 2)
            q = near[2] if math.hypot(near[0] - p.x, near[1] - p.y) < 55 else where(p.x, p.y)
            if runs and runs[-1][0] == q: runs[-1][1] += 1
            else: runs.append([q, 1])
        i = 1; beside = lambda a, b: a == b or b in [neighbour(*a, k) for k in range(6)]
        while i < len(runs) - 1:                 # it only cuts a corner there
            if runs[i][1] * 3 < 40 and beside(runs[i - 1][0], runs[i + 1][0]): del runs[i]
            else: i += 1
        for (a, _), (b, _) in zip(runs, runs[1:]):
            for u, v in ((a, b), (b, a)):
                k = next((k for k in range(6) if neighbour(*u, k) == v), None); col = "road" if kind == "road" else "trail"
                if k is not None and str(k) not in rows[u][col]: rows[u][col] = "".join(sorted(rows[u][col] + str(k)))
    return rows, left, top

def lines(rows, left, top):
    """The edges of all hexes that armies can stand on, each once."""
    seen, d = set(), []
    for (c, r), q in rows.items():
        if q["ground"] in ("off", "sea"): continue
        p = [(round(x, 1), round(y, 1)) for x, y in shape(c, r, left, top).exterior.coords]
        for a, b in zip(p, p[1:]):
            e = frozenset((round(v[0]), round(v[1])) for v in (a, b))
            if e not in seen: seen.add(e); d.append(f"M{a[0]} {a[1]}L{b[0]} {b[1]}")
    return "".join(d)

def save(rows, path):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.DictWriter(f, list(next(iter(rows.values()))), lineterminator="\n"); w.writeheader(); w.writerows(rows.values())
