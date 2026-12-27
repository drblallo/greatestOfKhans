"""Plays many games of the first part (docs/steppe-first-draft.md) with simple bots, to see how long it lasts and who wins.
Usage: python tools/try_steppe.py [games] [players]. The texts on the cards are left out. Only the printed actions count."""
import collections, csv, json, random, re, statistics as st, sys
from pathlib import Path
KHAN, MOST, LIVES, CALL, SEED = 4, 40, 3, 9, 1      # strength of a khan, when to give up on a game, standards of a khan, first round of the assembly, seed
for a in sys.argv[3:]: globals()[a.split("=")[0]] = int(a.split("=")[1])
D = Path(__file__).resolve().parents[1] / "docs"
CARDS = {q["id"]: q for q in csv.DictReader(open(D / "cards/cards.csv", encoding="utf-8"))}
for q in CARDS.values(): q["act"] = [(a, int(k)) for a, k in re.findall(r"([a-z]+)(\d)", q["actions"])]; q["S"], q["B"], q["P"] = int(q["strength"]), int(q["bid"]), int(q["price"])
CARDS["tired"] = dict(id="tired", kind="tired", S=0, B=0, P=0, act=[("rest", 1)], origin="", home="")
CARDS["khan"] = dict(CARDS["khan-mongol"], id="khan", kind="general", S=KHAN, origin="", home="")      # the four are alike
MAP = {q["id"]: q for q in json.load(open(D / "map/regions.json", encoding="utf-8")) if q["realm"] == "steppe"}
NEAR = {a: [b for b in q["borders"] if b in MAP] for a, q in MAP.items()}
DECKS = {q["place"]: q["cards"].split() for q in csv.DictReader(open(D / "cards/decks.csv"))}
PEOPLES = [k[6:] for k in DECKS if k.startswith("start:")]
SILVER = {q["place"][6:]: int(q["silver"]) for q in csv.DictReader(open(D / "cards/decks.csv")) if q["silver"]}
HARD = ("mountain", "desert")

class Player:
    def __init__(s, people):
        s.people, s.silver, s.draw, s.used, s.hand, s.out = people, SILVER[people], DECKS["start:" + people][:], [], [], 0; s.lives = LIVES
        random.shuffle(s.draw); s.army = {c: [people, False] for c in s.draw if CARDS[c]["kind"] == "general"}     # place, hurt
    def origin(s, a): return CARDS[a]["origin"] or dict(kelurun="mongol", kereyit="kereyit", naiman="naiman", talqun="merkit")[s.people]
    def take(s):
        if not s.draw: s.draw, s.used = s.used, []; random.shuffle(s.draw)
        return s.draw.pop() if s.draw else None
    def drop(s, c):
        for z in (s.hand, s.used, s.draw):
            if c in z: z.remove(c); return
class Game:
    def __init__(g, peoples):
        g.place = {k: v[:] for k, v in DECKS.items() if ":" not in k}
        for k in PEOPLES:
            if k not in peoples: g.place[k] += [c for c in DECKS["start:" + k] if c != "khan"]
        for v in g.place.values(): random.shuffle(v)
        g.players = [Player(k) for k in peoples]; g.round, g.first, g.n = 0, 0, collections.Counter()
    def home(g, c):
        if c != "tired": v = g.place[CARDS[c]["home"]]; v.insert(random.randint(0, len(v)), c)
    def at(g, r): return [(p, a) for p in g.players for a, (x, _) in p.army.items() if x == r]
    def flip(g, p):
        c = p.take()
        if c: p.used.append(c)
        return c, CARDS[c]["S"] if c else 0
    def walk(g, p, a, k):
        """Every region the army can reach, with the hard ones entered on the way."""
        best = {p.army[a][0]: (0, 0)}; todo = [(p.army[a][0], 0, 0)]
        while todo:
            r, d, h = todo.pop(0)
            if d == k: continue
            for s in NEAR[r]:
                if any(q is not p for q, _ in g.at(s)): continue
                v = h + (MAP[s]["ground"] in HARD)
                if s not in best or v < best[s][1]: best[s] = (d + 1, v); todo.append((s, d + 1, v))
        return {r: h for r, (d, h) in best.items() if d}
    def fight(g, p, a, c, bonus, q, b, shoot):
        x = CARDS[c]; f, v = g.flip(p); power = x["S"] + bonus + v + (x["kind"] == "unit" and x["origin"] == p.origin(a))
        p.fought.add(a); q.fought.add(b); two = sorted((g.flip(q) for _ in range(2)), key=lambda z: z[1]); f2, v2 = two[1]; r = q.army[b][0]; guard = CARDS[b]["S"] + v2 + (MAP[r]["ground"] in ("mountain", "forest"))
        g.n["fights"] += 1
        if power > guard:
            g.n["won"] += 1
            if f2 and CARDS[f2]["kind"] == "unit": q.drop(f2); g.home(f2)
            free = [s for s in NEAR[r] if not any(z is not q for z, _ in g.at(s))]
            if b == "khan": q.lives -= 1; g.n["standards"] += 1
            if q.lives < 1 if b == "khan" else q.army[b][1] or not free:
                del q.army[b]; q.drop(b); g.n["captured"] += 1
                if b == "khan":
                    for z in list(q.army): 
                        q.drop(z)
                        if z != "khan": g.home(z)
                    q.army = {}
                elif p.silver >= CARDS[b]["P"]: p.silver -= CARDS[b]["P"]; p.used.append(b); p.army[b] = [p.army[a][0], True]
                else: g.home(b)
                if not q.army:
                    q.out = g.round; units = [z for z in q.draw + q.used + q.hand if CARDS[z]["kind"] == "unit"]
                    if units: best = max(units, key=lambda z: CARDS[z]["P"]); units.remove(best); p.used.append(best)
                    for z in units: g.home(z)
                    p.silver += q.silver; q.silver = 0; q.draw = []; q.used = []; q.hand = []
            elif free: q.army[b] = [min(free, key=lambda s: len([1 for t in NEAR[s] if any(z is p for z, _ in g.at(t))])), b != "khan"]
            if not shoot and not g.at(r): p.army[a][0] = r
        elif not shoot:
            if x["kind"] == "unit": p.used.remove(c) if c in p.used else None; g.home(c)
            elif a != "khan": p.army[a][1] = True
            elif p.lives > 1: p.lives -= 1; g.n["standards"] += 1
    def options(g, p, c):
        x = CARDS[c]; mine = [c] if x["kind"] == "general" else list(p.army) 
        live = [q for q in g.players if q.army and q is not p]; tired = (p.used + p.hand).count("tired")
        for act, k in x["act"]:
            if act == "rest":
                hurt = [a for a in p.army if p.army[a][1]]; yield (1.1 * min(k, tired) if tired else 0) + (0 if tired else .1), lambda k=k: g.rest(p, k, None, c)
                for a in hurt: yield 5 if a == "khan" else 2.6, lambda a=a, k=k: g.rest(p, k, a, c)
            if act == "gain": yield 1.1 * k / (1 + p.silver / 8), lambda k=k: setattr(p, "silver", p.silver + k)
            for a in mine:
                if a not in p.army: continue
                r, hurt = p.army[a]; deck = g.place.get(r, [])
                if act in ("attack", "shoot") and a not in p.fought:
                    for q in live:
                        for b, (s, h) in q.army.items():
                            if s in NEAR[r] and b not in q.fought:
                                edge = x["S"] + k + (x["kind"] == "unit" and x["origin"] == p.origin(a)) - CARDS[b]["S"] - (MAP[s]["ground"] in ("mountain", "forest"))
                                yield (edge - 1.5) * 1.0 + (3.5 if h else 1.7) + (1.2 if act == "shoot" else 0) + (1 + 1.2 * (LIVES - q.lives)) * (b == "khan"), lambda a=a, q=q, b=b, k=k, s=act == "shoot": g.fight(p, a, c, k, q, b, s)
                if act == "buy" and deck: yield (2.4 if p.silver >= 2 else .3) + .3 * k - (len(p.draw + p.used + p.hand) > 16) * 2, lambda r=r, k=k, a=a: g.buy(p, r, k)
                if act == "force" and deck: yield 1.3 + .4 * (x["S"] + k - 4), lambda r=r, k=k, a=a: g.force(p, a, c, r, k)
                if act == "pillage" and deck: yield 1.8 * k / (1 + p.silver / 5), lambda r=r, k=k: g.pillage(p, r, k)
                if act == "move":
                    for s, hard in g.walk(p, a, k).items():
                        v = .5 * min(len(g.place.get(s, [])), 3) - .5 * min(len(deck), 3) - .9 * hard + random.random() * .5
                        foes = [(CARDS[b]["S"], h) for q in live for b, (t, h) in q.army.items() if t in NEAR[s]]
                        near = min((g.far(s, t) for q in live for t, _ in q.army.values()), default=9); now = min((g.far(r, t) for q in live for t, _ in q.army.values()), default=9)
                        yield v + (now - near) * (.15 + g.round * .05) * (-1.5 if hurt else -.3 if a == "khan" else 1) + .3 * len(foes) * (-2 if hurt else -1 if a == "khan" else 1), lambda a=a, s=s, h=hard: g.go(p, a, s, h)
    far_ = {}
    def far(g, a, b):
        if a not in g.far_:
            d = {a: 0}; todo = [a]
            for r in todo:
                for s in NEAR[r]:
                    if s not in d: d[s] = d[r] + 1; todo.append(s)
            g.far_[a] = d
        return g.far_[a].get(b, 9)
    def rest(g, p, k, a, c):
        if a: p.army[a][1] = False; k -= 1
        for _ in range(k):
            if "tired" in p.used: p.used.remove("tired")
            elif "tired" in p.hand: p.hand.remove("tired")
    def go(g, p, a, s, hard): p.army[a][0] = s; p.used += ["tired"] * hard; g.n["tired"] += hard
    def join(g, p, c, r):
        p.used.append(c)
        if CARDS[c]["kind"] == "general": p.army[c] = [r, False]
    def buy(g, p, r, k):
        v = g.place[r]; seen = [v.pop(0) for _ in range(min(k, len(v)))]; can = [c for c in seen if CARDS[c]["P"] <= p.silver]
        if can: c = max(can, key=lambda c: CARDS[c]["P"] + 1.5 * (CARDS[c]["kind"] == "general")); seen.remove(c); p.silver -= CARDS[c]["P"]; g.join(p, c, r); g.n["bought"] += 1
        v += seen
    def force(g, p, a, c, r, k):
        v = g.place[r]; t = v.pop(0); x = CARDS[c]; _, f = g.flip(p); other = CARDS[v[0]]["S"] if v else 0
        if v: v.append(v.pop(0))
        if x["S"] + k + f + (x["kind"] == "unit" and x["origin"] == p.origin(a)) > CARDS[t]["S"] + other: g.join(p, t, r); p.used.append("tired"); g.n["forced"] += 1
        else:
            v.append(t); g.n["resisted"] += 1; p.used.append("tired")
    def pillage(g, p, r, k):
        for _ in range(min(k, len(g.place[r]))): p.silver += max(1, CARDS[g.place[r].pop(0)]["P"]); g.n["pillaged"] += 1
    def play(g, most=MOST):
        while len([p for p in g.players if p.army]) > 1 and g.round < most:
            g.round += 1; live = [p for p in g.players if p.army]; bids = []
            for p in live: p.fought = set()
            for p in live:
                p.hand = [c for c in (p.take() for _ in range(4)) if c]
                if p.hand: c = max(p.hand, key=lambda c: CARDS[c]["B"] * .3 - max([v for v, _ in g.options(p, c)] or [0]) + (c == "tired") * 1); p.hand.remove(c); p.used.append(c); bids.append((CARDS[c]["B"], random.random(), p))
            for _, _, p in sorted(bids, key=lambda b: b[:2], reverse=True):
                while p.hand and p.army:
                    best = max(((v, i, c, f) for c in set(p.hand) for i, (v, f) in enumerate(g.options(p, c))), key=lambda q: q[0], default=None)
                    if not best or best[0] <= 0: p.used += p.hand; p.hand = []; break
                    v, i, c, f = best; p.hand.remove(c)
                    if c == "tired": g.n["rested"] += 1; continue
                    p.used.append(c); f()
                p.used += p.hand; p.hand = []
                if len([q for q in g.players if q.army]) < 2: break
            live = [p for p in g.players if p.army]
            if g.round >= CALL and len(live) > 1:         # the assembly: the khan with the fewest generals, then the smallest deck, loses a standard
                q = min(live, key=lambda p: (len(p.army), len(p.draw + p.used), random.random())); q.lives -= 1; g.n["shamed"] += 1
                if q.lives < 1:
                    q.out = g.round; q.army = {}
                    for z in q.draw + q.used:
                        if z != "khan": g.home(z)
                    q.draw, q.used = [], []
        return g
if __name__ == "__main__":
    games, players = int((sys.argv[1:2] or [1000])[0]), int((sys.argv[2:3] or [4])[0]); random.seed(SEED)
    wins, played, length, first, n, size = collections.Counter(), collections.Counter(), [], [], collections.Counter(), []; stuck = 0
    for _ in range(games):
        k = random.sample(PEOPLES, players); g = Game(k).play(); live = [p for p in g.players if p.army]; played.update(k); n += g.n; length.append(g.round)
        first.append(min([p.out for p in g.players if p.out] or [g.round])); size += [len(p.draw + p.used) for p in live]
        if len(live) == 1: wins[live[0].people] += 1
        else: stuck += 1
    q = lambda v: "/".join(str(round(x)) for x in st.quantiles(v, n=10)[::4])
    print(f"{players} players, {games} games. Rounds (short/usual/long): {q(length)}. First khan out in round: {q(first)}. Not over after {MOST} rounds: {stuck / games:.0%}")
    print("wins:", {k: f"{wins[k] / played[k]:.0%}" for k in PEOPLES}, "| winner's deck:", round(st.mean(size)), "cards"); print("in a game:", {k: round(v / games, 1) for k, v in n.items()})
