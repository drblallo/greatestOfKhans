"""Write src/board_data.rl from docs/map/hexes.csv, which the map script makes. Don't edit the result by hand."""
import csv
from pathlib import Path

root = Path(__file__).resolve().parents[1]
rows = list(csv.DictReader(open(root / "docs/map/hexes.csv", encoding="utf-8")))
assert [int(q["id"]) for q in rows] == list(range(294))
GROUND = dict(off="0", sea="1", plain="2", mountain="3", desert="4", forest="5")
REALM = {"": "0", "steppe": "1", "jin": "2", "xia": "3", "koryo": "4"}
mask = lambda s: f"{sum(1 << int(k) for k in s):02o}"
table = lambda name, what, text: f"# {what}\nfun {name}() -> String:\n    return \"{text}\"s\n"
out = ["# Made by tools/make_board.py from docs/map/hexes.csv. Don't edit it by hand.\n",
       table("ground_text", "One digit for each hex: 0 off the board, 1 sea, 2 plain, 3 mountain, 4 desert, 5 forest", "".join(GROUND[q["ground"]] for q in rows)),
       table("realm_text", "0 none, 1 steppe, 2 Jin Empire, 3 Western Xia, 4 Koryo", "".join(REALM[q["realm"]] for q in rows))]
for name, col, what in (("wall_text", "wall", "the border wall stands"), ("old_wall_text", "old_wall", "an old earth wall stands"), ("road_text", "road", "a road leads"), ("trail_text", "trail", "a steppe trail leads")):
    out.append(table(name, f"Two octal digits for each hex: the directions in which {what}", "".join(mask(q[col]) for q in rows)))
named = [q for q in rows if q["place"] or q["people"]]
for q in named: assert '"' not in q["place"] + q["people"]
out.append("# The name of the place or people in a hex, or an empty text\nfun hex_name(Int hex) -> String:\n" + "".join(f'    if hex == {q["id"]}:\n        return "{q["place"] or q["people"]}"s\n' for q in named) + '    return ""s\n')
ids = {q["people"] or q["place"]: q["id"] for q in named}
out.append("".join(f"const {n} = {ids[k]}\n" for n, k in (("MONGOLS", "Mongols"), ("KEREYIT", "Kereyit"), ("NAIMAN", "Naiman"), ("MERKIT", "Merkit"), ("TATARS", "Tatars"), ("ZHONGDU", "Zhongdu"), ("JUYONG_PASS", "Juyong Pass"))))
(root / "src/board_data.rl").write_text("\n".join(out), encoding="utf-8")
print(len(named), "named hexes;", {g: sum(q["ground"] == g for q in rows) for g in GROUND})
