"""Writes docs/cards/orders.md, the generals of the second draft, from orders.csv. Edit the CSV, not the table."""
import csv, re
from pathlib import Path
D = Path(__file__).resolve().parents[1] / "docs/cards"; read = lambda f: list(csv.DictReader(open(D / f, encoding="utf-8")))
cards = {q["id"]: q for q in read("cards.csv")}; say = dict(buy="Buy {}", recruit="Recruit +{}", rest="Rest {}", gain="Gain {}", pillage="Pillage {}")
out = "# The generals of the second draft\n\nWritten by `tools/make_orders.py` from [orders.csv](orders.csv). Edit the CSV, not this file. The rules are in [steppe.md](../steppe.md).\n\nWhen you play a general, choose the order or one of the ordinary actions. **The orders and all numbers are ours.** The last columns say what each order is built on. SH is the Secret History, YS the Yuan History.\n\n| General | Bid | Strength | Silver | Order | Or | Built on | Doubt |\n| --- | --- | --- | --- | --- | --- | --- | --- |\n"
for q in read("orders.csv"):
    c = cards[q["id"]]; out += f"| **{c['name']}** | {c['bid']} | {c['strength']} | {c['price']} | **{q['order']}:** {q['text']} | {', '.join(say[a].format(k) for a, k in re.findall(r'([a-z]+)([0-9])', q['actions']))} | {q['why']}. {q['source']} | {q['doubt']} |\n"
(D / "orders.md").write_text(out, encoding="utf-8")
