"""Plays many games of the second draft (docs/steppe.md) with simple bots, to see how long it lasts and who wins.
Usage: python tools/try_discs.py [games] [players] [NAME=number ...]. The orders of the generals count, but some in a simpler form (see order).
Texts on units are left out."""
import collections, csv, json, math, random, re, statistics as st, sys
from pathlib import Path
MOST, LIVES, CALL, GUARD, ONCE, CAMP, SEED, ROUT = 40, 3, 99, 1, 1, 1, 1, 3      # ROUT: how many lost units cost a standard. The others: when to give up, standards, first assembly, units guard their khan, one standard a round, only some units buy, seed
for a in sys.argv[3:]: globals()[a.split("=")[0]] = int(a.split("=")[1])
D = Path(__file__).resolve().parents[1] / "docs"; read = lambda f: list(csv.DictReader(open(D / "cards" / f, encoding="utf-8")))
CARDS = {q["id"]: q for q in read("cards.csv")}; ORDERS = {q["id"]: q for q in read("orders.csv")}
acts = lambda s: [(a, int(k)) for a, k in re.findall(r"([a-z]+)(\d)", s)]
for q in CARDS.values():
    q["act"] = acts(ORDERS[q["id"]]["actions"]) + [("order", 0)] if q["id"] in ORDERS else acts(q["actions"].replace("force", "recruit")); q["S"], q["B"], q["P"] = int(q["strength"]), int(q["bid"]), int(q["price"])
CARDS["tayichiut"]["act"] = acts("move2 shoot0")
CARDS["tired"] = dict(id="tired", kind="tired", S=0, B=0, P=0, act=[("rest", 1)]); CARDS["khan"] = dict(CARDS["khan-mongol"], id="khan")
MAP = {q["id"]: q for q in json.load(open(D / "map/regions.json", encoding="utf-8")) if q["realm"] == "steppe"}
NEAR = {a: [b for b in q["borders"] if b in MAP] for a, q in MAP.items()}; FAR = {}
for a in MAP:
    d = {a: 0}; todo = [a]
    for r in todo:
        for s in NEAR[r]:
            if s not in d: d[s] = d[r] + 1; todo.append(s)
    FAR[a] = d
DECKS = {q["place"]: q["cards"].split() for q in read("decks.csv")}; SILVER = {q["place"][6:]: int(q["silver"]) for q in read("decks.csv") if q["silver"]}
PEOPLES = list(SILVER); UNIT = lambda c: CARDS[c]["kind"] == "unit"; ROUGH = ("mountain", "forest"); HARD = ("mountain", "desert")
chance = lambda edge: 1 / (1 + math.exp(-1.1 * edge))
class Player:
    def __init__(p, k):
        p.people, p.silver, p.draw, p.used, p.hand, p.lives, p.out = k, SILVER[k], DECKS["start:" + k][:], [], [], LIVES, 0; random.shuffle(p.draw)
        p.discs = [[c, k] for c in p.draw if UNIT(c) or c == "khan"]; p.calm(); p.lost = p.struck = p.shamed = False; p.dead = 0
    def calm(p): p.save = p.knives = False; p.fort = p.safe = p.peace = None
    def take(p):
        if not p.draw: p.draw, p.used = p.used, []; random.shuffle(p.draw)
        return p.draw.pop() if p.draw else None
    def drop(p, c):
        for z in (p.hand, p.used, p.draw):
            if c in z: z.remove(c); return
    khan = property(lambda p: next((r for c, r in p.discs if c == "khan"), None)); tired = property(lambda p: (p.used + p.hand).count("tired")); size = property(lambda p: len(p.draw + p.used + p.hand))
class Game:
    def __init__(g, ks):
        g.place = {k: v[:] for k, v in DECKS.items() if ":" not in k}
        for k in PEOPLES:
            if k not in ks: g.place[k] += [c for c in DECKS["start:" + k] if c != "khan"]
        for v in g.place.values(): random.shuffle(v)
        g.players = [Player(k) for k in ks]; g.round, g.n = 0, collections.Counter()
    def enemy(g, p, r): return any(z == r for q in g.players if q is not p for _, z in q.discs)
    def flip(g, p):
        c = p.take()
        if c: p.used.append(c)
        return CARDS[c]["S"] if c else 0
    def walk(g, p, r, k, through=False):
        best = {r: 0}; todo = [(r, 0)]
        for a, d in todo:
            if d < k:
                for s in NEAR[a]:
                    v = best[a] + (MAP[s]["ground"] in HARD)
                    if (through or not g.enemy(p, s)) and (s not in best or v < best[s]): best[s] = v; todo.append((s, d + 1))
        return {s: h for s, h in best.items() if s != r and not g.enemy(p, s)}
    def foes(g, p, r, reach=1):
        for q in g.players:
            if q is p or q.peace is p: continue
            for d in q.discs:
                if 0 < FAR[r][d[1]] <= reach and d[1] != q.safe and not (d[0] == "khan" and (GUARD and any(z[1] == d[1] and z is not d for z in q.discs) or ONCE and q.shamed)): yield q, d
    def edge(g, S, q, d, shoot): return S + 2.5 - CARDS[d[0]]["S"] - (2.5 if shoot else 3.3) - (MAP[d[1]]["ground"] in ROUGH) - 2 * (d[1] == q.fort)
    def worth(g, q, d): return 2.5 + 2.5 * (LIVES - q.lives) if d[0] == "khan" else 1 + .4 * CARDS[d[0]]["P"]
    def fight(g, p, d, S, q, e, shoot):
        r = e[1]; power = S + g.flip(p); a = g.flip(q); guard = CARDS[e[0]]["S"] + (a if shoot else max(a, g.flip(q))) + (MAP[r]["ground"] in ROUGH) + 2 * (r == q.fort); p.struck = True; g.n["fights"] += 1
        if power <= guard: return False
        g.n["won"] += 1
        if e[0] == "khan":
            q.lives -= 1; q.shamed = True; g.n["standards in fights"] += 1
            if q.lives < 1: g.fall(q, p)
            else:
                to = [s for s in NEAR[r] if not g.enemy(q, s)]
                if to: e[1] = max(to, key=lambda s: sum(z[1] == s for z in q.discs))
        elif q.save and q.khan: q.save = False; e[1] = q.khan
        else: g.lose(q, e, p)
        if q.knives and d[0] != "khan" and e[0] != "khan" and d in p.discs: g.lose(p, d, q)
        elif not shoot and not g.enemy(p, r): d[1] = r
        return True
    def lose(g, q, e, p):
        q.discs.remove(e); q.drop(e[0]); q.lost = True; q.dead += 1; g.n["units lost"] += 1
        if ROUT and q.dead % ROUT == 0:
            q.lives -= 1; g.n["standards for lost units"] += 1
            if q.lives < 1: g.fall(q, p)
    def fall(g, q, p):
        q.out = g.round; g.n["fell in a fight" if p else "fell at the assembly"] += 1
        if p:
            p.silver += q.silver; best = [c for c in q.draw + q.used + q.hand if c in ORDERS]
            if best: p.used.append(max(best, key=lambda c: CARDS[c]["P"]))
        q.discs, q.draw, q.used, q.hand = [], [], [], []
    def strikes(g, p, d, S, shoot, reach=1):
        for q, e in g.foes(p, d[1], reach): yield chance(g.edge(S, q, e, shoot)) * g.worth(q, e) * (1.5 if d[0] != "khan" else 1.1), lambda q=q, e=e: g.fight(p, d, S, q, e, shoot)
    def pull(g, p, d, s):
        """How good it is for this disc to stand in s."""
        deck = min(len(g.place.get(s, [])), 3) * .35 * (p.size < 16); live = [q for q in g.players if q is not p and q.discs]; mates = sum(z[1] == s and z is not d for z in p.discs)
        if d[0] == "khan": return deck + min(mates, 2) * .9 - .5 * sum(FAR[s][z[1]] == 1 for q in live for z in q.discs)
        hunt = min((FAR[s][q.khan] - (LIVES - q.lives) * .5 for q in live), default=0); alone = p.khan and not any(z[1] == p.khan and z is not d and z[0] != "khan" for z in p.discs)
        return deck - hunt * (.2 + .05 * g.round) + (1.6 if alone and s == p.khan else 0)
    def moves(g, p, d, k, free=False, through=False):
        here = g.pull(p, d, d[1])
        for s, h in g.walk(p, d[1], k, through).items(): yield g.pull(p, d, s) - here - (0 if free else .7 * h) + random.random() * .3, lambda s=s, h=0 if free else h: g.go(p, d, s, h)
    def go(g, p, d, s, h): d[1] = s; p.used += ["tired"] * h
    def join(g, p, c, r):
        p.used.append(c)
        if UNIT(c): p.discs.append([c, r])
    def rest(g, p, k):
        for _ in range(k):
            for z in (p.used, p.hand):
                if "tired" in z: z.remove("tired"); break
    def buy(g, p, r, k):
        v = g.place[r]; seen = [v.pop(0) for _ in range(min(k, len(v)))]; can = [c for c in seen if CARDS[c]["P"] <= p.silver]
        if can: c = max(can, key=lambda c: CARDS[c]["P"]); seen.remove(c); p.silver -= CARDS[c]["P"]; g.join(p, c, r); g.n["bought"] += 1
        v += seen
    def recruit(g, p, r, S):
        v = g.place[r]; c = v.pop(0); o = v.pop(0) if v else None; win = S + g.flip(p) > CARDS[c]["S"] + (CARDS[o]["S"] if o else 0); p.used.append("tired"); g.n["recruited" if win else "refused"] += 1
        if o: v.append(o)
        g.join(p, c, r) if win else v.append(c)
    def pillage(g, p, r, k):
        for _ in range(min(k, len(g.place[r]))): p.silver += max(1, CARDS[g.place[r].pop(0)]["P"]); g.n["pillaged"] += 1
    def ordinary(g, p, c, act, k, discs):
        S = CARDS[c]["S"]
        if act == "rest": yield (1.1 * min(k, p.tired) if p.tired else .05), lambda: g.rest(p, k)
        if act == "gain": yield 1.1 * k / (1 + p.silver / 6), lambda: setattr(p, "silver", p.silver + k)
        for d in discs:
            deck = g.place.get(d[1], [])
            if act in ("attack", "shoot"): yield from g.strikes(p, d, S + k, act == "shoot")
            if act == "move": yield from g.moves(p, d, k)
            if act == "buy" and deck: yield ((1.9 if p.silver >= 2 else .3) + .3 * k) * (1 if p.size < 16 else .4), lambda r=d[1]: g.buy(p, r, k)
            if act == "recruit" and deck: yield (1.3 + .35 * (S + k - 4)) * (1 if p.size < 16 else .4), lambda r=d[1]: g.recruit(p, r, S + k)
            if act == "pillage" and deck: yield 1.6 * k / (1 + p.silver / 4), lambda r=d[1]: g.pillage(p, r, k)
    def order(g, p, c):
        """The special order of a general. Muqali and Quduqa move or fight with one unit after the other. Kökse'ü and Alaqush are left out."""
        units = [d for d in p.discs if d[0] != "khan"]; threat = lambda r: sum(FAR[r][z[1]] == 1 for q in g.players if q is not p for z in q.discs); S = lambda d: CARDS[d[0]]["S"]
        hit = dict(qasar=(3, True, 1), jebe=(2, True, 2), jurchedei=(3, False, 1), quyildar=(5, False, 1), qudu=(4 if p.lost else 1, False, 1), **{"qori-shilemun": (3 if p.struck else 1, False, 1)})
        for d in units:
            if c in hit:
                k, far, reach = hit[c]
                for v, f in g.strikes(p, d, S(d) + k, far, reach):
                    if c == "quyildar": yield v - .8, lambda f=f: (f(), p.drop(c))
                    elif c == "jurchedei":
                        def twice(f=f, d=d):
                            if f() and d in p.discs:
                                more = max(g.strikes(p, d, S(d) + 3, False), key=lambda z: z[0], default=None)
                                if more: more[1]()
                        yield v * 1.4, twice
                    else: yield v, f
            if c in ("sube-etei", "qa-atai", "quduqa", "muqali"): 
                for v, f in list(g.moves(p, d, 4 if c == "sube-etei" else 1 if c == "muqali" else 2, c != "qa-atai", c == "qa-atai")) + (list(g.strikes(p, d, S(d), False)) if c == "muqali" else []):
                    def both(f=f, d=d):
                        f(); rest = [z for e in p.discs if e is not d and e[0] != "khan" and (c == "quduqa" or e[1] == d[1]) for z in (g.moves(p, e, 2, True) if c == "quduqa" else g.strikes(p, e, S(e), False))]
                        if rest: max(rest, key=lambda z: z[0])[1]()
                    yield v * (1.5 if c in ("quduqa", "muqali") else 1), both if c in ("quduqa", "muqali") else f
            if c == "senggum":
                for q, e in g.foes(p, d[1]):
                    if e[0] != "khan" and CARDS[e[0]]["P"] < p.silver:
                        def bribe(q=q, e=e): p.silver -= CARDS[e[0]]["P"] + 1; q.discs.remove(e); q.drop(e[0]); p.discs.append(e); p.used.append(e[0]); g.n["bribed"] += 1
                        yield 2 + .6 * CARDS[e[0]]["P"], bribe
        if c == "bo-orchu":
            for z in {z for z in p.used if UNIT(z)}:
                for v, f in g.options(p, z): yield v, f
        if c == "qadaq": yield from g.moves(p, next(d for d in p.discs if d[0] == "khan"), 2, False, True)
        if c == "guchuluk":
            for r in {d[1] for d in p.discs}:
                for s, h in g.walk(p, r, 2).items():
                    group = [d for d in p.discs if d[1] == r]; yield sum(g.pull(p, d, s) - g.pull(p, d, r) for d in group) * .8 - .7 * h, lambda group=group, s=s, h=h: [g.go(p, d, s, h if d is group[0] else 0) for d in group]
        here = max({d[1] for d in p.discs}, key=threat); t = threat(here)
        if c == "megujin": yield .5 * t, lambda: setattr(p, "fort", here)
        if c == "terge-emel": yield .7 * t, lambda: setattr(p, "safe", here)
        if c == "yeke-cheren": yield .4 * t, lambda: setattr(p, "knives", True)
        if c == "boroqul": yield .6 * t, lambda: setattr(p, "save", True)
        near = [q for q in g.players if q is not p and any(FAR[a[1]][b[1]] == 1 for a in p.discs for b in q.discs)]
        if c == "dayir-usun" and near and p.silver > 1: yield .35 * t, lambda: (setattr(p, "silver", p.silver - 2), setattr(near[0], "silver", near[0].silver + 2), setattr(p, "peace", near[0]))
        if c == "botoqui" and near: yield 1.6, lambda: near[0].used.extend(["tired"] * 2)
        if c == "yedi-inal": yield 3.3 / (1 + p.silver / 6), lambda: setattr(p, "silver", p.silver + 3)
        if c == "barchuq" and p.tired: yield 1.3 * min(2, p.tired), lambda: g.rest(p, 2)
        if c == "ho-elun":
            for d in p.discs:
                if g.place.get(d[1]):
                    def turn(r=d[1]): z = g.place[r].pop(0); g.join(p, z, r) if UNIT(z) else g.place[r].append(z)
                    yield 2.4 * (1 if p.size < 16 else .4), turn
    def options(g, p, c):
        for act, k in CARDS[c]["act"]:
            if act == "order": yield from g.order(p, c)
            elif CAMP and UNIT(c) and act in ("buy", "recruit") and CARDS[c]["S"] > 2 and c not in ("onggirat-riders",): continue
            else: yield from g.ordinary(p, c, act, k, [d for d in p.discs if d[0] == c] if UNIT(c) or c == "khan" else p.discs)
    def play(g):
        while len([p for p in g.players if p.discs]) > 1 and g.round < MOST:
            g.round += 1; bids = []
            for p in g.players: p.shamed = False
            for p in g.players:
                if p.discs:
                    p.hand = [c for c in (p.take() for _ in range(4)) if c]
                    if p.hand: c = max(p.hand, key=lambda c: CARDS[c]["B"] * .3 - max([v for v, _ in g.options(p, c)] or [0]) + (c == "tired")); p.hand.remove(c); p.used.append(c); bids.append((-CARDS[c]["B"], len(p.discs), random.random(), p))
            for *_, p in sorted(bids, key=lambda b: b[:3]):
                if not p.discs: continue
                p.calm(); p.struck = False
                while p.hand and len([q for q in g.players if q.discs]) > 1:
                    best = max(((v, i, c, f) for c in set(p.hand) for i, (v, f) in enumerate(g.options(p, c))), key=lambda q: q[0], default=None)
                    if not best or best[0] <= 0: break
                    _, _, c, f = best; p.hand.remove(c)
                    if c == "tired": continue
                    p.used.append(c); f()
                p.used += p.hand; p.hand = []; p.lost = False
            for p in g.players: assert sorted(c for c in p.draw + p.used if UNIT(c) or c == "khan") == sorted(c for c, _ in p.discs), "each unit card has its disc"
            live = [p for p in g.players if p.discs]
            if g.round >= CALL and len(live) > 1:
                q = min(live, key=lambda p: (len(p.discs), random.random())); q.lives -= 1; g.n["standards at the assembly"] += 1
                if q.lives < 1: g.fall(q, None)
        return g
if __name__ == "__main__":
    games, players = int((sys.argv[1:2] or [300])[0]), int((sys.argv[2:3] or [4])[0]); random.seed(SEED); wins, played, n, length, first, size, stuck = collections.Counter(), collections.Counter(), collections.Counter(), [], [], [], 0
    for _ in range(games):
        k = random.sample(PEOPLES, players); g = Game(k).play(); live = [p for p in g.players if p.discs]; played.update(k); n += g.n; length.append(g.round); first.append(min([p.out for p in g.players if p.out] or [g.round])); size += [len(p.discs) for p in live]
        if len(live) == 1: wins[live[0].people] += 1
        else: stuck += 1
    q = lambda v: "/".join(str(round(x)) for x in st.quantiles(v, n=10)[::4])
    print(f"{players} players, {games} games. Rounds (short/usual/long): {q(length)}. First khan out: {q(first)}. Not over after {MOST} rounds: {stuck / games:.0%}\n  wins:", {k: f"{wins[k] / played[k]:.0%}" for k in PEOPLES}, "| discs of those left:", round(st.mean(size), 1), "\n  in a game:", {k: round(v / games, 1) for k, v in n.items()})
