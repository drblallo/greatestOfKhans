"""Plays games of the first bot on this computer and prints what every experiment of src/experiments.rl says.

    python tools/experiments.py [games] [players] [configuration] [experiment ...]
    python tools/experiments.py 1000 4 two_khan_cards rounds peoples

Without a configuration, or with "normal", games start as usual. The website shows the same experiments as charts."""
import collections as C, re, statistics as st, subprocess, sys
from pathlib import Path
ROOT = Path(__file__).resolve().parents[1]; SEED = 500
HEAD = """import training
import bot
import experiments
import invariants
import rng

fun main() -> Int:
    let games = 0
    while games != @GAMES:
        let rng = make_rng(games + @SEED)
        let g : Game
@START
        let begin = g
        let moves : Vector<AnyGameAction>
        while !g.is_done():
            let copy = g
            let move : AnyGameAction
            let who = get_current_player(g)
            if who == -1:
                let shuffle : GameShuffleCards
                shuffle.luck.value = rng.randint(0, 64)
                move = shuffle
                if !(can apply(move, g)):
                    let cut : GameCutCards
                    cut.luck.value = shuffle.luck.value
                    move = cut
                if !(can apply(move, g)):
                    let deal : GameDealPeoples
                    deal.luck.value = shuffle.luck.value
                    move = deal
                if !(can apply(move, g)):
                    let draw : GameDrawCards
                    draw.luck.value = shuffle.luck.value
                    move = draw
            else:
                move = bot_warlord(copy, who, rng.randint(0, 1000))
            apply(move, g)
            moves.append(move)
        let i = 0
"""
TAIL = """        games = games + 1
    return 0
"""
FIELD = dict(Percentage="labels", Distribution="values", Heatmap="rows", PictureHeatmap="counts", WinRate="choices", Lines="names")
SHOW = dict(Percentage="@.labels.get(i) + \"|\"s + to_string(@.counts.get(i))", Distribution="to_string(@.values.get(i))", Heatmap="to_string(@.columns.get(i)) + \"|\"s + to_string(@.rows.get(i)) + \"|\"s + to_string(@.counts.get(i))",
            PictureHeatmap="to_string(@.xs.get(i)) + \"|\"s + to_string(@.ys.get(i)) + \"|\"s + @.names.get(i) + \"|\"s + to_string(@.counts.get(i))",
            WinRate="@.choices.get(i) + \"|\"s + to_string(@.wins.get(i))", Lines="@.names.get(i) + \"|\"s + to_string(@.xs.get(i)) + \"|\"s + to_string(@.ys.get(i))")
def summary(lines, only):
    D=C.defaultdict(list)
    for l in lines: n, k, *v = l.split("|"); D[n, k].append(v)
    for (n,k),v in D.items():
        if only and n not in only: continue
        print('##',n,len(v),end=': ')
        if k=='Percentage': c=C.Counter(x[0] for x in v); print(', '.join(f'{a} {b/len(v):.0%}' for a,b in c.most_common()))
        elif k=='WinRate':
            d=C.defaultdict(list); [d[a].append(float(w)) for a,w in v]; print('avg',f'{sum(float(w) for _,w in v)/len(v):.0%};',', '.join(f'{a} {st.mean(w):.0%} ({len(w)})' for a,w in sorted(d.items(),key=lambda z:-len(z[1]))))
        elif k=='Distribution': x=[float(a[0]) for a in v]; q=st.quantiles(x,n=10); print(f'mean {st.mean(x):.1f}, 10-50-90%: {q[0]:.0f} {q[4]:.0f} {q[8]:.0f}, max {max(x):.0f}')
        elif k=='Heatmap':
            d=C.Counter(); [d.update({(int(a),int(b)):float(w)}) for a,b,w in v]; t=sum(d.values()); print(len(d),'cells, top',[(c,f'{w/t:.0%}') for c,w in d.most_common(6)])
        elif k=='PictureHeatmap':
            names={(x,y):n for x,y,n,_ in v if n}; d=C.Counter(); [d.update({(x,y):float(w)}) for x,y,_,w in v]; t=sum(d.values()); print(len(names),'places,',sum(p not in names for p in d),'without a name, top',', '.join(f'{names.get(p,p)} {w/t:.0%}' for p,w in d.most_common(8)),'; never',', '.join(names[p] for p in names if not d[p]) or '-')
        else:
            d=C.defaultdict(list); [d[a,int(float(x))].append(float(y)) for a,x,y in v]; print()
            for name in sorted({a for a,_ in d}): print('   ',name,[(r,round(st.mean(d[name,r]),1)) for r in (1,3,5,8,12,16,20,25) if d.get((name,r))])

if __name__ == "__main__":
    games, players, start = (sys.argv[1:4] + [200, 4, "normal"][len(sys.argv[1:4]):]); only = set(sys.argv[4:]); body = ""
    for name, kind in re.findall(r"^fun experiment_(\w+)\(.*-> (\w+):", (ROOT / "src/experiments.rl").read_text(encoding="utf-8"), re.M):
        if not only or name in only: body += f'        let r_{name} = experiment_{name}(g, moves, begin)\n        i = 0\n        while i != r_{name}.{FIELD[kind]}.size():\n            print("{name}|{kind}|"s + {SHOW[kind].replace("@", "r_" + name)})\n            i = i + 1\n'
    first = f"        g = play()\n        let players : BInt<3, 5>\n        players.value = {int(players)}\n        g.set_players_count(players)" if start == "normal" else f"        g = configure_{start}(rng, {int(players)})"
    out = ROOT / "build" / f"experiments-{players}-{start}"; file = out.with_suffix(".rl"); out.parent.mkdir(exist_ok=True)
    file.write_text(HEAD.replace("@GAMES", str(int(games))).replace("@SEED", str(SEED)).replace("@START", first) + body + TAIL, encoding="utf-8")
    made = subprocess.run([ROOT / ".venv/bin/rlc", file, "-i", ROOT / "src", "-i", ROOT / "tests", "-i", ROOT / "tools/site", "-O2", "-o", out], capture_output=True, text=True, env={"PATH": f"{ROOT}/.venv/bin:/usr/bin:/bin"})
    if made.returncode: sys.exit(made.stdout + made.stderr)
    print(f"{games} games, {players} players, start: {start}"); summary(subprocess.run([out], capture_output=True, text=True, check=True).stdout.splitlines(), only)
