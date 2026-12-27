"""People, horses and land for the cards, drawn from code in the manner of the map: ink lines and mineral colours on silk.
No portrait of any of these people from their lifetime was found, so every face is invented."""
import math, random
import numpy as np

INK = "#33220f"; SKIN = ("#e0b78c", "#d8aa7c", "#cd9c6e"); FUR = "#6a4a2c"; IRON = "#6d757a"; GOLD = "#c8962e"; FELT = "#efe3c6"; HAIR = "#2a2019"
HORSES = dict(k="#3b322c", b="#8a5530", c="#b98246", w="#e6dcc6")
R = random.uniform
n = lambda v: f"{v:.1f}".rstrip("0").rstrip(".")
out = []
def add(s): out.append(s)
def shade(c, k):
    """k < 1 darkens, k > 1 lightens."""
    v = [int(c[i:i + 2], 16) for i in (1, 3, 5)]; v = [q * k if k <= 1 else q + (255 - q) * (k - 1) for q in v]
    return "#" + "".join(f"{int(min(max(q, 0), 255)):02x}" for q in v)
def path(d, fill="none", stroke=None, w=1, extra=""):
    add(f'<path d="{d}" fill="{fill}"' + (f' stroke="{stroke}" stroke-width="{n(w)}"' if stroke else "") + (" " + extra if extra else "") + "/>")
def smooth(p, close=False):
    """A curve through all points."""
    p = [tuple(q) for q in p]; q = [p[-1], *p, p[0], p[1]] if close else [p[0], *p, p[-1]]
    d = f"M{n(p[0][0])} {n(p[0][1])}"
    for i in range(1, len(q) - 2):
        a, b, c, e = q[i - 1:i + 3]
        d += "C" + " ".join(n(v) for v in (b[0] + (c[0] - a[0]) / 6, b[1] + (c[1] - a[1]) / 6, c[0] - (e[0] - b[0]) / 6, c[1] - (e[1] - b[1]) / 6, *c))
    return d + ("Z" if close else "")
def poly(p, close=True): return "M" + "L".join(f"{n(a)} {n(b)}" for a, b in p) + ("Z" if close else "")
def blob(p, fill, w=1.6, extra=""): path(smooth(p, True), fill, INK, w, extra)
def line(p, w=1.4, c=INK, op=1): path(smooth(p), "none", c, w, f'stroke-linecap="round" opacity="{op}"')
def oval(x, y, a, b, fill, w=0, extra=""): add(f'<ellipse cx="{n(x)}" cy="{n(y)}" rx="{n(a)}" ry="{n(b)}" fill="{fill}"' + (f' stroke="{INK}" stroke-width="{w}"' if w else "") + f" {extra}/>")
def limb(pts, widths, fill, w=1.5):
    """A tapering arm or leg along a bent line."""
    p = np.array(pts, float); t = np.linspace(0, len(p) - 1, 4 * len(p) - 3)
    c = np.column_stack([np.interp(t, range(len(p)), p[:, k]) for k in (0, 1)]); ws = np.interp(t, range(len(p)), widths)
    g = np.gradient(c, axis=0); g /= np.linalg.norm(g, axis=1)[:, None]; m = np.column_stack([-g[:, 1], g[:, 0]]) * ws[:, None] / 2
    path(poly([*(c + m), *(c - m)[::-1]]), fill, INK, w, 'stroke-linejoin="round"')
def group(x, y, s=1, flip=False, extra=""): add(f'<g transform="translate({n(x)} {n(y)}) scale({n(-s) if flip else f"{s:.3f}"} {s:.3f})" {extra}>')
def end(): add("</g>")
def scales(d, op=.9): path(d, "url(#lamellar)", INK, 1.6, f'opacity="{op}"')

# ------------------------------------------------------------------ land
def hill(cx, base, w, h, tone, sharp=1.9):
    us = np.linspace(-1, 1, 25); a, b, k = R(-.2, .2), R(.25, .5) * random.choice((-1, 1)), R(.45, .75)
    f = np.maximum(np.exp(-(np.abs(us - a) / .36) ** sharp), k * np.exp(-(np.abs(us - b) / .3) ** 2)) + np.array([R(-.02, .02) for _ in us])
    f = np.maximum(f, 0) * np.clip((1 - np.abs(us)) * 4, 0, 1); F = lambda u: float(np.interp(u, us, f)); at = lambda u, v: (cx + w * u, base - h * v)
    crest = [at(u, v) for u, v in zip(us, f)]
    path(smooth(crest) + "Z", f"url(#h-{tone})")
    if tone == "far": return
    for u0, reach in ((a, .5), (b, .35)):
        for sg in (-1, 1):
            for q in range(4):
                far = reach * (q + R(.3, .8)) / 4; p = [(u0 + sg * far * t ** .7, F(u0) * (.95 - t * .75)) for t in np.linspace(.05, R(.6, .95), 6)]
                p = [at(u, v) for u, v in p if .04 < v < F(u) * .95]
                if len(p) > 2: line(p, R(.6, 1.3), INK, .4)
    line(crest[1:-1], 1.5, INK, .8)
    for _ in range(26): u = R(-.7, .7); path(f"M{n(at(u, 0)[0])} {n(at(u, F(u))[1] - 1)}h.1", "none", "#1c2b1e", R(3, 5.5), 'stroke-linecap="round" opacity=".75"')
def pine(x, y, s):
    group(x, y, s, random.random() < .5); path("M-5 0C-3 -40 -6 -90 -1 -150L4 -150C4 -90 4 -40 7 0Z", "#8a5a34", INK, 1.4)
    for k in range(7):
        yy = -58 - k * 16; sg = 1 if k % 2 else -1; m = (62 - k * 6) * R(.85, 1.1); q = [(0, yy + 8), (sg * m * .5, yy - 2), (sg * m, yy + 5)]; line(q, 2.4, "#4a321c")
        for t in (.45, .75, 1.02):
            a, b = sg * m * t, yy - 1 + 5 * t; path(f"M{n(a-19)} {n(b+4)}C{n(a-14)} {n(b-13)} {n(a+14)} {n(b-13)} {n(a+19)} {n(b+4)}Q{n(a)} {n(b)} {n(a-19)} {n(b+4)}Z", random.choice(("#2f5140", "#3a6047", "#2a4a48")), INK, .9)
            path("".join(f"M{n(a)} {n(b+2)}l{n(15*math.sin(w))} {n(-12*math.cos(w))}" for w in np.linspace(-1.3, 1.3, 7)), "none", "#172a20", .8, 'opacity=".6"')
    blob([(-20, -148), (0, -168), (22, -148), (0, -143)], "#2f5140", 1); end()
def grass(x, y): path(f"M{n(x)} {n(y)}q-3 -9 -8 -12M{n(x)} {n(y)}q0 -10 1 -16M{n(x)} {n(y)}q3 -8 9 -11", "none", "#4e5a2c", 1.5, 'stroke-linecap="round" opacity=".75"')
def land(kind, W, H, night=False, low=False):
    """The ground of the region where the card is met. Returns the height of the foreground."""
    add(f'<rect width="{W}" height="{H}" fill="url(#sky{"-night" if night else ""})"/>')
    if night: oval(W * .82, 62, 26, 26, "#f3e7bf", 0); oval(W * .82, 62, 44, 44, "#f3e7bf", 0, 'opacity=".18"')
    y = H * (.6 if low else .66)
    for x in np.linspace(-20, W + 20, 5): hill(x + R(-30, 30), y + 8, R(95, 150), R(60, 110) * (1.25 if kind == "mountain" else .7), "far")
    if kind == "mountain":
        for x, h, t in ((W * .1, 200, "blue"), (W * .93, 220, "green"), (W * .32, 120, "green"), (W * .72, 130, "blue")): hill(x, y + 14, R(95, 130), h * R(.85, 1.1), t)
    elif kind == "desert":
        for x, h in ((W * .1, 50), (W * .85, 64), (W * .5, 34)): hill(x, y + 12, R(130, 190), h, "sand", 1.5)
    else:
        for x, h, t in ((W * .04, 90, "green"), (W * .97, 105, "blue"), (W * .75, 48, "green")): hill(x, y + 12, R(90, 140), h * R(.85, 1.15), t)
    path(f"M0 {n(y)}Q{n(W*.3)} {n(y-14)} {n(W*.6)} {n(y+3)}T{W} {n(y-4)}V{H}H0Z", "url(#ground)" if kind != "desert" else "url(#dune)")
    if kind == "forest":
        for x in (W * .05, W * .17, W * .84, W * .95): pine(x + R(-8, 8), y + R(18, 42), R(1.05, 1.5))
    for _ in range(16 if kind != "desert" else 4): grass(R(10, W - 10), R(y + 22, H - 8))
    return y

# ------------------------------------------------------------------ things
def ger(x, y, s, gold=False):
    c, t = ("#dfb044", "#8a2f23") if gold else (FELT, "#31508a"); group(x, y, s)
    path("M-70 0L-70 -46Q0 -56 70 -46L70 0Q0 9 -70 0Z", c, INK, 1.8); path("M-78 -44Q-50 -78 -16 -88L16 -88Q50 -78 78 -44Q0 -56 -78 -44Z", shade(c, .93), INK, 1.8); path("M-18 -86Q0 -96 18 -86L14 -93Q0 -101 -14 -93Z", "#8a5a34", INK, 1.3)
    for a in (-46, -20, 20, 46): line([(a * .32, -88), (a, -51)], 1, INK, .55)
    path("M-70 -20Q0 -30 70 -20", "none", t, 5); path("M-15 2V-40H15V2Z", "#8a2f23", INK, 1.6); path("M0 2V-40", "none", INK, 1); end()
def banner(x, y, h, c, horse_tail=False):
    limb([(x, y), (x, y - h)], [5, 4], "#8a5a34", 1.2); path(f"M{n(x)} {n(y-h-20)}l6 20h-12Z", IRON, INK, 1.2)
    if horse_tail:
        oval(x, y - h + 6, 15, 5, GOLD, 1.3)
        for a in np.linspace(-13, 13, 9): line([(x + a, y - h + 8), (x + a * 1.3, y - h + 45), (x + a * 1.05 + R(-3, 3), y - h + 84 + R(-8, 8))], 3, "#ece2cc" if horse_tail == "white" else HAIR); 
    else:
        path(f"M{n(x)} {n(y-h+4)}q30 -14 56 2t44 -4l-13 22l13 24q-24 10 -46 2t-54 4Z", c, INK, 1.6); path(f"M{n(x+4)} {n(y-h+14)}q28 -12 52 2t28 -3M{n(x+4)} {n(y-h+42)}q28 -12 52 2t28 -3", "none", GOLD, 2)
def city_wall(x0, x1, y, h):
    path(f"M{x0-9} {y}L{x0} {y-h}H{x1}L{x1+9} {y}Z", "#c9ab7c", INK, 1.8)
    for k, yy in enumerate(np.arange(y - h + 16, y, 15)): line([(x0 - 2, yy), (x1 + 2, yy)], .9, INK, .4)
    for a in np.arange(x0, x1 - 8, 25): path(f"M{n(a)} {y-h}v-14h14v14Z", "#c9ab7c", INK, 1.5)
def stockade(x0, x1, y, h):
    for a in np.arange(x0, x1, 17): t = R(-5, 5); path(f"M{n(a)} {y}V{n(y-h+t)}l8 -14l8 14V{y}Z", random.choice(("#9a6b3f", "#8a5a34", "#a67a4c")), INK, 1.4)
    for k in (.3, .72): path(f"M{x0-4} {n(y-h*k)}H{x1+4}", "none", "#5a3b20", 5)

# ------------------------------------------------------------------ horses and camels, facing right, hooves at 0
def horse(coat, pose="gallop", cloth=None, barding=False, bridle=True):
    c, dk = HORSES[coat], shade(HORSES[coat], .72); hoof, mane = "#2a2019", "#2a2019" if coat != "w" else "#a99c84"
    legs = dict(gallop=(((44, -58), (78, -46), (104, -30), (112, -26)), ((36, -56), (62, -36), (90, -14), (98, -9)), ((-46, -66), (-66, -42), (-94, -26), (-104, -20)), ((-40, -60), (-52, -34), (-78, -10), (-88, -5))),
                walk=(((42, -58), (58, -36), (52, -10), (56, 0)), ((34, -56), (34, -28), (30, -8), (32, 0)), ((-48, -66), (-40, -38), (-46, -10), (-42, 0)), ((-42, -62), (-58, -36), (-66, -10), (-64, 0))))[pose]
    for i in (0, 2): limb(legs[i], [21 if i else 17, 11, 7.5, 9], dk); limb([legs[i][3], (legs[i][3][0] + 4, legs[i][3][1] + 4)], [10, 12], hoof, 1)
    line([(-60, -88), (-84, -94 if pose == "gallop" else -76), (-108 if pose == "gallop" else -80, -78 if pose == "gallop" else -40), (-124 if pose == "gallop" else -84, -70 if pose == "gallop" else -22)], 11, mane); line([(-60, -88), (-82, -86), (-104 if pose == "gallop" else -74, -66 if pose == "gallop" else -34)], 7, mane)
    for i in (1, 3): limb(legs[i], [23 if i == 3 else 18, 12, 8, 9.5], c); limb([legs[i][3], (legs[i][3][0] + 4, legs[i][3][1] + 4)], [10, 12], hoof, 1)
    body = [(50, -78), (40, -56), (12, -46), (-20, -48), (-46, -56), (-62, -74), (-58, -94), (-38, -101), (-10, -96), (14, -100), (32, -116), (46, -138), (58, -150), (63, -158), (68, -148), (78, -139), (91, -121), (96, -113), (92, -106), (82, -108), (70, -117), (62, -112), (57, -96)]
    path(smooth(body, True), c, INK, 1.8); path(smooth([(46, -66), (12, -50), (-24, -52), (-54, -66), (-30, -58), (10, -60)], True), INK, extra='opacity=".16"')
    line([(36, -100), (40, -84), (34, -68)], 1.2, INK, .5); line([(-30, -88), (-36, -72), (-28, -56)], 1.2, INK, .5); line([(68, -118), (66, -126), (70, -134)], 1.1, INK, .6)
    for t in np.linspace(0, 1, 12): a, b = 15 + 43 * t, -101 - 51 * t; line([(a, b), (a - 8 + R(-2, 2), b + 5), (a - 7 + R(-3, 3), b + 19)], 3.2, mane)
    line([(62, -154), (70, -146), (74, -138)], 3.4, mane)
    oval(75, -133, 2.6, 2, HAIR); oval(75.6, -133.6, .8, .7, "#fff"); oval(91, -113, 1.5, 1.8, HAIR); line([(94, -108), (87, -109)], 1.1)
    if barding:
        scales(smooth([(56, -98), (54, -60), (20, -40), (-28, -40), (-60, -48), (-66, -80), (-50, -101), (-10, -99), (16, -103), (34, -120), (46, -138), (62, -116)], True)); path(smooth([(62, -156), (70, -152), (92, -122), (84, -116), (70, -126)], True), IRON, INK, 1.4); oval(75, -134, 3, 2.4, HAIR)
    if bridle:
        line([(80, -139), (73, -119)], 2.2, "#8a2f23"); line([(66, -150), (72, -118)], 2, "#8a2f23"); line([(72, -119), (48, -112), (26, -110)], 1.8, "#8a2f23")
        if cloth: line([(-30, -90), (-52, -82), (-64, -80)], 2.4, "#8a2f23"); line([(24, -92), (42, -84), (54, -86)], 2.4, "#8a2f23"); oval(44, -82, 3.4, 3.4, GOLD, 1)
    if cloth: path(smooth([(-26, -99), (18, -101), (22, -74), (16, -62), (-22, -64), (-29, -78)], True), cloth, INK, 1.5); path(smooth([(-22, -96), (14, -98), (17, -76), (12, -67), (-18, -69), (-24, -80)], True), "none", GOLD, 1.7); path("M-22 -99Q-4 -90 14 -101L16 -108Q-2 -100 -20 -108Z", "#6a3b1e", INK, 1.4)
def camel(c="#a87c4c"):
    dk = shade(c, .78)
    for p in (((40, -62), (48, -34), (44, 0)), ((-42, -66), (-34, -34), (-40, 0))): limb(p, [18, 10, 9], dk)
    for p in (((32, -60), (26, -34), (32, 0)), ((-48, -66), (-56, -34), (-50, 0))): limb(p, [21, 11, 10], c); oval(p[2][0] + 3, 0, 8, 4, dk, 1.2)
    body = [(56, -84), (44, -60), (0, -52), (-44, -58), (-62, -80), (-54, -100), (-40, -108), (-32, -138), (-20, -136), (-8, -108), (8, -108), (16, -138), (30, -136), (38, -106), (58, -92), (72, -108), (76, -138), (86, -152), (100, -152), (114, -144), (113, -135), (98, -133), (92, -120), (86, -90), (72, -78)]
    path(smooth(body, True), c, INK, 1.9)
    for x0 in (-26, 23): 
        for a in np.linspace(-7, 7, 6): line([(x0 + a, -134), (x0 + a * 1.3 - 2, -118)], 2, "#5e4024", .8)
    for t in np.linspace(0, 1, 8): line([(60 + 18 * t, -80 - 12 * t), (62 + 16 * t, -64 - 16 * t)], 2.4, "#5e4024", .8)
    oval(98, -146, 2.4, 2, HAIR); line([(112, -139), (104, -139)], 1.1); line([(-62, -86), (-72, -72), (-70, -58)], 4, dk); line([(90, -152), (86, -159)], 3, dk)
def falcon(x, y, s=1):
    group(x, y, s); path("M-2 6L-14 34L-4 30Z", "#d9d0bd", INK, 1.2); path(smooth([(2, -26), (12, -14), (10, 8), (-1, 16), (-12, 4), (-10, -14)], True), "#f3ecdc", INK, 1.5)
    path(smooth([(-6, -14), (-12, 2), (-8, 22), (-1, 8)], True), "#d9d0bd", INK, 1.1); oval(3, -25, 8, 8, "#f3ecdc", 1.4); path("M10 -27q7 2 3 8l-4 -3Z", "#5b5148", INK, .9); oval(5, -27, 1.8, 1.8, HAIR)
    for a, b in ((-2, -6), (4, -2), (2, 5), (6, -10)): line([(a, b), (a + 1, b + 3)], 1.2, "#7a6a55")
    end()

# ------------------------------------------------------------------ small people, facing right
def head(x, y, hat, skin, beard=True):
    group(x, y); path(smooth([(-9, -14), (6, -16), (10, -8), (13.5, -2), (10, 1), (9, 7), (2, 11), (-7, 7), (-11, -3)], True), skin, INK, 1.4)
    line([(4, -5), (8.500, -5.5)], 1.7); line([(3, -9), (9, -9)], 1.2); line([(6, 4), (10, 4)], 1.1); oval(-5, -1, 2.4, 3.6, shade(skin, .9), .9)
    if beard: path("M3 10Q9 12 10 6L8 17Q3 16 3 10Z", HAIR); line([(5, 2.5), (10, 2.8)], 1.4, HAIR)
    def lp(x_): path(f"M{x_} -4q-6 8 -1 14q6 2 5 -7", "none", HAIR, 2.8)
    if hat in ("loops", "fur", "felt"): lp(-9)
    if hat == "loops": path(smooth([(-11, -3), (-10, -14), (0, -18), (8, -14), (4, -12), (-4, -11), (-6, -4)], True), HAIR, INK, 1)
    elif hat == "fur": path(smooth([(-10, -16), (-6, -28), (2, -34), (8, -26), (10, -16)], True), "#8a2f23", INK, 1.4); path(smooth([(-14, -8), (-13, -18), (0, -20), (13, -17), (12, -10), (0, -12), (-6, -9), (-9, -4)], True), FUR, INK, 1.4)
    elif hat == "felt": path(smooth([(-9, -14), (-4, -27), (1, -38), (5, -27), (9, -14)], True), FELT, INK, 1.4); path(smooth([(-16, -11), (-8, -18), (8, -18), (17, -12), (8, -11), (-8, -9)], True), FELT, INK, 1.4)
    elif hat == "helmet": path("M-14 -4Q-13 6 -8 12L-1 9L-4 -8Z", "url(#lamellar)", INK, 1.2); path("M-12 -8Q-12 -25 -1 -31Q11 -25 12 -9Q0 -13 -12 -8Z", IRON, INK, 1.5); path("M-1 -31V-40", "none", INK, 2); path("M-1 -39q-10 -2 -14 6q8 -1 14 0Z", "#8a2f23", INK, 1)
    elif hat == "hood": path(smooth([(-12, 9), (-15, -8), (-8, -22), (4, -22), (11, -13), (4, -12), (-3, -4), (-3, 9)], True), "#8d7350", INK, 1.5); path(smooth([(9, -15), (2, -12), (-4, -3), (-4, 9)]), "none", "#4d3720", 4)
    elif hat == "wrap": path(smooth([(-12, -6), (-12, -18), (-2, -24), (9, -19), (10, -11), (-2, -11)], True), "#2f3440", INK, 1.4); path("M-11 -12q-9 0 -13 9l5 1q3 -5 9 -6Z", "#2f3440", INK, 1)
    elif hat == "jurchen": path(smooth([(-11, -2), (-11, -12), (-5, -16), (-4, -8), (-7, 0)], True), HAIR); line([(-9, -2), (-16, 10), (-15, 24)], 3.6, HAIR); oval(-6, 5, 2.4, 2.4, "none", 1.4, f'style="stroke:{GOLD}"')
    elif hat == "khitan": path("M-5 -16q-8 5 -7 14q0 10 5 17q4 -8 2 -15q0 -8 4 -14Z", HAIR, INK, 1); path("M6 -15q5 3 6 9", "none", HAIR, 2.6)
    elif hat == "straw": path("M-20 -8Q0 -16 20 -8L2 -28Q0 -30 -2 -28Z", "#cfae5e", INK, 1.4); line([(-10, -13), (0, -28), (10, -13)], .8)
    elif hat == "flower": path("M-11 -8Q-11 -23 0 -25Q11 -23 11 -10Q0 -14 -11 -8Z", "#31508a", INK, 1.4); [oval(a, b, 3, 3, q, .8) for a, b, q in ((-6, -21, "#d86f5a"), (0, -26, "#f0d9a0"), (6, -21, "#d86f5a"), (-9, -13, "#f0d9a0"))]
    end()
def bow(x, y, s=1, drawn=True):
    k = 24 if drawn else 6
    path(smooth([(x - 6, y - 46 * s), (x - 8, y - 37 * s), (x + 9, y - 20 * s), (x + 4, y), (x + 9, y + 20 * s), (x - 8, y + 37 * s), (x - 6, y + 46 * s)]), "none", INK, 5.4, 'stroke-linecap="round"'); path(smooth([(x - 6, y - 46 * s), (x - 8, y - 37 * s), (x + 9, y - 20 * s), (x + 4, y), (x + 9, y + 20 * s), (x - 8, y + 37 * s), (x - 6, y + 46 * s)]), "none", "#a5552b", 2.8, 'stroke-linecap="round"')
    path(f"M{n(x-7)} {n(y-40*s)}L{n(x-8-k)} {n(y)}L{n(x-7)} {n(y+40*s)}", "none", INK, 1)
    if drawn: path(f"M{n(x-8-k)} {n(y)}H{n(x+22)}", "none", "#6a4524", 2.2); path(f"M{n(x+20)} {n(y-4)}l13 4l-13 4Z", IRON, INK, .9); path(f"M{n(x-7-k)} {n(y)}l-6 -5h12l6 5l-6 5h-12Z", "#f3ecdc", INK, .8)
def upper(robe, hat, weapon, armour, skin):
    """Body above the hips, which are at 0,0. Used by riders and by people on foot."""
    dk = shade(robe, .75); sh = (4, -44); arm = lambda p, c=robe: limb(p, [14, 11, 8], c)
    if weapon in ("lance", "spear", "bow", "crossbow", "lasso", "spade"): arm(dict(lance=(sh, (24, -26), (42, -24)), spear=(sh, (20, -30), (30, -38)), bow=(sh, (24, -48), (46, -50)), crossbow=(sh, (26, -38), (44, -42)), lasso=(sh, (24, -34), (40, -42)), spade=(sh, (22, -22), (30, -14)))[weapon], dk)
    if weapon == "bow" or hat == "loops": path("M-24 -34l14 -8l12 34l-13 6Z", "#7a4a26", INK, 1.4); [line([(-20 + a, -38 - a * .4), (-26 + a, -56 - a * .4)], 1.5) or path(f"M{n(-26+a)} {n(-56-a*.4)}l-4 -6l6 -1l3 6Z", "#f3ecdc", INK, .7) for a in (0, 4, 8)]
    torso = [(-13, 4), (-15, -22), (-10, -46), (2, -52), (13, -44), (14, -22), (13, 4)]
    path(smooth(torso, True), robe, INK, 1.7)
    if armour: scales(smooth([(-13, 0), (-14, -22), (-10, -44), (2, -47), (12, -42), (13, -22), (12, 0)], True)); 
    else: line([(3, -51), (8, -36), (-4, -14), (-5, 2)], 3.2, FELT); line([(3, -51), (8, -36), (-4, -14), (-5, 2)], .9)
    path("M-14 -9Q0 -4 14 -9V-3Q0 2 -14 -3Z", "#6a3b1e", INK, 1.1); oval(6, -5, 2.6, 2.6, GOLD, .8)
    head(3, -62, hat, skin, weapon != "falcon")
    hand = lambda x, y: oval(x, y, 4.6, 4.2, skin, 1.2)
    if weapon == "lance": path("M-70 -20L132 -34", "none", INK, 5.6); path("M-70 -20L132 -34", "none", "#a87443", 3.2); path("M130 -39l28 3l-27 8Z", IRON, INK, 1.4); path("M118 -33q-4 14 4 20q6 -8 6 -20Z", "#8a2f23", INK, 1); arm((sh, (-8, -24), (8, -24))); hand(10, -25); hand(43, -28)
    elif weapon in ("spear", "spade"):
        a, b = ((31, 60), (29, -96)) if weapon == "spear" else ((46, 40), (4, -58))
        path(poly([a, b], False), "none", INK, 5.4); path(poly([a, b], False), "none", "#a87443", 3)
        if weapon == "spear": path("M23 -95L29 -122L35 -95L29 -90Z", IRON, INK, 1.4); path("M24 -90q5 5 10 0l2 15q-7 6 -14 0Z", "#8a2f23", INK, 1)
        else: path("M38 32l14 10l10 16q-16 2 -26 -14Z", IRON, INK, 1.4)
        arm((sh, (10, -20), (30, -26))) if weapon == "spear" else arm((sh, (12, -34), (14, -36))); hand(30, -27) if weapon == "spear" else hand(16, -36); hand(31, -40) if weapon == "spear" else hand(34, 8)
    elif weapon == "bow": bow(50, -50); arm((sh, (-14, -46), (14, -51))); hand(17, -51); hand(50, -50)
    elif weapon == "crossbow":
        path("M4 -40L68 -46L69 -41L6 -33Z", "#8a5a34", INK, 1.4); path(smooth([(54, -80), (66, -66), (64, -44), (68, -22), (58, -8)]), "none", INK, 5.4); path(smooth([(54, -80), (66, -66), (64, -44), (68, -22), (58, -8)]), "none", "#a5552b", 3); path("M54 -80L28 -42L58 -8", "none", INK, 1); path("M28 -42L84 -47", "none", INK, 2); arm((sh, (-4, -26), (16, -34))); hand(18, -34); hand(46, -39)
    elif weapon == "sword": path(smooth([(24, -76), (42, -96), (54, -122), (60, -124), (52, -96), (30, -72)], True), "#c3cacd", INK, 1.5); path("M18 -80l14 11", "none", GOLD, 4); arm((sh, (18, -58), (22, -72))); hand(23, -73)
    elif weapon == "lasso": path("M-10 -16L112 -92", "none", INK, 5); path("M-10 -16L112 -92", "none", "#a87443", 2.8); path(smooth([(112, -92), (142, -104), (150, -86), (132, -72), (112, -84), (86, -76)]), "none", INK, 1.8); arm((sh, (0, -24), (14, -30))); hand(15, -31); hand(41, -48)
    elif weapon == "falcon": arm((sh, (22, -36), (44, -44))); limb([(38, -42), (52, -48)], [12, 11], "#6a3b1e"); falcon(50, -70, .95)
    else: arm((sh, (12, -26), (26, -22))); hand(28, -22)
def rider(x, y, s, o, i=0, pale=False):
    group(x, y, s, extra='opacity=".93"' if pale else ""); robe = o.get("robe", "#2f6b6a"); horse(o.get("horse", "b"), "walk" if o.get("weapon") in ("falcon", "spear") else "gallop", shade(robe, .85), "barding" in o)
    lift = -3; limb([(-8, -100), (18, -86), (12, -56)], [21, 17, 11], robe); limb([(13, -62), (12, -50), (25, -46)], [12, 11, 8], "#4a2f1c"); path("M8 -44h18", "none", INK, 2.6); path("M12 -78L16 -48", "none", INK, 1.2)
    if "armour" in o: scales(smooth([(-16, -106), (10, -106), (24, -84), (14, -72), (-14, -84)], True))
    else: path(smooth([(-17, -106), (10, -106), (22, -88), (12, -76), (-18, -84)], True), robe, INK, 1.5)
    group(-3, -101 + lift); upper(robe, o["hat"], o["weapon"], "armour" in o, random.choice(SKIN)); end(); end()
def walker(x, y, s, o, pale=False):
    group(x, y, s, extra='opacity=".93"' if pale else ""); robe = o.get("robe", "#2f6b6a"); t = R(-3, 3); oval(2, 1, 27, 5, INK, 0, 'opacity=".2"')
    for p in (((-5, -46), (-10, -24), (-13 + t, -4)), ((6, -46), (12, -26), (12 + t, -4))): limb(p, [15, 12, 10], shade(robe, .6) if "armour" in o else "#8d7350"); limb([(p[2][0], -12), (p[2][0], -3), (p[2][0] + 10, -1)], [12, 11, 7], "#4a2f1c", 1.3)
    path(smooth([(-13, -64), (13, -64), (20, -26), (8, -21), (-6, -21), (-19, -26)], True), robe, INK, 1.6); line([(-2, -58), (0, -40), (-2, -23)], 1.1, INK, .7); line([(8, -56), (12, -40), (12, -24)], 1, INK, .5)
    if "armour" in o: scales(smooth([(-14, -62), (13, -62), (18, -34), (-17, -34)], True))
    group(0, -62); upper(robe, o["hat"], o["weapon"], "armour" in o, random.choice(SKIN)); end(); end()

# ------------------------------------------------------------------ the picture on a unit card
def scene(o, kind, W, H, colour):
    night = "night" in o; big = {"peak": "mountain", "pines": "forest"}; kind = next((big[k] for k in big if k in o), kind)
    y = land(kind, W, H, night); g = H - 22; o.setdefault("robe", colour)
    if "ger" in o: ger(W * .72, y + 40, 1.5)
    if "goldger" in o: ger(W * .5, y + 34, 2, True)
    if "wall" in o: city_wall(-20, int(W + 20), int(y + 34), 100)
    if "banner" in o: banner(W * .24, g - 40, 250, colour)
    if "storm" in o: storm(W, H, y, o); return
    if "khan" in o:                        # no face: the warlords have no names yet
        ger(W * .5, y + 62, 2.6, True); [banner(W * a, g, h, colour, "white") for a, h in ((.12, 235), (.88, 235))]
        for x, f in ((W * .26, False), (W * .74, True)): group(x, g, 1.35, f); walker(0, 0, 1, dict(o, hat="helmet", weapon="spear", armour="")); end()
        return
    if "tired" in o:
        group(W * .55, g - 6, 1.75); horse("c", "walk", "#6a5a48"); end(); group(W * .2, g, 1.5); walker(0, 0, 1, dict(o, hat="fur", weapon="", robe="#6a5a48")); end(); return
    if "smith" in o:
        path(smooth([(W*.2, g-30), (W*.22, g-88), (W*.31, g-100), (W*.36, g-74), (W*.36, g-30)], True), "#8d7350", INK, 2); path(smooth([(W*.235, g-34), (W*.27, g-72), (W*.29, g-52), (W*.31, g-84), (W*.33, g-34)], True), "#d9682c", "#8a2f23", 2)
        path(smooth([(W*.37, g-52), (W*.44, g-76), (W*.54, g-70), (W*.54, g-32), (W*.44, g-30)], True), "#6a3b1e", INK, 2); [line([(W*(.44+q), g-73), (W*(.445+q), g-52), (W*(.44+q), g-32)], 1.4) for q in (0, .025, .05, .075)]; path(f"M{n(W*.54)} {n(g-54)}h34", "none", "#8a5a34", 7)
        walker(W * .64, g, 1.45, dict(o, hat="felt", weapon="", robe="#5a4632")); path(f"M{n(W*.76)} {g}l8 -36h-14v-14h70q-6 16 -30 16l6 34Z", IRON, INK, 2); walker(W * .95, g - 4, 1.4, dict(o, hat="loops", weapon="sword")) if False else None
        group(W * .93, g - 2, 1.45, True); walker(0, 0, 1, dict(o, hat="loops", weapon="hammer")); path("M26 -84L46 -112", "none", "#8a5a34", 5); path("M36 -122l22 14l-7 10l-22 -14Z", IRON, INK, 1.5); end(); return
    if "horses" in o:
        for x, yy, s, c in sorted(((W*.24, g-52, 1.05, "w"), (W*.7, g-62, 1.0, "k"), (W*.52, g-22, 1.25, "b"), (W*.86, g-8, 1.2, "c")), key=lambda q: q[1]): group(x, yy, s); horse(c, "gallop" if "herder" not in o else "walk", None, False, False); end()
        if "herder" in o: rider(W * .2, g + 2, 1.25, dict(o, hat="khitan", weapon="lasso", horse="b"))
        return
    if "cart" in o:
        group(W * .7, g - 6, 1.4); camel("#4d3a2b"); end(); line([(W*.34, g-72), (W*.6, g-92)], 6, "#6a3b1e"); path(f"M{n(W*.07)} {n(g-62)}H{n(W*.42)}l-6 16H{n(W*.09)}Z", "#8a5a34", INK, 2)
        path(smooth([(W*.09, g-62), (W*.1, g-122), (W*.23, g-152), (W*.36, g-122), (W*.38, g-62)], True), "#262a30", INK, 2); [line([(W*q, g-64), (W*(q*.6+.092), g-146)], 1.4, "#6b6f76") for q in (.14, .23, .32)]
        for x in (W * .15, W * .33):
            oval(x, g - 34, 36, 36, "none", 7); oval(x, g - 34, 36, 36, "none", 3, 'style="stroke:#a87443"'); path("".join(f"M{n(x)} {n(g-34)}l{n(34*math.cos(a))} {n(34*math.sin(a))}" for a in np.arange(0, 6.2, .628)), "none", "#6a3b1e", 2.6); oval(x, g - 34, 7, 7, "#6a3b1e", 1.4)
        return
    if "camelcat" in o:
        group(W * .47, g - 4, 1.72); camel(); path("M-14 -110L-4 -110L4 -168L-8 -168Z", "#8a5a34", INK, 1.5); path("M-22 -108L20 -108L14 -98L-18 -98Z", "#8a2f23", INK, 1.4); path("M-52 -158L44 -186", "none", INK, 6); path("M-52 -158L44 -186", "none", "#a87443", 3.6); path("M44 -186Q58 -168 52 -160", "none", INK, 1.4); oval(52, -157, 7, 7, "#8c8a80", 1.6); [line([(-50, -158), (-56 + a, -136), (-60 + a * 1.6, -112)], 1.3) for a in (0, 6, 12)]; end()
        walker(W * .13, g - 4, 1.45, dict(o, hat="wrap", weapon="")); group(W * .9, g, 1.45, True); walker(0, 0, 1, dict(o, hat="wrap", weapon="")); end(); [oval(W * .77 + a, g - b, 9, 8, "#8c8a80", 1.6) for a, b in ((0, 4), (17, 3), (8, 16))]; return
    if "boat" in o:
        path(f"M0 {n(y+44)}Q{n(W*.4)} {n(y+22)} {W} {n(y+46)}V{H}H0Z", "#5f8f8a"); [line([(W * a, y + b), (W * a + 40, y + b - 5), (W * a + 80, y + b)], 1.4, "#d9e6d8", .6) for a, b in ((.05, 70), (.6, 66), (.75, 104), (.1, 118), (.4, 60))]
        for x, w in ((W * .36, "spear"), (W * .62, "bow")): walker(x, g - 22, 1.35, dict(o, hat="fur", weapon=w))
        path(f"M{n(W*.14)} {n(g-46)}Q{n(W*.5)} {n(g-26)} {n(W*.86)} {n(g-50)}Q{n(W*.76)} {n(g+6)} {n(W*.5)} {n(g+6)}T{n(W*.14)} {n(g-46)}Z", "#8a5a34", INK, 2.2); line([(W * .2, g - 24), (W * .5, g - 12), (W * .8, g - 26)], 1.4, INK, .6); return
    if "scribe" in o:
        path(f"M{n(W*.1)} {g+6}Q{n(W*.5)} {n(g-30)} {n(W*.9)} {g+6}Z", "#8a2f23", INK, 2); path(smooth([(W*.3, g-6), (W*.33, g-40), (W*.44, g-58), (W*.52, g-34), (W*.55, g-6)], True), colour, INK, 2); group(W * .4, g - 40, 1.7); upper(colour, "wrap", "", False, SKIN[0]); path("M27 -24L36 -44", "none", INK, 3); end()
        path(f"M{n(W*.5)} {n(g-46)}H{n(W*.86)}l6 10H{n(W*.49)}Z", "#6a3b1e", INK, 2); [path(f"M{n(W*q)} {n(g-36)}v34h8v-34Z", "#6a3b1e", INK, 1.6) for q in (.52, .83)]; path(f"M{n(W*.54)} {n(g-49)}l12 -10h110l8 10Z", "#f3ecdc", INK, 1.6); [line([(W*.59 + a, g - 57), (W*.588 + a, g - 53), (W*.592 + a, g - 51)], 1.6) for a in range(0, 84, 9)]; path(f"M{n(W*.8)} {n(g-48)}v-16h18v16Z", GOLD, INK, 1.8); return
    place = {1: ((.47, 0, 1.6),), 2: ((.3, -36, 1.18), (.62, 0, 1.45)), 3: ((.24, -44, 1.08), (.72, -58, 1.02), (.5, 0, 1.42))}
    if "ride" in o:
        for i, (x, dy, s) in enumerate(sorted(place[int(o["ride"])], key=lambda q: q[1])): rider(W * x - 14, g + dy, s, dict(o, horse=o["horse"] if i == int(o["ride"]) - 1 else random.choice("bck")), i, dy < 0)
    else:
        spot = {1: ((.48, 0, 1.75),), 2: ((.33, -20, 1.5), (.64, 0, 1.7)), 3: ((.2, -26, 1.42), (.74, -26, 1.42), (.46, 0, 1.68))}[int(o["foot"])]
        for x, dy, s in sorted(spot, key=lambda q: q[1]): walker(W * x, g + dy, s, o, dy < 0)
        if "pack" in o: path(smooth([(W*.31, g-96), (W*.33, g-184), (W*.42, g-190), (W*.42, g-96)], True), "#8d7350", INK, 2); line([(W*.31, g-140), (W*.42, g-140)], 4, "#6a3b1e")
        if "stockade" in o: stockade(-6, int(W + 10), g + 26, 78)
def storm(W, H, y, o):
    path(smooth([(0, 30), (W*.2, 80), (W*.42, 58), (W*.6, 100), (W*.8, 66), (W, 96), (W, -20), (0, -20)], True), "#3f4a5c", INK, 1.6, 'opacity=".92"')
    for x, yy, s in ((W*.2, 70, 1.3), (W*.52, 82, 1.6), (W*.82, 72, 1.3), (W*.36, 48, 1.1), (W*.68, 44, 1.2)):
        t = np.linspace(0, 4.6 * math.pi / 2, 22); line([(x + s * (30 - 3.6 * a) * math.cos(a), yy + s * (22 - 2.6 * a) * math.sin(a)) for a in t], 2.6, "#c9d3d8")
    for x, k in ((W*.3, 1), (W*.78, .9)): path(f"M{n(x)} 100l-18 {n(52*k)}h15l-14 {n(58*k)}l42 {n(-74*k)}h-17l12 -36Z", "#f0d37a", INK, 1.4)
    path("".join(f"M{n(a)} {n(b)}l-9 26" for a, b in ((R(0, W), R(100, H - 60)) for _ in range(90))), "none", "#5f7484", 1.5, 'opacity=".7"')
    for x, f, h in ((W * .36, False, "felt"), (W * .68, True, "hood")): group(x, H - 24, 1.7, f); walker(0, 0, 1, dict(o, hat=h, weapon="")); limb([(4, -106), (22, -128), (30, -152)], [14, 11, 8], o["robe"]); oval(31, -156, 5, 5, SKIN[1], 1.2); end()

# ------------------------------------------------------------------ portraits
def portrait(o, kind, W, H, colour):
    """A half-length portrait, turned a little to the right."""
    robe = "#" + o["robe"]; old, woman, wide = "old" in o, "woman" in o, 1.08 if "wide" in o else 1; hair = "#b9b0a0" if old else HAIR; skin = random.choice(SKIN); sk2 = shade(skin, .84); prop = o.get("prop")
    y = land("mountain" if prop == "peak" else "forest" if prop == "pine" else kind, W, H, low=True); X, Y, S = W * .47, max(H, 424) * (.72 if o["hat"] == "boqta" else .61 if o["hat"] in ("helmet", "felt", "crown", "fur") else .57), 1.3 if o["hat"] == "boqta" else 1.5
    if prop == "ger": ger(W * .84, y + 44, 1.35, o["hat"] == "gold")
    elif prop == "wall": city_wall(int(W * .56), int(W + 20), int(y + 40), 120)
    elif prop == "stockade": stockade(int(W * .02), int(W + 10), int(y + 58), 90)
    elif prop == "horse": group(W * .8, y + 98, 1.45); horse(random.choice("bcw"), "walk", None, False, True); end()
    elif prop == "camel": group(W * .84, y + 76, 1.15); camel(); end()
    elif prop == "cart": group(W * .84, y + 66, 1.05); camel("#4d3a2b"); end()
    elif prop == "standard": banner(W * .83, H + 10, H * .84, colour, "white" if o["robe"] == "8a2f23" else "black")
    group(X, Y, S)
    if prop == "lance": path("M88 130L70 -150", "none", INK, 8); path("M88 130L70 -150", "none", "#a87443", 5.4); path("M61 -146L69 -186L78 -147L70 -140Z", IRON, INK, 1.8); path("M62 -140q8 6 17 0l3 26q-11 8 -22 1Z", "#8a2f23", INK, 1.4)
    if prop == "bow":
        q = [(84, -112), (78, -98), (104, -62), (96, -20), (106, 24), (82, 62), (90, 76)]; path(smooth(q), "none", INK, 10, 'stroke-linecap="round"'); path(smooth(q), "none", "#a5552b", 6.4, 'stroke-linecap="round"'); path("M80 -104L84 68", "none", INK, 1.5)
        for a in (0, 9, 18): path(f"M{-66-a} 60L{-84-a} {-36+a}", "none", "#6a4524", 3); path(f"M{-84-a} {-36+a}l-7 -20l9 -7l8 22Z", "#f3ecdc", INK, 1.1)
    if prop == "sword": path("M-58 74L-88 -24", "none", INK, 10); path("M-58 74L-88 -24", "none", "#7a4a26", 7); path("M-87 -20L-95 -48", "none", INK, 9); path("M-87 -20L-95 -48", "none", "#2f3440", 6.4); path("M-98 -18l22 -8", "none", GOLD, 6); oval(-96, -51, 6, 7, GOLD, 1.5)
    # hair behind the head
    hat = o["hat"]
    if woman: path(smooth([(-40, -60), (-56, -20), (-52, 40), (-34, 60), (-22, 20), (20, 20), (30, 50), (44, 30), (42, -30)], True), hair, INK, 1.5)
    # shoulders and robe
    top = 34 if not wide > 1 else 32; sh = 92 * wide
    body = [(-22, top - 6), (-54, top + 12), (-sh, top + 32), (-sh - 14, 132), (sh + 12, 132), (sh - 6, top + 32), (50, top + 12), (28, top - 6)]
    path(poly([body[0]]) [:-1] + "".join(["C-34 44 -60 42 " + f"{n(-sh)} {top+34}", f"Q{n(-sh-12)} 90 {n(-sh-16)} 170H{n(sh+14)}Q{n(sh+8)} 90 {n(sh-6)} {top+34}", "C60 42 40 44 28 28Z"]), robe, INK, 2.2)
    if "armour" in o:
        scales(f"M-46 56C-20 74 20 74 50 56L62 150H-60Z")
        for sg, x0 in ((-1, -sh + 4), (1, sh - 12)): scales(smooth([(x0 - sg * 34, 44), (x0, 58), (x0 + sg * 13, 98), (x0 - sg * 22, 104), (x0 - sg * 42, 74)], True))
        path("M-46 56C-20 74 20 74 50 56", "none", GOLD, 5)
        line([(-46, 56), (-20, 68), (20, 68), (50, 56)], 1.2); oval(2, 96, 19, 19, "#aeb4b4", 2); oval(2, 96, 12, 12, "#c9cdc9", 1.2)
    else:
        for cx, cy, r in ((-58, 92, 15), (62, 92, 15), (0, 118, 15)): oval(cx, cy, r, r, "none", 0, f'style="stroke:{GOLD};stroke-width:2.2" opacity=".85"'); path("".join(f"M{n(cx)} {n(cy)}m{n(r*.34*math.cos(a))} {n(r*.34*math.sin(a))}q{n(r*.5*math.cos(a+.8))} {n(r*.5*math.sin(a+.8))} {n(r*.52*math.cos(a))} {n(r*.52*math.sin(a))}" for a in np.arange(0, 6.2, 1.05)), "none", GOLD, 2, 'opacity=".85"')
        for a in (-1, 1): line([(a * 66, 74), (a * 60, 112), (a * 64, 140)], 1.5, INK, .5)
    path("M-24 4L-27 36Q2 62 30 34L26 6Z", sk2, INK, 1.7)
    sg = -1 if hat in ("jurchen", "khitan") else 1     # which side of the coat lies on top
    under, over = ([(30, 28), (16, 58), (-10, 92)], [(-28, 28), (-6, 62), (38, 96 if "armour" not in o else 72)]); under, over = (under, over) if sg > 0 else ([(-28, 28), (-12, 58), (12, 92)], [(30, 28), (8, 62), (-36, 96 if "armour" not in o else 72)])
    fur = hat in ("fur", "hood"); trim = "#5b3d22" if fur else GOLD if hat in ("gold", "crown", "lotus", "boqta") else shade(robe, .55); wd = 15 if fur else 11
    for q in ((under, over) if "armour" not in o else ((over[:2][::1] + [(over[2][0] * .5, 74)]), )): 
        q = q if isinstance(q, list) else list(q); line(q, wd + 3); line(q, wd, trim)
        if fur: [line([(a, b), (a + R(-5, 5), b + R(4, 9))], 1.2, "#2f1f12", .8) for a, b in ((q[0][0] + (q[-1][0] - q[0][0]) * t + R(-5, 5), q[0][1] + (q[-1][1] - q[0][1]) * t) for t in np.linspace(.05, .9, 14))]
    # head
    if hat not in ("futou", "helmet", "hood") or True:
        path(smooth([(-41, -36), (-52, -40), (-55, -26), (-47, -12), (-39, -14)], True), sk2, INK, 1.7); line([(-50, -33), (-46, -26), (-47, -20)], 1.1, INK, .7)
    j = 1.06 if wide > 1 else .93 if woman else 1
    face = [(-41, -74), (0, -88), (39, -76), (41, -54), (37, -42), (43, -24), (39 * j, 0), (24 * j, 24), (10, 31), (-10, 26), (-32 * j, 6), (-42, -24)]
    path(smooth(face, True), skin, INK, 2); path(smooth([(-41, -70), (-42, -24), (-32 * j, 6), (-10, 26), (6, 30), (-14, 14), (-27, -12), (-30, -46)], True), "#7a3f1c", extra='opacity=".18"'); oval(-14, -13, 11, 7, "#b5482e", 0, 'opacity=".16"'); oval(32, -13, 7, 6, "#b5482e", 0, 'opacity=".16"')
    # eyes, brows, nose and mouth
    t = R(-1.5, 1.5); e = -38
    for x0, w in ((-7, 11.5), (27.5, 8.5)):
        path(f"M{n(x0-w)} {n(e+1)}Q{n(x0-1)} {n(e-7.5)} {n(x0+w)} {n(e-t*.6)}Q{n(x0+1)} {n(e+5)} {n(x0-w)} {n(e+1)}Z", "#f6ecd8", INK, .7); oval(x0 + 2, e - 1.3, 3.7, 3.7, HAIR); oval(x0 + 3.2, e - 2.6, 1.1, 1.1, "#fff")
        path(f"M{n(x0-w-1)} {n(e+1.5)}Q{n(x0-1)} {n(e-8.5)} {n(x0+w+1)} {n(e-t*.6)}", "none", INK, 2.7, 'stroke-linecap="round"'); line([(x0 - w * .7, e - 7.5), (x0, e - 10.5), (x0 + w * .8, e - 7)], 1, INK, .55); line([(x0 - w * .5, e + 7), (x0 + 1, e + 8.500), (x0 + w * .6, e + 6.500)], 1, INK, .4)
        k = 2 if woman else 4.4; b = e - 16; q = [(x0 - w - 2, b + 5), (x0 - 2, b - 1.5), (x0 + w, b + 1 + t)] if x0 < 0 else [(x0 - w, b + 2 + t), (x0 + 1, b - 1.5), (x0 + w, b + 4)]; line(q, k, hair)
    line([(14, -44), (18, -30), (25, -17), (22, -11), (14, -11)], 1.9); line([(6, -13), (4, -18)], 1.4, INK, .7); oval(12, -11.5, 2.6, 1.3, "#7a3f1c", 0, 'opacity=".7"')
    if woman: path("M5 4Q12 -1 16 1.500Q21 -1 27 4Q16 12 5 4Z", "#b5402f", INK, 1); 
    else: path("M5 5Q15 1 28 5Q17 11 5 5Z", "#a85a43", INK, .8)
    line([(4, 5), (15, 5.500), (28, 4.5)], 1.7); line([(11, 14), (17, 15), (22, 13.5)], 1.1, INK, .5)
    if old: line([(-15, -22), (-8, -18), (-3, -8)], 1.1, INK, .5); line([(-20, -66), (4, -69), (28, -66)], 1.2, INK, .45); line([(-26, -36), (-31, -32)], 1.1, INK, .6); line([(-26, -40), (-32, -41)], 1.1, INK, .6)
    b = o.get("beard", "none")
    if b != "none":
        line([(15, -3), (4, 0), (-6, 8 if b != "moustache" else 13)], 3.4, hair); line([(17, -3), (27, 0), (33, 7 if b != "moustache" else 12)], 3.2, hair)
    strand = lambda x0, y0, L, sp: [line([(x0 + u * sp, y0 - abs(u) * 4), (x0 + u * sp * .95 + 1, y0 + L * .5), (x0 + u * sp * .35 + 2, y0 + L * (1 - abs(u) * .4))], 1.2, shade(hair, 1.25) if not old else "#efe8da", .8) for u in np.linspace(-.8, .8, 7)]
    if b == "short": path(smooth([(5, 17), (17, 15), (27, 18), (23, 32), (15, 41), (6, 31)], True), hair, INK, 1); strand(16, 20, 20, 9)
    if b == "long": path(smooth([(2, 16), (17, 14), (30, 17), (28, 38), (19, 74), (14, 78), (6, 42)], True), hair, INK, 1.2); strand(16, 22, 52, 11)
    if b == "full": path(smooth([(-39, -22), (-30, 0), (-12, 10), (4, 13), (17, 12), (30, 11), (39, -8), (41, 6), (33, 32), (16, 52), (-6, 42), (-30, 22)], True), hair, INK, 1.2); strand(10, 22, 28, 28); path("M4 5Q15 1 29 5Q17 11 4 5Z", "#a85a43", INK, .8)
    hats(hat, hair, robe, old)
    if prop == "falcon": limb([(70, 140), (92, 74)], [30, 24], "#6a3b1e", 2); falcon(94, 34, 2.1)
    if prop == "scroll": limb([(-64, 100), (64, 100)], [17, 17], "#f3ecdc", 1.8); [oval(a, 100, 6, 11, "#8a2f23", 1.5) for a in (-66, 66)]; path("M-50 100H50", "none", INK, 1, 'opacity=".4"'); [oval(a, 101, 9, 8, skin, 1.6) for a in (-38, 40)]
    if prop == "cup": path("M54 66h34q-2 24 -17 24t-17 -24Z", "#5f8f8a", INK, 1.8); path("M66 90h10v9h-10Z", "#5f8f8a", INK, 1.5); limb([(82, 140), (74, 100)], [30, 22], shade(robe, .85), 2); oval(73, 94, 12, 9, skin, 1.6)
    end()
def hats(k, hair, robe, old):
    def loops(both=True):
        for x0 in (-46, 40) if both else (-46,):
            q = [(x0, -46), (x0 - 13, -22), (x0 - 11, 10), (x0 + 1, 18), (x0 + 9, 4), (x0 + 5, -20)] if x0 < 0 else [(x0, -46), (x0 + 9, -22), (x0 + 9, 8), (x0 + 1, 15), (x0 - 1, 2), (x0 + 2, -18)]
            line(q, 7.6, INK); line(q, 5.4, hair); [line([(a - 2.5, b), (a + 2.5, b + 3)], 1, shade(hair, 1.4), .8) for a, b in q[:-1]]
    if k == "loops":
        loops(); path(smooth([(-43, -44), (-46, -76), (-24, -103), (6, -107), (34, -98), (44, -72), (41, -56), (33, -76), (16, -84), (6, -66), (-4, -84), (-28, -76), (-36, -56)], True), hair, INK, 1.8); path("M-42 -78Q0 -100 42 -76L42 -84Q0 -109 -43 -86Z", "#8a2f23", INK, 1.3)
    elif k == "fur":
        loops(False); path(smooth([(-38, -84), (-30, -120), (-4, -146), (10, -146), (32, -118), (40, -84)], True), shade(robe, 1.08), INK, 2); path("M-20 -88Q-14 -124 2 -146M24 -88Q22 -124 5 -146", "none", GOLD, 2.4); oval(3, -149, 6, 6, "#b5402f", 1.5)
        path(smooth([(-54, -60), (-56, -86), (-34, -98), (4, -102), (40, -97), (55, -84), (51, -62), (34, -70), (2, -75), (-32, -68)], True), FUR, INK, 2); [line([(a, b), (a + R(-3, 3), b + R(5, 10))], 1.3, "#33210f" if i % 2 else "#a07a4e", .85) for i, (a, b) in enumerate((R(-49, 49), R(-94, -76)) for _ in range(70))]
    elif k == "felt":
        loops(False); path(smooth([(-34, -78), (-22, -112), (-4, -152), (6, -154), (18, -118), (36, -78)], True), FELT, INK, 2); path("M-24 -86Q-12 -124 0 -152", "none", INK, 1.2, 'opacity=".5"'); path(smooth([(-68, -66), (-40, -88), (0, -96), (42, -88), (64, -68), (40, -70), (2, -76), (-38, -68)], True), FELT, INK, 2); path("M-36 -88Q2 -102 37 -88L35 -97Q2 -111 -33 -97Z", "#8a2f23", INK, 1.2)
    elif k == "helmet":
        scales("M-47 -66Q-66 -20 -58 34Q-40 44 -24 32Q-42 0 -38 -58Z"); scales("M40 -66Q54 -20 48 20Q42 24 36 14Q42 -20 38 -58Z")
        path("M-49 -60Q-52 -112 -2 -128Q50 -112 49 -60Q0 -84 -49 -60Z", IRON, INK, 2.2); path("M-49 -60Q0 -84 49 -60L48 -70Q0 -95 -49 -70Z", GOLD, INK, 1.5); path("M-28 -78Q-28 -110 -4 -126M28 -78Q28 -110 1 -126", "none", INK, 1.2, 'opacity=".6"'); path("M-30 -88Q-26 -108 -8 -116", "none", "#cfd6d8", 3, 'opacity=".7" stroke-linecap="round"')
        path("M-5 -126h8l-2 -20h-4Z", GOLD, INK, 1.4); path(smooth([(-1, -144), (-14, -160), (-38, -156), (-54, -132), (-36, -140), (-16, -138)], True), "#8a2f23", INK, 1.6)
    elif k == "gold": loops(False); path(smooth([(-44, -56), (-46, -84), (-22, -108), (4, -110), (32, -102), (44, -80), (42, -58), (4, -82)], True), hair, INK, 1.7); path("M-47 -66Q0 -96 46 -66L46 -82Q36 -84 30 -98Q16 -94 2 -112Q-12 -94 -28 -99Q-36 -84 -47 -82Z", GOLD, INK, 1.8); [oval(a, c, 3.6, 3.6, q, 1.1) for a, c, q in ((0, -92, "#b5402f"), (-24, -86, "#2f6b6a"), (25, -86, "#2f6b6a"))]
    elif k == "crown": path(smooth([(-43, -52), (-46, -80), (0, -104), (43, -80), (41, -54), (0, -82)], True), hair, INK, 1.7); path("M-40 -74Q0 -98 40 -74L34 -104Q26 -116 22 -140Q12 -128 2 -158Q-10 -128 -20 -140Q-24 -116 -35 -104Z", GOLD, INK, 2); path("M-30 -88Q0 -108 32 -88M-22 -106Q0 -122 24 -106", "none", INK, 1.2); oval(1, -116, 5, 7, "#b5402f", 1.3); line([(-42, -60), (-50, -20), (-46, 30)], 5, "#8a2f23"); line([(40, -60), (46, -20), (42, 24)], 4, "#8a2f23")
    elif k == "lotus": path(smooth([(-43, -50), (-46, -80), (0, -104), (43, -80), (41, -54), (0, -80)], True), hair, INK, 1.7); path("M-34 -80Q0 -98 34 -80L30 -92Q0 -110 -30 -92Z", GOLD, INK, 1.6); [path(f"M{a} -94Q{a-13+c} -116 {a+c*1.5} -138Q{a+13+c} -116 {a+4} -94Z", GOLD, INK, 1.6) for a, c in ((-22, -9), (22, 9), (0, 0))]; line([(-40, -60), (-46, -20), (-40, 22)], 4, "#22272c")
    elif k == "boqta": path("M-14 -92L-22 -176Q0 -186 26 -176L16 -92Z", "#8a2f23", INK, 2); path("M-24 -174Q2 -184 28 -174L28 -186Q2 -196 -24 -186Z", GOLD, INK, 1.6); path("M-18 -140Q1 -132 22 -140M-16 -116Q0 -108 19 -116", "none", GOLD, 2.6); line([(4, -190), (6, -206), (14, -216)], 2.4, "#2f6b6a"); path(smooth([(-46, -40), (-47, -80), (-16, -103), (16, -103), (44, -80), (43, -50), (28, -78), (4, -86), (-26, -74), (-38, -54)], True), hair, INK, 1.7); path("M-47 -66Q0 -100 45 -66L45 -80Q0 -114 -47 -80Z", "#e9d9b4", INK, 1.7)
    elif k == "hood": path(smooth([(-38, 36), (-62, 4), (-62, -60), (-36, -104), (4, -116), (42, -100), (58, -60), (54, 0), (38, 34), (45, -18), (41, -58), (24, -80), (0, -85), (-26, -78), (-42, -54), (-45, -14)], True), "#8d7350", INK, 2.1); line([(-36, 30), (-46, -14), (-43, -54), (-26, -79), (0, -86), (24, -81), (42, -58), (46, -18), (38, 30)], 10, "#5b3d22"); [line([(a, b), (a + R(-6, 6), b + R(-6, 6))], 1.2, "#2c1b0e", .8) for a, b in [(45 * math.cos(q) + R(-4, 4), -32 - 52 * math.sin(q)) for q in np.linspace(-.6, 3.7, 60)]]
    elif k == "wrap": path(smooth([(-46, -52), (-50, -84), (-24, -114), (12, -116), (40, -98), (46, -62), (20, -79), (-20, -76)], True), "#2f3440", INK, 2); path("M-47 -62Q0 -90 46 -64M-46 -84Q-6 -100 30 -110M-30 -108Q10 -96 44 -80", "none", "#7c8494", 1.6); path("M-45 -74Q-72 -76 -84 -40L-72 -34Q-64 -58 -46 -60ZM-46 -70Q-66 -54 -66 -20L-55 -20Q-54 -46 -42 -58Z", "#2f3440", INK, 1.7)
    elif k == "futou": path("M-44 -84L-108 -92Q-114 -88 -108 -83L-44 -74ZM40 -84L96 -92Q102 -88 96 -83L42 -74Z", "#22252b", INK, 1.5); path("M-45 -58Q-48 -92 -30 -96L-30 -122Q0 -138 32 -122L31 -96Q46 -92 45 -60Q0 -86 -45 -58Z", "#22252b", INK, 2); path("M-30 -96Q0 -108 31 -96", "none", "#6b6f76", 1.8)
    elif k == "jurchen": path(smooth([(-43, -30), (-48, -66), (-36, -90), (-26, -86), (-32, -60), (-36, -36)], True), hair, INK, 1.4); line([(-44, -36), (-60, 0), (-56, 40), (-60, 84)], 11, INK); line([(-44, -36), (-60, 0), (-56, 40), (-60, 84)], 8.4, hair); [line([(a - 4, b), (a + 4, b + 4)], 1.1, "#7a6a55") for a, b in ((-54, -14), (-59, 2), (-58, 18), (-56, 34), (-58, 50), (-59, 66))]; oval(-48, -4, 5, 5, "none", 0, f'style="stroke:{GOLD};stroke-width:2.6"'); path(smooth([(-38, -84), (-10, -98), (22, -94), (37, -80)]), "none", INK, 2)
    elif k == "khitan": path(smooth([(-38, -84), (-10, -98), (22, -94), (37, -80)]), "none", INK, 2); [path(smooth(q, True), hair, INK, 1.4) for q in ([(-30, -82), (-46, -66), (-52, -20), (-46, 26), (-38, 20), (-40, -20), (-32, -58), (-20, -78)], [(34, -82), (45, -60), (48, -20), (43, 14), (39, 4), (41, -30), (34, -62), (26, -80)])]
