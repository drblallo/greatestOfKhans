"""The cover: a Jin soldier on the wall of Zhongdu watches Chinggis Khan ride up. make_cards.py calls draw().
What is known and what is made up is in README.md, under "The cover"."""
import math, random
import numpy as np
from figures import INK, IRON, GOLD, HAIR, FELT, FUR, SKIN, R, n, add, path, smooth, poly, blob, line, oval, limb, group, end, shade, hill

W, H = 1600, 1200; SUN = (920, 545); LAND = 655; RED = "#e3b32e"; BLUE = "#1f5a78"
def fade(k, *stops, x=False):
    add(f'<linearGradient id="{k}" x1="0" y1="0" x2="{int(x)}" y2="{int(not x)}">' + "".join(f'<stop offset="{o}" stop-color="{c}" stop-opacity="{a}"/>' for o, c, a in stops) + "</linearGradient>")
def wash(d, c, op): path(d, c, extra=f'opacity="{op}"')
def plates(k, outline, rows, w, tone="#6f9080", bend=0.0, cx=0.0):
    """Lamellar armour inside an outline: rows is (first y, last y, height). bend lifts the ends of a row."""
    d = smooth(outline, True); path(d, shade(tone, .55), INK, 4); add(f'<clipPath id="{k}"><path d="{d}"/></clipPath><g clip-path="url(#{k})">')
    y0, y1, h = rows; x0, x1 = min(p[0] for p in outline) - w, max(p[0] for p in outline) + w
    for j, y in enumerate(np.arange(y0, y1, h)):
        for x in np.arange(x0 + (j % 2) * w / 2, x1, w):
            yy = y - bend * ((x - cx) / 100) ** 2; c = shade(tone, R(.86, 1.1))
            path(f"M{n(x)} {n(yy)}h{n(w-1)}v{n(h*.8)}q{n(-w/2)} {n(h*.42)} {n(1-w)} 0Z", c, "#23282c", 1.5); path(f"M{n(x+w*.3)} {n(yy+3)}v{n(h*.62)}", "none", "#d3d9d6", 1.6, 'opacity=".55"'); oval(x + w * .66, yy + h * .3, 1.6, 1.6, RED)
        yy = [(x, y - bend * ((x - cx) / 100) ** 2 + 1) for x in np.linspace(x0, x1, 9)]; line(yy, 2.6, RED, .85)
    end(); path(d, "none", INK, 4)

# ------------------------------------------------------------------ riders seen from the front, hooves at 0
def ride(coat, person, step=1, rich=False):
    """A horse with its rider, who sits behind its neck."""
    c = dict(k="#40352e", b="#8a5530", c="#b98246", w="#efe7d4")[coat]; dk = shade(c, .68); mane = "#2a2019" if coat != "w" else "#b9ad95"
    for sg in (-1, 1): limb([(sg * 20, -70), (sg * 24, -36), (sg * 22, -4)], [16, 9, 9], shade(dk, .85), 1.4)                                       # hind legs
    path(smooth([(30, -96), (52, -70), (60, -38), (52, -12)]), "none", mane, 9, 'stroke-linecap="round"')                                       # tail
    blob([(-34, -112), (0, -130), (34, -112), (40, -84), (28, -56), (0, -48), (-28, -56), (-40, -84)], c, 2)
    for sg, up in ((-1, step < 0), (1, step > 0)):
        q = [(sg * 19, -68), (sg * 22, -44), (sg * 17, -30)] if up else [(sg * 19, -68), (sg * 20, -36), (sg * 19, -6)]
        limb(q, [21, 13, 10], c, 1.8); a, b = q[2]; path(f"M{n(a-6)} {n(b)}h12l3 9h-18Z", "#2a2019", INK, 1.2)
    path(smooth([(-14, -58), (0, -74), (14, -58)]), "none", INK, 1.6, 'opacity=".5"')
    path(smooth([(-38, -98), (-20, -82), (0, -77), (20, -82), (38, -98)]), "none", INK, 8); path(smooth([(-38, -98), (-20, -82), (0, -77), (20, -82), (38, -98)]), "none", RED, 5)
    for a, b in ((-24, -84), (0, -77), (24, -84)): oval(a, b, 4.4, 4.4, GOLD, 1); path(f"M{a-4} {b+4}q4 20 8 0Z", RED, INK, 1)
    group(0, -14); person(); end()
    path("M-9 -118Q-26 -112 -12 -146M9 -118Q26 -112 12 -146", "none", "#5a2c16", 2)                                                        # reins
    blob([(-17, -112), (-20, -140), (-11, -162), (11, -162), (20, -140), (17, -112), (0, -100)], c, 1.8)                                         # neck
    for sg in (-1, 1): path(f"M{sg*5} -170L{sg*13} -188L{sg*15} -166Z", c, INK, 1.6); path(f"M{sg*8} -171L{sg*12.500} -182L{sg*13} -168Z", dk)
    blob([(-14, -166), (0, -174), (14, -166), (13, -146), (9, -122), (10, -108), (0, -101), (-10, -108), (-9, -122), (-13, -146)], shade(c, 1.12) if coat != "w" else "#f8f2e4", 2)
    path(smooth([(-10, -172), (0, -178), (10, -172), (5, -156), (0, -146), (-6, -157)], True), mane)
    for sg in (-1, 1): oval(sg * 10.500, -148, 2.4, 3.6, HAIR); oval(sg * 4.6, -109, 1.7, 2.4, HAIR)
    path("M-13 -138H13M-9 -119H9M-13 -160L-13 -138L-9 -119M13 -160L13 -138L9 -119", "none", RED, 3)
    if rich: oval(0, -160, 4, 4, GOLD, 1); path("M-6 -101q6 34 12 0Z", RED, INK, 1.2)
def warrior(robe, hat, weapon, skin):
    """A rider of the army."""
    for sg in (-1, 1): limb([(sg * 14, -138), (sg * 38, -112), (sg * 40, -78)], [22, 19, 13], shade(robe, .82), 1.8); path(f"M{sg*33} -84h{sg*14}l{sg*3} 20h{-sg*17}Z", "#4a2f1c", INK, 1.5)
    if weapon == "lance": path("M36 -84L44 -300", "none", INK, 5); path("M36 -84L44 -300", "none", "#a87443", 3); path("M39 -298L45 -326L49 -298Z", IRON, INK, 1.4); path("M40 -292q-16 8 -34 2q8 12 2 20q16 4 32 -2Z", RED, INK, 1.2)
    blob([(-22, -136), (-25, -168), (-16, -192), (16, -192), (25, -168), (22, -136)], robe, 1.8)
    if hat == "helmet": path(smooth([(-19, -140), (-21, -168), (-14, -188), (14, -188), (21, -168), (19, -140)], True), "url(#lamellar)", INK, 1.5)
    else: path("M-13 -192L6 -160L4 -138M13 -192L4 -172", "none", FELT, 4)
    path("M-23 -146H23V-139H-23Z", "#6a3b1e", INK, 1.2)
    limb([(-20, -184), (-32, -160), (-8, -146)], [14, 12, 8], robe, 1.6); limb([(20, -184), (33, -162), (38 if weapon in ("lance", "bearer") else 8, -150)], [14, 12, 8], robe, 1.6)
    oval(0, -205, 12, 14, skin, 1.6); line([(-7, -207), (-3, -207)], 1.8); line([(3, -207), (7, -207)], 1.8); path("M-6 -199Q0 -203 6 -199L2 -188H-2Z", HAIR)
    if hat == "helmet": path("M-15 -207Q-14 -190 -18 -186H-10L-11 -209ZM15 -207Q14 -190 18 -186H10L11 -209Z", "url(#lamellar)", INK, 1.2); path("M-15 -207Q-14 -226 0 -234Q14 -226 15 -207Q0 -213 -15 -207Z", IRON, INK, 1.7); path("M0 -234V-244", "none", RED, 4)
    else: path(smooth([(-11, -213), (-6, -228), (0, -233), (6, -228), (11, -213)], True), RED, INK, 1.4); path(smooth([(-17, -208), (-14, -218), (0, -220), (14, -218), (17, -208), (0, -212)], True), FUR, INK, 1.5)
def khan(face=True):
    """Taller than the others. On the cover he stands against the sun, so face is False and only his outline shows."""
    white = "#f3ead5"
    path(smooth([(-26, -196), (-54, -150), (-74, -96), (-58, -78), (-30, -96), (0, -110), (30, -96), (58, -78), (74, -96), (54, -150), (26, -196)], True), "#7c2417", INK, 2.4)      # cloak
    for sg in (-1, 1): limb([(sg * 14, -140), (sg * 41, -112), (sg * 43, -78)], [25, 22, 14], BLUE, 2); path(f"M{sg*35} -84h{sg*15}l{sg*4} 22h{-sg*19}Z", "#3a2416", INK, 1.8); path(f"M{sg*33} -61h{sg*23}", "none", GOLD, 3.5)
    blob([(-25, -134), (-29, -170), (-20, -200), (20, -200), (29, -170), (25, -134)], BLUE, 2.2)
    path(smooth([(-19, -152), (-22, -178), (-14, -196), (14, -196), (22, -178), (19, -152)], True), "url(#gilt)", INK, 1.6)
    path("M-26 -150H26V-140H-26Z", "#6a3b1e", INK, 1.4); oval(0, -145, 6, 6, GOLD, 1.4)
    for sg in (-1, 1): limb([(sg * 23, -190), (sg * 39, -164), (sg * 9, -140)], [17, 15, 10], BLUE, 2); limb([(sg * 20, -147), (sg * 12, -141)], [12, 11], GOLD, 1.4); oval(sg * 7, -137, 5, 5, SKIN[1], 1.4)
    if face: path(smooth([(-32, -190), (-18, -206), (0, -200), (18, -206), (32, -190), (22, -184), (0, -192), (-22, -184)], True), white, INK, 1.8); [line([(a, -194 + abs(a) * .12), (a * 1.1, -188 + abs(a) * .1)], 1.2, "#8d7f66") for a in range(-24, 25, 6)]
    blob([(-13, -224), (0, -229), (13, -224), (13, -212), (8, -202), (0, -198), (-8, -202), (-13, -212)], SKIN[1], 1.8)
    if not face: khan_head(); return
    path("M-10 -219L-3 -217M10 -219L3 -217", "none", HAIR, 2.6); path("M-9 -214.500H-4M9 -214.500H4", "none", INK, 2.2); path("M0 -215L-2 -208H2", "none", INK, 1.2)
    path("M-8 -205Q0 -210 8 -205L11 -203Q8 -190 3 -176L0 -170L-3 -176Q-8 -190 -11 -203Z", "#6b635a", INK, 1.3); line([(-2, -198), (-1, -178)], 1, "#c9c2b4"); line([(3, -199), (1, -182)], 1, "#c9c2b4"); path("M-4 -204H4", "none", "#7c3a2c", 1.8)
    for sg in (-1, 1): path(f"M{sg*13} -218q{sg*9} 10 {sg*4} 20q{-sg*7} 3 {-sg*5} -7Z", HAIR, INK, 1)
    path("M-14 -224Q-13 -243 0 -252Q13 -243 14 -224Z", "url(#gilt)", INK, 1.8); path("M0 -250V-268", "none", INK, 3); path("M0 -268q-12 6 -10 20q10 -4 10 -8q0 4 10 8q2 -14 -10 -20Z", white, INK, 1.4)
    path(smooth([(-20, -218), (-17, -230), (0, -233), (17, -230), (20, -218), (10, -222), (0, -223), (-10, -222)], True), white, INK, 1.8)
def khan_head():
    """Only the outline of his head, hat, hair and beard: the sun is right behind him."""
    c = "#1c1c1c"; path(smooth([(-15, -226), (-17, -214), (-15, -201), (-9, -198), (-7, -184), (0, -168), (7, -184), (9, -198), (15, -201), (17, -214), (15, -226), (0, -232)], True), c)
    path("M-14 -224Q-13 -243 0 -252Q13 -243 14 -224Z", c); path("M0 -250V-268", "none", c, 3); path("M0 -268q-12 6 -10 20q10 -4 10 -8q0 4 10 8q2 -14 -10 -20Z", c); path(smooth([(-23, -217), (-20, -229), (0, -234), (20, -229), (23, -217), (0, -220)], True), c)
def rim(khan):
    """The light of the sun along the edges of a dark rider."""
    lit = lambda p, w=2.2: path(smooth(p), "none", "#ffe267", w, 'stroke-linecap="round" stroke-linejoin="round"')
    for sg in (-1, 1):
        lit([(sg * 5, -171), (sg * 13, -188), (sg * 15, -166), (sg * 13, -146), (sg * 9, -122), (sg * 10, -109), (sg * 5, -102)], 2.2 if khan else 1.6)                      # head of the horse
        lit([(sg * 36, -106), (sg * 41, -84), (sg * 30, -60)], 1.8); lit([(sg * 27, -60), (sg * 26, -40)], 1.8)
        if khan: lit([(sg * 26, -210), (sg * 54, -164), (sg * 74, -110), (sg * 58, -92)], 2.8)
        else: lit([(sg * 12, -207), (sg * 26, -198), (sg * 38, -174)], 2); lit([(sg * 15, -222), (sg * 12, -238), (0, -248)], 2)
    lit([(-27, -40), (-24, -10)], 1.6)
def standard(x, y, h):
    """The white standard with nine tails (Secret History, 202)."""
    limb([(x, y), (x, y - h)], [8, 6], "#8a5a34", 2); path(f"M{x-9} {y-h}L{x} {y-h-44}L{x+9} {y-h}L{x} {y-h+8}Z", GOLD, INK, 2.2); oval(x, y - h + 18, 40, 9, GOLD, 2.2)
    for k, a in enumerate(np.linspace(-36, 36, 9)):
        e = 112 + 14 * math.sin(k * 2.1); q = [(x + a, y - h + 22), (x + a - 8, y - h + 22 + e * .4), (x + a - 26, y - h + 22 + e * .75), (x + a - 46, y - h + 22 + e)]
        path(smooth(q), "none", INK, 11, 'stroke-linecap="round"'); path(smooth(q), "none", "#f6efdf", 7.5, 'stroke-linecap="round"')
def banner(x, y, h, c):
    limb([(x, y), (x, y - h)], [5, 4], "#6a4524", 1.4); path(f"M{x} {y-h+3}q-26 -10 -46 2t-40 -4l12 20l-12 22q20 10 42 1t44 4Z", c, INK, 1.8); path(f"M{x} {y-h-14}l4 15h-8Z", IRON, INK, 1.2)

def draw(text, caps):
    random.seed(1215)
    add("<defs>"); fade("dusk", (0, "#0a2a20", 1), (.2, "#15503a", 1), (.36, "#3c8455", 1), (.5, "#a3ba5a", 1), (.56, "#ecd873", 1), (1, "#ecd873", 1)); fade("plain", (0, "#d9a35a", 1), (.3, "#b08a4c", 1), (1, "#6f6a3c", 1)); fade("dust", (0, "#f0c987", 0), (.45, "#ecc07a", .9), (1, "#dba75f", 0))
    fade("wall", (0, "#8f7a5c", 1), (1, "#40372d", 1)); fade("earth", (0, "#b98f58", 1), (1, "#6c5334", 1)); fade("low", (0, "#06170f", 0), (1, "#06170f", .8)); fade("shadow", (0, "#101c24", .55), (.62, "#101c24", .28), (1, "#ffce7a", .22), x=True); fade("water", (0, "#d99c58", 1), (1, "#2d5a60", 1))
    add('<radialGradient id="glow"><stop offset="0" stop-color="#fffbd6"/><stop offset=".4" stop-color="#ffe873" stop-opacity=".85"/><stop offset="1" stop-color="#c9cf4f" stop-opacity="0"/></radialGradient><pattern id="gilt" width="9" height="11" patternUnits="userSpaceOnUse"><rect width="9" height="11" fill="#7a5316"/><path d="M.6 0V8Q4.500 12 8.400 8V0Z" fill="#dcae45" stroke="#4d3410" stroke-width=".9"/><path d="M2.600 1.500V6" stroke="#fff0bd" stroke-width="1.100"/></pattern>')
    # green: dark to light becomes deep green to pale yellow. dark: the same for what stands against the sun
    for k, r, g, b, keep in (("green", ".03 .13 .33 .74 1", ".12 .30 .52 .80 .97", ".09 .21 .29 .34 .66", .14), ("dark", ".02 .04 .07 .10 .15", ".09 .13 .18 .23 .29", ".07 .10 .13 .15 .18", 0)):
        add(f'<filter id="{k}" x="-.1" y="-.1" width="1.2" height="1.2" color-interpolation-filters="sRGB"><feColorMatrix values=".3 .59 .11 0 0 .3 .59 .11 0 0 .3 .59 .11 0 0 0 0 0 1 0"/><feComponentTransfer result="g"><feFuncR type="table" tableValues="{r}"/><feFuncG type="table" tableValues="{g}"/><feFuncB type="table" tableValues="{b}"/></feComponentTransfer><feComposite in="g" in2="SourceGraphic" operator="arithmetic" k2="{1-keep}" k3="{keep}"/></filter>')
    add('<radialGradient id="glare"><stop offset="0" stop-color="#ffe873" stop-opacity=".42"/><stop offset=".45" stop-color="#ffe873" stop-opacity=".3"/><stop offset="1" stop-color="#ffe873" stop-opacity="0"/></radialGradient>')
    add(f'<radialGradient id="ray" gradientUnits="userSpaceOnUse" cx="{SUN[0]}" cy="{SUN[1]}" r="600"><stop offset=".3" stop-color="#fff3a0" stop-opacity=".42"/><stop offset="1" stop-color="#fff3a0" stop-opacity="0"/></radialGradient><filter id="soft" x="-.5" y="-.5" width="2" height="2"><feGaussianBlur stdDeviation="5"/></filter>')
    add("</defs>"); add(f'<rect width="{W}" height="{H}" fill="url(#dusk)"/>')
    # the sun, clouds in the manner of the map, and far hills
    oval(*SUN, 560, 430, "url(#glow)")
    for k in range(36):                                                                                                                                         # rays
        a = k * math.pi / 18 + R(-.04, .04); r = 600; d = R(.015, .04); path(poly([(SUN[0] + 150 * math.cos(a), SUN[1] + 150 * math.sin(a)), (SUN[0] + r * math.cos(a - d), SUN[1] + r * math.sin(a - d)), (SUN[0] + r * math.cos(a + d), SUN[1] + r * math.sin(a + d))]), "url(#ray)")
    oval(*SUN, 190, 190, "#fff6b8"); oval(*SUN, 190, 190, "none", 0, 'stroke="#f2c832" stroke-width="5" opacity=".8"'); add('<g filter="url(#green)">')
    for x, y, w in ((250, 392, 330), (620, 436, 300), (1290, 402, 380), (1500, 470, 300), (60, 480, 260), (1180, 472, 200)):
        for k in range(3): a = w * (1 - .27 * k); wash(smooth([(x - a / 2, y - 13 * k), (x - a * .3, y - 13 * k - 10), (x, y - 13 * k - 5), (x + a * .3, y - 13 * k - 11), (x + a / 2, y - 13 * k), (x, y - 13 * k + 5)], True), ("#f7e9a4", "#c9cf8a", "#6f9a76")[k], .55)
    for x in range(-40, 1700, 190): hill(x + R(-30, 30), LAND + 8, R(150, 220), R(60, 105), "far")
    for x, h, t in ((90, 170, "blue"), (330, 120, "green"), (560, 80, "blue"), (1290, 95, "green"), (1480, 175, "blue")): hill(x, LAND + 14, R(150, 190), h, t)
    add(f'<rect y="{LAND}" width="{W}" height="{H-LAND}" fill="url(#plain)"/>')
    # the army, rank behind rank, with dust between
    kinds = []
    for k in range(12):
        name = f"r{k}"; kinds.append(name); add(f'<symbol id="{name}" overflow="visible">'); ride("bkcbkc"[k % 6], lambda: warrior((BLUE, "#2f6b6a", "#5a4632", "#8a2f23")[k % 4], "helmet" if k % 3 else "fur", "lance" if k % 2 else "", SKIN[k % 3]), random.choice((-1, 1))); add("</symbol>")
    for j, (y, s) in enumerate(((668, .13), (680, .17), (696, .225), (718, .3), (748, .4), (788, .53))):
        for x in np.arange(-20, W, 88 * s * (1.05 + .05 * j)):
            if j > 2 and abs(x - SUN[0]) < (0, 0, 0, 60, 120, 215)[j]: continue
            add(f'<use href="#{random.choice(kinds)}" transform="translate({n(x + R(-5, 5) * s * 2)} {n(y + R(-9, 9) * s)}) scale({s})"/>')
        for _ in range((5, 5, 4, 4, 3, 0)[j]):
            x = R(20, W - 260)
            if abs(x - SUN[0]) > 250: group(x, y, s * 1.35); banner(0, 0, 300, random.choice((BLUE, RED, "#e9d9b0", "#2f6b6a"))); end()
        for _ in range(9): x = R(-60, W); add(f'<ellipse cx="{n(x)}" cy="{n(y-4)}" rx="{n(R(120, 260))}" ry="{n(20+70*s)}" fill="url(#dust)" opacity="{n(.75-.09*j)}"/>')
        add(f'<rect y="{n(y-24*s-8)}" width="{W}" height="{n(50*s+26)}" fill="url(#dust)" opacity="{.62-.07*j:.2f}"/>')
    # the khan, dark against the sun. Its glare takes his face
    oval(SUN[0], 854, 120, 14, INK, 0, 'opacity=".4"'); oval(SUN[0] + 182, 834, 80, 10, INK, 0, 'opacity=".35"'); standard(SUN[0] + 218, 724, 330); end()
    add('<g filter="url(#dark)">'); group(SUN[0] + 182, 832, .98); ride("k", lambda: warrior("#2f6b6a", "helmet", "bearer", SKIN[0]), -1); end()
    group(SUN[0], 852, 1.46); ride("b", lambda: khan(False), 1, True); end(); end()
    group(SUN[0], 852, 1.46); rim(True); end(); group(SUN[0] + 182, 832, .98); rim(False); end()
    oval(SUN[0], 516, 100, 100, "url(#glare)")
    add('<g filter="url(#green)">')
    add(f'<rect y="878" width="{W}" height="130" fill="url(#water)"/>'); path(f"M0 878H{W}", "none", INK, 3)                                                        # the moat
    for _ in range(40): x, y = R(0, W), R(890, 985); line([(x, y), (x + R(20, 60), y - 2), (x + R(70, 110), y)], 2, "#f7d494", .5)
    tower(); parapet(); end(); soldier()
    add(f'<rect y="960" width="{W}" height="240" fill="url(#low)"/>')

def bricks(x0, x1, y0, y1, h=20, w=54, op=.5):
    for j, y in enumerate(np.arange(y0, y1, h)):
        path(f"M{n(x0)} {n(y)}H{n(x1)}", "none", INK, 1.8, f'opacity="{op}"'); path("".join(f"M{n(x)} {n(y)}v{n(min(h, y1 - y))}" for x in np.arange(x0 + (j % 2) * w / 2 + 6, x1, w)), "none", INK, 1.6, f'opacity="{op}"')
def tower():
    """A tower that stands out from the wall, with a guardhouse."""
    path("M1296 1010L1330 590H1660V1010Z", "url(#earth)", INK, 4); path("M1296 1010L1330 590H1352L1326 1010Z", "#e8b871", INK, 2)
    for y in range(616, 1000, 17): line([(1332 - (y - 590) * .08, y), (1450, y + R(-2, 2)), (1604, y)], 1.8, INK, .35)                                              # layers of rammed earth
    for x in (1402, 1492, 1582): path(f"M{x} 536V424h14V536Z", "#8a2f23", INK, 2.4)
    path("M1400 568V446H1660V568Z", "#4a2f1c", INK, 2); path("".join(f"M{x} 446V536" for x in range(1428, 1600, 20)), "none", "#a5623a", 3); path("M1394 424H1610V446H1394Z", "#2f6b6a", INK, 2.4); path("".join(f"M{x} 429l8 6l8 -6l-8 12Z" for x in range(1402, 1600, 26)), GOLD)
    for x, c in ((1370, "#5f2320"), (1428, "#33424a")): group(x, 572, .72); path(smooth([(-22, 0), (-24, -48), (-14, -66), (14, -66), (24, -48), (22, 0)], True), "url(#lamellar)", INK, 3); oval(0, -82, 14, 15, SKIN[1], 2); path("M-18 -84Q-16 -106 0 -114Q16 -106 18 -84Z", IRON, INK, 3); path("M-30 10V-170", "none", INK, 5); path("M-35 -168L-30 -196L-25 -168Z", IRON, INK, 2); end()      # they stand behind the breastwork
    path("M1322 590h300v-22h-300Z", "#a58a62", INK, 3); bricks(1322, 1620, 568, 590, 11, 34)
    for x in range(1322, 1620, 58): path(f"M{x} 568v-34h38v34Z", "#a58a62", INK, 3); path(f"M{x} 534h38l4 -7h-38Z", "#f0c987", INK, 1.5)
    path("M1340 432Q1398 416 1434 352H1610V432Z", "#3c5a55", INK, 3.4); path("".join(f"M{1444+k*17} 356Q{1436+k*14} 400 {1404+k*17} 428" for k in range(-2, 12)), "none", INK, 2, 'opacity=".55"'); path("M1330 436Q1366 430 1400 432H1610V420H1392Q1356 422 1330 436Z", "#c98f48", INK, 2.4)
    path("M1424 352H1610V338H1430Q1424 326 1412 322Q1414 342 1424 352Z", "#2c4541", INK, 3)
def parapet():
    """The breastwork of the wall, seen from behind, in its own shadow."""
    path(f"M-10 1012H{W+10}V{H+10}H-10Z", "url(#wall)", INK, 4); path(f"M-10 1012H{W+10}V994H-10Z", "#e2b26c", INK, 3); bricks(-10, W + 10, 1012, H, 27, 78, .55)
    for x in range(-150, W, 236):
        path(f"M{x} 1012V894H{x+168}V1012Z", "url(#wall)", INK, 4); bricks(x, x + 168, 921, 1012, 27, 78, .55); path(f"M{x-6} 894L{x+6} 872H{x+162}L{x+174} 894Z", "#f0c27c", INK, 3.4); path(f"M{x+166} 897V1010", "none", "#f0c27c", 4, 'opacity=".7"')
        path(f"M{x+72} 944h24v34h-24Z", "#e2b26c", INK, 3)                                                                                                       # a hole to shoot through
def soldier():
    """From behind. He looks at the khan, so we see his back and only a little of his cheek."""
    group(372, 650)
    path("M-226 600L-234 -404", "none", INK, 17); path("M-226 600L-234 -404", "none", "#8a5a34", 11); path("M-229 600L-237 -404", "none", "#c98f48", 2.5)                    # spear
    path("M-252 -404L-235 -500L-216 -404L-234 -388Z", "#aeb6b8", INK, 4); path("M-235 -494L-234 -392", "none", INK, 2)
    for k, a in enumerate(np.linspace(-20, 18, 8)): line([(-234 + a * .5, -386), (-240 + a, -350), (-252 + a * 1.2 - k % 3 * 5, -304 + (k % 2) * 12)], 8, shade(RED, R(.8, 1.2)))
    limb([(-222, -388), (-248, -388)], [15, 15], GOLD, 3)
    robe = "#1f6a47"; dk = shade(robe, .7)
    # skirt of the robe, then of the armour
    path(smooth([(-128, 250), (128, 250), (168, 420), (186, 600), (-186, 600), (-168, 420)], True), robe, INK, 4)
    for sg in (-1, 1): plates(f"skirt{sg}", [(sg * 6, 262), (sg * 122, 258), (sg * 150, 380), (sg * 160, 500), (sg * 84, 522), (sg * 14, 512)], (268, 540, 30), 25, bend=-3, cx=0)
    # far arm, with the hand on the wall
    limb([(132, 74), (196, 176), (250, 216)], [84, 70, 50], robe, 4); line([(150, 120), (172, 160), (204, 184)], 2.5, INK, .6)
    # his right hand from above, palm down: the thumb is on the far side, the little finger next to us
    limb([(258, 208), (282, 200), (304, 205)], [16, 13, 9], shade(SKIN[1], .9), 2.6)
    path("M248 199Q270 199 288 205L314 208Q331 211 339 217Q343 222 337 224Q349 226 348 231Q346 235 338 233Q343 238 338 241Q333 243 326 239Q329 245 323 246Q312 244 302 239Q286 242 268 238L248 230Q242 214 248 199Z", SKIN[1], INK, 3.4, 'stroke-linejoin="round"')
    for q in ([(296, 214), (318, 216), (337, 224)], [(296, 222), (318, 225), (338, 233)], [(294, 230), (312, 233), (326, 239)]): line(q, 2.4)
    limb([(212, 188), (262, 219)], [58, 50], "#5a3b20", 3.5); [line([(222 + a, 178 + a * .6), (207 + a, 206 + a * .6)], 3, GOLD) for a in (4, 28)]                               # the bracer lies over the wrist
    # arm with the spear
    limb([(-132, 74), (-206, 170), (-226, 96)], [84, 72, 46], robe, 4); blob([(-252, 78), (-232, 66), (-206, 74), (-204, 100), (-222, 110), (-248, 104)], SKIN[1], 3); [line([(-250, 82 + k * 8), (-228, 80 + k * 8)], 1.8) for k in range(3)]; limb([(-212, 146), (-226, 101)], [58, 50], "#5a3b20", 3.5); line([(-250, 114), (-204, 100)], 3, GOLD); line([(-242, 138), (-194, 122)], 3, GOLD)
    # his sabre, behind the cloak
    path(smooth([(-96, 262), (-150, 340), (-214, 440), (-236, 500), (-218, 502), (-180, 456), (-124, 366), (-78, 286)], True), "#3a2416", INK, 4); [limb([(a, b), (a + 25, b + 20)], [15, 15], GOLD, 2.5) for a, b in ((-168, 356), (-204, 414))]
    # the cloak on his back. The wind comes from the khan, and blows it to the left
    cloak = "#17563b"; left = [(-104, 6), (-128, 110), (-150, 230), (-192, 360), (-262, 480), (-330, 570)]; right = [(104, 6), (124, 110), (128, 230), (126, 360), (134, 480), (150, 600)]
    d = smooth(left)[:] + "L-330 640L150 640L" + smooth(right[::-1])[1:] + "Q0 40 -104 6Z"; path(d, cloak, INK, 4.5); add(f'<clipPath id="cloak"><path d="{d}"/></clipPath><g clip-path="url(#cloak)">')
    F = lambda u, k: (left[k][0] + (right[k][0] - left[k][0]) * u, left[k][1] + (right[k][1] - left[k][1]) * u)                                              # a place on the cloak
    for u, w, c in ((.13, 20, .72), (.3, 34, 1.16), (.42, 22, .68), (.58, 30, 1.13), (.7, 26, .7), (.87, 24, 1.18)):                                              # folds, narrow at the neck
        a = [F(.5 + (u - .5) * (.55 + .09 * k), k) for k in range(6)]; path(smooth([(x - w * k / 5, y) for k, (x, y) in enumerate(a)]) + "L" + smooth([(x + w * k / 5, y) for k, (x, y) in enumerate(a)][::-1])[1:] + "Z", shade(cloak, c), extra='opacity=".85"')
    for u in (.2, .36, .51, .64, .79): line([F(.5 + (u - .5) * (.55 + .09 * k), k) for k in range(1, 6)], 3, INK, .6)
    for dx, w, c in ((0, 17, "#c9992a"), (0, 9, RED)): path(smooth([(x + 8, y) for x, y in left]), "none", c, w); path(smooth([(x - 8, y) for x, y in right]), "none", c, w)
    end(); path(d, "none", INK, 4.5)
    for sg in (-1, 1): plates(f"shoulder{sg}", [(sg * 62, 0), (sg * 120, 10), (sg * 172, 62), (sg * 196, 142), (sg * 150, 160), (sg * 108, 134), (sg * 88, 60)], (0, 190, 29), 25, "#7fa08a", bend=9)
    # head: the guard of the neck and the helmet
    path(smooth([(40, -100), (74, -92), (77, -72), (84, -56), (78, -36), (70, -14), (56, 4), (36, 0)], True), SKIN[1], INK, 4); path("M66 -12Q78 -4 74 14Q62 10 56 2Z", HAIR)                                       # only his cheek
    plates("neck", [(-66, -96), (0, -90), (58, -94), (54, -44), (66, 0), (106, 26), (60, 44), (0, 50), (-60, 44), (-112, 26), (-78, -30)], (-104, 60, 26), 22, "#7fa08a", bend=5)
    path("M-74 -86Q-80 -170 -34 -202Q0 -222 34 -202Q80 -170 84 -88Q0 -66 -74 -86Z", "#5f8573", INK, 4.5)
    for a in (-44, -14, 18, 50): path(f"M{a*.35:.0f} -212Q{a*1.25:.0f} -160 {a*1.2:.0f} -80", "none", INK, 2.6, 'opacity=".6"')
    path("M46 -192Q72 -160 74 -100", "none", "#ffe3a6", 7, 'stroke-linecap="round" opacity=".8"'); path("M-78 -98Q0 -74 88 -100L92 -80Q0 -54 -82 -78Z", GOLD, INK, 4); [oval(a, -76 + 4 - (a / 30) ** 2 * 1.6, 4, 4, "#7a5316", 1.2) for a in range(-60, 75, 22)]
    path("M-10 -210H10L6 -236H-6Z", GOLD, INK, 3.5)
    for k, a in enumerate(np.linspace(-1, 1, 11)): e = 92 + 20 * math.sin(k * 1.9); q = [(a * 5, -234), (-22 + a * 14, -262 + a * 8), (-66 + a * 10, -256 + a * 18), (-66 - e * .8, -226 + a * 26)]; path(smooth(q), "none", INK, 13, 'stroke-linecap="round"') if k % 2 == 0 else None; path(smooth(q), "none", shade(RED, 1.12 if k % 2 else .85), 9, 'stroke-linecap="round"')
    # he stands against the light
    for d in ("M118 14Q166 40 191 132"): path(d, "none", "#ffdc94", 5, 'stroke-linecap="round" opacity=".8"')
    end()
def title(text, caps):
    """On top of the silk, because text has no texture."""
    for d, c in ((6, "#071a13"), (0, None)): text("The Greatest of", W / 2 + d * .6, 142 + d, caps, 92, c or "#f7d64c", track=5); text("Khans", W / 2 + d, 322 + d, caps, 214, c or "#fff8d2", track=22)
    add(f'<rect x="11" y="11" width="{W-22}" height="{H-22}" fill="none" stroke="{GOLD}" stroke-width="22"/><rect x="29" y="29" width="{W-58}" height="{H-58}" fill="none" stroke="#0f3d2b" stroke-width="7"/><rect x="38" y="38" width="{W-76}" height="{H-76}" fill="none" stroke="{GOLD}" stroke-width="3"/>')
