"""Write src/board_data.rl from docs/map/regions.json, which the map script makes. Don't edit the result by hand."""
import json
from pathlib import Path

root = Path(__file__).resolve().parents[1]
rows = json.load(open(root / "docs/map/regions.json", encoding="utf-8")); index = {q["id"]: i for i, q in enumerate(rows)}; N = len(rows)
GROUND = dict(plain=1, mountain=2, desert=3, forest=4)
REALM = dict(steppe=1, jin=2, xia=3, koryo=4)
FLAGS = ("wall", "old_wall", "river", "road", "trail")
table = lambda name, what, text: f"# {what}\nfun {name}() -> String:\n    return \"{text}\"s\n"
def border(a, b):
    w = a["borders"].get(b["id"]); assert w == b["borders"].get(a["id"])
    return "0" if w is None else chr(49 + sum(1 << i for i, k in enumerate(FLAGS) if w[k]))
def names(fun, what, get):
    return f"# {what}\nfun {fun}(Int region) -> String:\n" + "".join(f'    if region == {i}:\n        return "{get(q)}"s\n' for i, q in enumerate(rows) if get(q)) + '    return ""s\n'
assert N == 58, "Change REGIONS and the array sizes in src/board.rl too"
pixel = lambda v: f"{round(v * 1600 / 3340):04d}"
out = ["# Made by tools/make_board.py from docs/map/regions.json. Don't edit it by hand.\n",
       table("ground_text", "One digit for each region: 1 plain, 2 mountain, 3 desert, 4 forest", "".join(str(GROUND[q["ground"]]) for q in rows)),
       table("realm_text", "1 steppe, 2 Jin Empire, 3 Western Xia, 4 Koryo", "".join(str(REALM[q["realm"]]) for q in rows)),
       table("border_text", "A sign for each pair of regions. 0 if they don't touch, else the sign 1 plus: 1 border wall, 2 old wall, 4 river, 8 road, 16 trail", "".join(border(a, b) for a in rows for b in rows)),
       table("army_text", "Where armies stand, in pixels of the board on the screen: four digits for x and four for y", "".join(pixel(q["army"][0]) + pixel(q["army"][1]) for q in rows)),
       names("region_name", "The name of a region", lambda q: q["name"]),
       "".join(f"const {n} = {index[k]}\n" for n, k in (("KELUREN", "kelurun"), ("KEREYIT", "kereyit"), ("NAIMAN", "naiman"), ("TALQUN_ARAL", "talqun"), ("LAKE_BALJUNA", "baljuna"), ("TAIZHOU", "taizhou"), ("DENGZHOU", "dengzhou"), ("ZHONGDU", "zhongdu"), ("FUZHOU", "fuzhou")))]
(root / "src/board_data.rl").write_text("\n".join(out), encoding="utf-8")
CUT = dict(x=0, y=0, wide=3340, high=2015); WIDE = 1371      # the part of the map on the screen, all of it, as in tools/make_images.py, and its width there
shapes = json.load(open(root / "docs/map/outlines.json")); on = lambda v, k: round(min(max(v - CUT[k], 0), CUT["wide" if k == "x" else "high"]) * WIDE / CUT["wide"])
corners = lambda q: "".join(f"{on(x, 'x'):04d}{on(y, 'y'):04d}" for x, y in shapes[q["id"]])
out = ["# Made by tools/make_board.py from docs/map/outlines.json. Don't edit it by hand.\n",
       table("center_text", "Where armies stand on the screen, for each region: four digits for x and four for y", "".join(f"{on(q['army'][0], 'x'):04d}{on(q['army'][1], 'y'):04d}" for q in rows)),
       "# The corners of each region of the steppe on the screen, in the same way\nfun outline_text(Int region) -> String:\n" + "".join(f'    if region == {i}:\n        return "{corners(q)}"s\n' for i, q in enumerate(rows) if q["realm"] == "steppe") + '    return ""s\n']
(root / "src/outlines.rl").write_text("\n".join(out), encoding="utf-8")
print(N, "regions,", sum(len(q["borders"]) for q in rows) // 2, "borders;", {g: sum(q["ground"] == g for q in rows) for g in GROUND})
