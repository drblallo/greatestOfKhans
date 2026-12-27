"""The styles of the illustrated map. Each one gives a colour to every role in the drawing."""
ROLES = {  # the colours written in make_illustrated_map.py, by what they are used for
    "line": "241c14", "mline": "241c15", "text": "241c16", "coast": "241c17", "dots": "1c2b1e", "bank": "2c3f38", "halo": "d9c08a",
    "tree": "26402f 2b4a45 33513a", "trunk": "33261a", "grass": "5b6433 4c6b35", "dune": "8a5a28",
    "red": "96261a", "redtext": "96261c", "seal": "96261b", "brick": "b0402b", "gold": "b98d3e b5873a b27a2c", "shine": "e58a6a",
    "river": "9db597", "sea1": "7d8f6b", "sea2": "3f6460 4a6b62", "shore": "6d8468", "wave": "d9d9b4", "pool": "54807c dcebe4", "seatext": "f3ecd6",
    "people": "3b2413 7a3b12 5b4327", "forest": "234a36 1d4a3a", "watertext": "123c47", "rangetext": "5b3a1a 6b3f14",
    "light": "f3ead2 f8f0dc efe3c4 dcc89c e3cd9a", "stone": "bfa273 b99358 cdb083 b9a98a", "roof": "4d6f78 4b7d5e 2a5878 3a7391", "xia": "1f6358",
    "horse1": "6b3a1c", "horse2": "2f2620", "horse3": "a8793f", "haze": "dcc592 d8bf8a d0b57c", "card": "dcc593", "frame": "26352f",
    "azurite": "2c4c61 44708a 86a7b3 cfd6c8", "malachite": "45594a 6b8468 99ad8b c8cda6", "powder": "ece2c6",
    "shade": "3a2a12", "weave": "4a3213 f3e0ae",
}
SCROLL_PEAKS = (("#1d4f86", "#2f6f93", "#6f9276", "#b98443"), ("#377a68", "#569372", "#9a9c5c", "#bd8745"), ("#2a6a7c", "#529079", "#989a5a", "#ba8544"), ("#84874c", "#a68d4b", "#bb8642", "#c0873f"), ("#9c8344", "#b48641", "#c08640", "#c48a42"))
STYLES = {
    # Blue and green on dark silk, after A Thousand Li of Rivers and Mountains (1113)
    "scroll": dict(azurite="4a3614 80602a a98039 c79f52", malachite="18231e 26352f b98d3e 41594d", powder="e6cd8f", ground=("ae965a", "d09a50"), crags=True, peaks=SCROLL_PEAKS, folds=9, pen=1, dots=True, mist=1, far=0),
    # Ink on pale silk, after The Shu River (13th century)
    "ink": dict(ground=("bfb294", "c9b996"), folds=9, pen=1.05, dots=True, mist=1.25, far=.3,
        peaks=(("#6b665b", "#918a7a", "#aea388", "#bfb294"), ("#7d776a", "#9d9582", "#b3a88d", "#c0b395"), ("#87806f", "#a59c87", "#b6ab8f", "#c0b395"), ("#928a77", "#aba189", "#bbae90", "#c4b695"), ("#9b917b", "#b1a68c", "#bfb192", "#c6b796")),
        line="2b2823", mline="26231f", text="25221d", coast="4b463c", dots_="1d1b18", bank="6b6557", halo="cfc3a6", tree="4b483f 57534a 3e3b34", trunk="35322b", grass="7a7363", dune="8b8370",
        red="9a3426", redtext="8f2a1d", seal="a8321f", brick="a59a82", gold="a8976f", shine="cf8e78", river="d8ccb0", sea1="c6bba0", sea2="a69c84", shore="a89e86", wave="5f594c", pool="a39a82 e6dcc5", seatext="25221d",
        people="2f2b25", forest="45423a", watertext="4b483f", rangetext="575145", light="e6dcc5", stone="cbbfa3", roof="77705f", xia="6d6757", horse1="5d574b", horse2="2f2c27", horse3="8d8573",
        haze="d8ccb0", card="d8ccaf", frame="77694a", azurite="3f3b33 6b6557 a39a82 d8ccb0", malachite="5a5548 8a8270 b3a88d e0d5bb", powder="ebe2cb",
        shade="4d432f", weave="6b604a eee4cc"),
    # Olive washes, long ridges and curling mist on warm silk, after A Diplomatic Mission to the Jin (1150s)
    "mist": dict(ground=("c0b083", "cdab74"), ridges=True, folds=3, pen=.8, dots=False, mist=1.15, far=.42,
        peaks=(("#3f6655", "#648064", "#96996e", "#beae80"), ("#4d6e4e", "#75895f", "#a19d6d", "#bfaf81"), ("#6b8265", "#8f976c", "#afa576", "#c0b082"), ("#86784a", "#a18c57", "#b89b66", "#c6a26c"), ("#96845a", "#ad9560", "#bf9f69", "#c8a46d")),
        line="37362b", mline="2f3226", text="2a2a20", coast="4d5f55", dots_="2f3a2c", bank="6f7f6f", halo="d8c592", tree="4f6b52 5c775b 466352", trunk="55503d", grass="7c8557", dune="a5844f",
        red="a2452f", redtext="93341f", seal="a8361f", brick="b8614a", gold="b99a55", shine="d9907a", river="cfd3b3", sea1="a3b196", sea2="71897c", shore="8f9f86", wave="e3e4c8", pool="7d9a8f e6ead2", seatext="f4efd9",
        people="463423", forest="3a5b45", watertext="35565a", rangetext="665031", light="f0e8d0", stone="cbb07c", roof="6b8a89", xia="4c7a68", horse1="7f4a2a", horse2="3f362c", horse3="a56a2a",
        haze="dcc797", card="e0cfa0", frame="4d5f50", azurite="35504f 5c7a75 95aa98 dcdcc0", malachite="4a5f40 768a5c a9b283 e2dfbd", powder="f2ead2",
        shade="5b4d2c", weave="7a6a42 f4eccb"),
    # Gold and silver on indigo, as in sutras copied for temples in the 12th century
    "gold": dict(ground=("17213f", "202a48"), folds=9, pen=1.05, dots=True, mist=.55, far=0,
        peaks=(("#b08f4b", "#756341", "#343a4b", "#19233f"), ("#8f773f", "#5c523f", "#2b3246", "#19233f"), ("#7c693d", "#4b473f", "#272f45", "#19233f"), ("#a98744", "#6f5c3c", "#383a47", "#1f2946"), ("#94783f", "#5e523d", "#32364a", "#202a47")),
        line="0f1730", mline="e0be6c", text="ecd28a", coast="8593ab", dots_="cfae62", bank="0f1730", halo="131c37", tree="b3954e 97803f 8a7a4c", trunk="a98c4a", grass="6f6340", dune="9c8144",
        red="a4552f", redtext="ee9468", seal="b8452c", brick="b98a3c", gold="e3c26e", shine="dc9b6c", river="aeb8c6", sea1="33466f", sea2="101a3a", shore="33436b", wave="b7c0cd", pool="5d6f94 e6e9ee", seatext="d5dbe4",
        people="f1d990", forest="cfd6de", watertext="b9c5d4", rangetext="bfa565", light="f0dda4", stone="c5a75f", roof="8d99ab", xia="aebac8", horse1="d9b863", horse2="b9c1cc", horse3="f0dda4",
        haze="8d7a48", card="141d39", frame="0d142b", azurite="0b1430 1c2b57 3d4f80 8593ab", malachite="0f1a38 26345e b3954e f6e6b4", powder="131c37",
        shade="050915", weave="0a1024 5d6c96"),
    # White lines on black, like a rubbing of the stone maps carved in 1136
    "stone": dict(ground=("2c2b28", "33312d"), folds=2, pen=1.75, dots=False, mist=0, far=0, grid=56, speckle=True,
        peaks=(("#2a2926",) * 4,) * 5,
        line="e6e1d3", mline="ebe6d8", text="f1ecdf", coast="e6e1d3", dots_="ebe6d8", bank="24231f", halo="2b2a27", tree="cfcabc c2bdb0 d8d3c5", trunk="d8d3c5", grass="8a867b", dune="b5b0a3",
        red="e6e1d3", redtext="f1ecdf", seal="b23a25", brick="56534b", gold="8d897d", shine="8a867b", river="ebe6d8", sea1="272623", sea2="242320", shore="3a3934", wave="e6e1d3", pool="2b2a27 e6e1d3", seatext="f1ecdf",
        people="f1ecdf", forest="f1ecdf", watertext="d8d3c5", rangetext="d8d3c5", light="6b675d", stone="47453f", roof="1d1c1a", xia="b5b0a3", horse1="e6e1d3", horse2="cfcabc", horse3="b5b0a3",
        haze="2b2a27", card="272623", frame="242320", azurite="1c1b19 2c2a27 47453f 8a867b", malachite="1c1b19 34322e 5f5b52 d8d3c5", powder="121110",
        shade="121110", weave="1b1a18 4a4842"),
}
def recolour(svg, name):
    """Give each role its colour in this style. A colour without a role is an error."""
    import re
    s, to = STYLES[name], {}
    for role, codes in ROLES.items():
        old = codes.split(); new = s.get("dots_" if role == "dots" else role)
        if isinstance(new, str): new = new.split()
        elif name == "scroll": new = [{"241c15": "241c14", "241c16": "241c14", "241c17": "241c14", "96261b": "96261a", "96261c": "96261a", "dcc593": "dcc592"}.get(c, c) for c in old]
        else: raise ValueError(f"{name} has no colour for {role}")
        for i, c in enumerate(old): to[c] = new[min(i, len(new) - 1)]
    unknown = set()
    def one(m):
        if m[1] not in to: unknown.add(m[1])
        return "#" + to.get(m[1], m[1])
    svg = re.sub(r"#([0-9a-f]{6})\b(?!-)", one, svg)
    if unknown: raise ValueError(f"colours without a role: {sorted(unknown)}")
    return re.sub(r"%([0-9a-f]{6})", r"#\1", svg)
