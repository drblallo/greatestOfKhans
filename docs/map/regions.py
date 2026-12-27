"""The regions of the board, in shapes that follow the land.

regions.csv names each region, the realm it belongs to, and the towns, camps or rivers that a source puts in it. Each region
grows from these over the land. Steep ground, rivers, lakes and walls hold it back, and it never crosses the border of a state.
So the line between two regions falls on the river, ridge or wall between them, or about half way on open ground.
"""
import csv, math, os
import numpy as np, shapely
from scipy.ndimage import gaussian_filter, gaussian_filter1d, zoom, label as pieces, distance_transform_edt
from shapely.geometry import LineString, MultiPoint, Point, box
from shapely.ops import linemerge, polygonize, unary_union
from skimage.graph import MCP_Geometric

STEP = 5                                         # a cell of the grid, in kilometres
SIZES = 52, 135                                  # thousands of square kilometres that a region should have, if there is room
RIVER, WALL, STEEP = 14, 60, 2.2                 # what it costs to cross them, in cells, and to climb

def read(here):
    with open(os.path.join(here, "regions.csv"), encoding="utf-8") as f: rows = list(csv.DictReader(f))
    for q in rows: q["seeds"] = [tuple(map(float, s.split(":"))) for s in q["seeds"].split()]
    return rows

def uneven(shape):
    n = gaussian_filter(np.random.default_rng(1206).normal(size=shape), 7); return n / n.std()

def grow(rows, gx, gy, relief, sea, lakes, rivers, walls, lands, key, window, to_map, drawn):
    """The number of the region in each cell, or -1."""
    p = shapely.points(gx, gy); inside = shapely.contains(window, p) & ~shapely.contains(sea, p) & ~shapely.contains(key, p)
    cost = 1 + STEEP * np.clip(relief / 900, 0, 1.6) ** 1.5
    cost *= np.exp(.42 * uneven(gx.shape))        # so that no line on open ground is quite straight
    for w, g in rivers:
        if w > 3.4: cost += RIVER * (w / 5) * (shapely.distance(g, p) < STEP * .75)
    cost += 6 * shapely.contains(unary_union(lakes), p)
    for g in walls: cost += WALL * (shapely.distance(g, p) < STEP * .75)
    owner = np.full(gx.shape, -1)                # a name or a camp belongs to its region, and no other can enter it
    for i, q in enumerate(rows):
        for k in {*q["holds"].split("|"), q["on_map"]} & set(drawn): owner[shapely.contains(drawn[k], p) & (owner < 0)] = i
    away = np.full((len(rows), *gx.shape), 999.)  # and it pushes the lines of the others away, so that they bend in good time
    for i in set(owner.ravel()) - {-1}: away[i] = distance_transform_edt(owner != i) * STEP
    far = np.full((len(rows), *gx.shape), np.inf, np.float32)
    for i, q in enumerate(rows):
        land = shapely.contains(lands[q["land"]], p) & inside; others = np.delete(away, i, 0).min(0); c = np.where(land & ((owner < 0) | (owner == i)), cost * (1 + 5 * np.exp(-others / 28)) * (1 - .35 * np.exp(-away[i] / 45)), -1); starts = []
        for x, y in [tuple(map(float, to_map(*s))) for s in q["seeds"]]:
            r, k = int(round((y - gy[0, 0]) / STEP)), int(round((x - gx[0, 0]) / STEP))
            if 0 <= r < land.shape[0] and 0 <= k < land.shape[1] and land[r, k]: starts.append((r, k))
        if not starts: raise SystemExit(f"regions.csv: nothing of {q['id']} lies on its land")
        d = MCP_Geometric(c, fully_connected=True).find_costs(starts)[0]; far[i] = d
    head = np.zeros(len(rows), np.float32)       # a head start for regions that come out small, and a handicap for large ones
    for _ in range(14):
        near = far - head[:, None, None]; out = np.where(np.isfinite(near.min(0)), near.argmin(0), -1)
        size = np.bincount(out[out >= 0], minlength=len(rows)) * STEP * STEP / 1000
        head = np.clip(head + 5 * np.log(np.clip(size, *SIZES) / np.maximum(size, 2)), -34, 34)
    left = inside & (out < 0)                    # islands and scraps go to the region beside them
    near = distance_transform_edt(out < 0, return_distances=False, return_indices=True); fill = out[tuple(near)]
    out[left] = fill[left]
    for i in range(len(rows)):                   # one piece each
        k, m = pieces(out == i)
        if m > 1:
            size = np.bincount(k.ravel()); size[0] = 0; out[(k > 0) & (k != size.argmax())] = -1
    near = distance_transform_edt(out < 0, return_distances=False, return_indices=True); fill = out[tuple(near)]
    return np.where(inside & (out < 0), fill, out), inside

def trace(out, inside, gx, gy, count):
    """The lines between regions, each once, as (region, region, line). The outer edge has -1."""
    near = distance_transform_edt(out < 0, return_distances=False, return_indices=True); full = out[tuple(near)]
    soft = np.stack([gaussian_filter((full == i).astype(np.float32), 2.6) for i in range(count)]); lab = soft.argmax(0)
    lab = np.where(inside, lab, -1); x0, y0 = gx[0, 0] - STEP / 2, gy[0, 0] - STEP / 2; edges = {}
    for axis in (0, 1):
        a, b = (lab[:-1], lab[1:]) if axis == 0 else (lab[:, :-1], lab[:, 1:])
        for r, c in np.argwhere(a != b):
            q = ((c, r + 1), (c + 1, r + 1)) if axis == 0 else ((c + 1, r), (c + 1, r + 1))
            edges.setdefault(tuple(sorted((int(a[r, c]), int(b[r, c])))), []).append(q)
    ends = {}
    for pair, qs in edges.items():
        for q in qs:
            for v in q: ends.setdefault(v, set()).add(pair)
    arcs = []
    for pair, qs in edges.items():
        g = linemerge([LineString(q) for q in qs])
        for s in getattr(g, "geoms", [g]):
            p = np.array(s.coords, float); cut = [0] + [i for i in range(1, len(p) - 1) if len(ends[tuple(map(int, p[i]))]) > 1] + [len(p) - 1]
            for i, j in zip(cut, cut[1:]):
                k = p[i:j + 1]
                if len(k) > 4:
                    ring = np.allclose(k[0], k[-1]); s2 = min(3.2, len(k) / 5); t = gaussian_filter1d(np.pad(k, ((9, 9), (0, 0)), mode="wrap" if ring else "reflect", **({} if ring else dict(reflect_type="odd"))), s2, axis=0)[9:-9]
                    if not ring: t[0], t[-1] = k[0], k[-1]
                    k = t
                arcs.append((pair[0], pair[1], LineString(k * STEP + [x0, y0]).simplify(.8)))
    return arcs, lab

SANDS = {"gobi", "gobi-east", "gobi-west", "white-horse"}                        # the Gobi, and the Alashan desert
DRY, STEEPLAND, FORESTS = .5, .3, ("Kirgisut", "Oyirat", "Tumat", "Barqun")      # the last are the People of the Forest, Secret History 239

def survey(rows, lab, arcs, gx, gy, dry, hills, lands, walls, old_walls, rivers, lakes, ways, icons):
    """What each region holds, and what lies on the border between two of them."""
    p = shapely.points(gx, gy); hill = shapely.contains(unary_union(hills), p); found = []
    at = lambda x, y: int(lab[int(round((y - gy[0, 0]) / STEP)), int(round((x - gx[0, 0]) / STEP))])
    for k, (x, y) in icons.items():
        i = at(x, y); assert i >= 0 and k in rows[i]["holds"].split("|"), f"{k} is drawn in {rows[i]['id']}"
    assert {k for q in rows for k in q["holds"].split("|") if k} == set(icons), "regions.csv: holds"
    for i, q in enumerate(rows):
        m = lab == i; steep, sand = hill[m].mean(), (dry[m] > DRY).mean()
        ground = "forest" if set(q["holds"].split("|")) & set(FORESTS) else "mountain" if steep > STEEPLAND and q["id"] not in SANDS else "desert" if sand > .5 or q["id"] in SANDS else "plain"
        found.append(dict(id=q["id"], name=q["name"], realm=q["realm"], ground=ground, size=round(float(m.sum()) * STEP * STEP / 1000), holds=[k for k in q["holds"].split("|") if k], borders={}))
    near = {}
    for a, b, g in arcs:
        if a >= 0: near.setdefault((a, b), []).append(g)
    on = lambda g, line, d: g.intersection(line.buffer(d)).length / g.length
    big = unary_union([g for w, g in rivers if w > 3.4])
    for (a, b), gs in sorted(near.items()):
        g = unary_union(gs).difference(unary_union(lakes))
        if g.length < 25: continue                 # they only meet at a corner
        w = dict(km=round(g.length), wall=on(g, walls, 14) > .5, old_wall=on(g, old_walls, 14) > .5, river=on(g, big, 12) > .5, road=False, trail=False)
        found[a]["borders"][rows[b]["id"]] = found[b]["borders"][rows[a]["id"]] = w
    names = {q["id"]: q for q in found}
    for kind, line in ways:                      # a way that only clips a corner doesn't count
        run = []
        for i in range(int(line.length // 4) + 1):
            c = line.interpolate(i * 4)
            if not (gx[0, 0] < c.x < gx[0, -1] and gy[0, 0] < c.y < gy[-1, 0]): continue
            k = at(c.x, c.y)
            if k < 0: continue
            if run and run[-1][0] == k: run[-1][1] += 4
            else: run.append([k, 4])
        run = [q for i, q in enumerate(run) if q[1] >= 32 or i in (0, len(run) - 1)]
        for (a, _), (b, _) in zip(run, run[1:]):
            w = names[rows[a]["id"]]["borders"].get(rows[b]["id"])
            if w and a != b: w["road" if kind == "road" else "trail"] = True
    return found

def spots(rows, lab, gx, gy, keep_off, names, measure, sea):
    """A free place for the name of each region that the map doesn't name yet, and one for the armies."""
    full = unary_union(keep_off); out = []
    for i, q in enumerate(rows):
        inside = distance_transform_edt(np.pad(lab == i, 1))[1:-1, 1:-1] * STEP; rc = np.argwhere(inside > 22)[::3]; middle = np.argwhere(lab == i).mean(0) * STEP + [gy[0, 0], gx[0, 0]]
        name = None
        if not q["on_map"]:
            best = None; words = names(q["name"]); w, h = measure(words)
            area = shapely.union_all(shapely.box(gx[lab == i] - 2.5, gy[lab == i] - 2.5, gx[lab == i] + 2.5, gy[lab == i] + 2.5))
            for r, c in rc:
                x, y = gx[0, 0] + c * STEP, gy[0, 0] + r * STEP; b = box(x - w / 2 - 5, y - h / 2 - 4, x + w / 2 + 5, y + h / 2 + 4)
                cost = 40 * b.intersection(full).area / b.area + 25 * b.difference(area).area / b.area + math.hypot(x - middle[1], y - middle[0]) / 260
                if best is None or cost < best[0]: best = (cost, x, y, b)
            name = best
        off = full if name is None else full.union(name[3]); x, y = gx[0, 0] + rc[:, 1] * STEP, gy[0, 0] + rc[:, 0] * STEP
        room = np.minimum(shapely.distance(off, shapely.points(x, y)), inside[rc[:, 0], rc[:, 1]] - 4); room = np.minimum(room, 62) - np.hypot(x - middle[1], y - middle[0]) / 14; k = int(room.argmax())
        out.append((name, (float(x[k]), float(y[k]))))
    return out

def outlines(rows, arcs, free):
    """The corners of each region, for the game to colour it."""
    out = {}
    for i, q in enumerate(rows):
        shapes = [g for g in polygonize(unary_union([g for a, b, g in arcs if i in (a, b)])) if g.contains(Point(free[i][1]))]
        g = max(shapes, key=lambda g: g.area).simplify(3); out[q["id"]] = [[round(x), round(y)] for x, y in g.exterior.coords[:-1]]
    return out

def describe(rows, found, path):
    """regions.md: what each region rests on, and what is made up."""
    text = """# The regions, and where they come from

Written by `make_illustrated_map.py` from [regions.csv](regions.csv). Edit the CSV, not this file. The words for how sure a thing is are those of [sources.md](sources.md).

## What we made up

- **Every line between two regions, except the walls and the borders of the states.** Nomads had no fixed borders, and for the Jin circuits and the districts of Western Xia we only know the main towns. Each region grows from its towns, camps or rivers over the land, until it meets the next one. Rivers, steep ground and walls hold it back.
- **Sizes.** Small regions get a head start and large ones a handicap, so that armies fit in all of them.
- **Lines bend around the names and camps on the map**, so that none is cut in two.
- **Ground.** Mountains where the drawn mountains cover over 30% of a region. The forest belongs to the People of the Forest (Secret History 239). The Gobi and White Horse are desert by choice, Black Water by the colouring of the map.
- **Borders.** Two regions touch if they share over 25 km. A wall, river or old wall counts if it lies along over half of that. A road or trail counts if it runs from one into the other.
"""
    text += "".join(f"- **{q['name']}:** {q['made_up']}.\n" for q in rows if q["made_up"])
    for realm, title in (("steppe", "The steppe"), ("jin", "The Jin Empire"), ("xia", "Western Xia"), ("koryo", "Koryo")):
        text += f"\n## {title}\n\n| Region | Ground | Holds | Basis | What it rests on |\n| --- | --- | --- | --- | --- |\n"
        text += "".join(f"| {q['name']} | {f['ground']} | {', '.join(f['holds'])} | {q['basis']} | {q['source']} |\n" for q, f in zip(rows, found) if q["realm"] == realm)
    with open(path, "w", encoding="utf-8") as f: f.write(text)
