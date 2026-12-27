"""Write src/cards_data.rl from docs/cards/cards.csv and decks.csv: the cards of the steppe, and where each copy starts."""
import csv, json, re
from pathlib import Path

root = Path(__file__).resolve().parents[1]
SUPPLY = 30          # exhaustion cards in the box
CODES = ["", "move", "attack", "shoot", "buy", "force", "pillage", "rest", "gain"]; KINDS = ["khan", "general", "unit", "exhaustion"]
ORIGINS = ["none", "mongol", "kereyit", "naiman", "merkit", "tatar", "onggirat", "onggut", "forest", "uighur"]; STARTS = ["kelurun", "kereyit", "naiman", "talqun"]
region = {q["id"]: i for i, q in enumerate(json.load(open(root / "docs/map/regions.json", encoding="utf-8")))}
cards = [q for q in csv.DictReader(open(root / "docs/cards/cards.csv", encoding="utf-8")) if q["actions"]]
cards.sort(key=lambda q: KINDS.index(q["kind"])); index = {q["id"]: i for i, q in enumerate(cards)}; armies = sum(q["kind"] in ("khan", "general") for q in cards)
def acts(q): return "".join(f"{CODES.index(a)}{k}" for a, k in re.findall(r"([a-z]+)(\d)", q["actions"])).ljust(8, "0")
copies = []          # the kind of card, and where it starts: a region, or 60 plus the number of the people
for q in csv.DictReader(open(root / "docs/cards/decks.csv", encoding="utf-8")):
    own = q["place"].startswith("start:"); place = q["place"].replace("start:", "")
    for c in q["cards"].split():
        if c == "khan": c = [k["id"] for k in cards[:4]][STARTS.index(place)]
        copies.append((index[c], 60 + STARTS.index(place) if own else region[place]))
copies += [(index["exhaustion"], 59)] * SUPPLY
text = lambda name, what, value: f"# {what}\nfun {name}() -> String:\n    return \"{value}\"s\n"
quote = lambda v: v.replace('"', '\\"')
def names(fun, what, get): return f"# {what}\nfun {fun}(Int kind) -> String:\n" + "".join(f'    if kind == {i}:\n        return "{quote(get(q))}"s\n' for i, q in enumerate(cards) if get(q)) + '    return ""s\n'
silver = {q["place"][6:]: q["silver"] for q in csv.DictReader(open(root / "docs/cards/decks.csv")) if q["silver"]}
out = ["# Made by tools/make_cards.py from docs/cards/cards.csv and decks.csv. Don't edit it by hand.\n",
    f"# Kinds of cards. The first {armies} are khans and generals, who are also armies on the board.\nconst KINDS = {len(cards)}\nconst ARMIES = {armies}\nconst COPIES = {len(copies)}\n",
    text("kinds_text", "16 digits for each kind: " + "/".join(KINDS) + ", origin, bid, Strength, price, a 0, two for its home, and two for each action (" + ", ".join(f"{i} {c}" for i, c in enumerate(CODES) if i) + "; and its number)",
         "".join(f"{KINDS.index(q['kind'])}{ORIGINS.index(q['origin'])}{q['bid']}{q['strength']}{q['price']}0{region.get(q['home'], 0):02d}{acts(q)}" for q in cards)),
    text("copies_text", "Four digits for each copy: its kind, and where it starts (a region, 59 for the box, or 60 plus the number of a people)", "".join(f"{a:02d}{b:02d}" for a, b in copies)),
    text("silver_text", "The silver each people starts with", "".join(silver[k] for k in STARTS)),
    names("card_name", "The name of a card", lambda q: q["name"].replace("Khan of the ", "Khan of the ")), names("card_file", "The name of its picture", lambda q: q["id"]), names("card_text", "Its special rule", lambda q: q["ability"]),
    "".join(f"const {k.replace('-', '_').upper()} = {i}\n" for k, i in index.items())]
(root / "src/cards_data.rl").write_text("\n".join(out), encoding="utf-8"); print(len(cards), "kinds,", armies, "armies,", len(copies), "copies")
