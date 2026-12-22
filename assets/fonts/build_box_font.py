#!/usr/bin/env python3
"""Draws MythicBox-Regular.ttf: box drawing (U+2500), block elements (U+2580) and Powerline arrows.

The shapes are drawn here from the Unicode character names, so the font has no upstream. Lines reach
past the row on both sides and join at line heights up to 1.6 em. Needs fontTools.
usage: python3 build_box_font.py [out.ttf]
"""
import os
import sys
import unicodedata
from fontTools.fontBuilder import FontBuilder
from fontTools.pens.ttGlyphPen import TTGlyphPen

W, ASC, DESC = 600, 1020, -300            # the two mono faces have these too
TOP, BOTTOM = ASC + 140, DESC - 140
MX, MY = W // 2, (ASC + DESC) // 2
LIGHT, HEAVY, GAP = 80, 160, 100          # GAP: from one center line of a double line to the other
SIDES = ("left", "up", "right", "down")


def rect(pen, x0, y0, x1, y1):
    if x1 <= x0 or y1 <= y0:
        return
    pen.moveTo((x0, y0))
    pen.lineTo((x0, y1))
    pen.lineTo((x1, y1))
    pen.lineTo((x1, y0))
    pen.closePath()


def poly(pen, *pts):
    pen.moveTo(pts[0])
    for p in pts[1:]:
        pen.lineTo(p)
    pen.closePath()


def arms(name):
    """'DOWN HEAVY AND RIGHT LIGHT' -> {'down': 'heavy', 'right': 'light'}"""
    words = name.replace("SINGLE", "LIGHT").split()
    out, sides, leading = {}, [], None
    expand = {"HORIZONTAL": ["left", "right"], "VERTICAL": ["up", "down"]}
    for part in " ".join(words).split(" AND "):
        kind = None
        sides = []
        for w in part.split():
            if w in ("LIGHT", "HEAVY", "DOUBLE"):
                kind = w.lower()
            else:
                sides += expand.get(w, [w.lower()])
        if part.split()[0] in ("LIGHT", "HEAVY", "DOUBLE"):
            leading = kind
        for s in sides:
            out[s] = kind or leading
    return out


def lines(pen, a):
    def half(side):
        kind = a.get(side)
        return {None: 0, "light": LIGHT // 2, "heavy": HEAVY // 2, "double": GAP // 2 + LIGHT // 2}[kind]
    hub_x = max(half("up"), half("down"))
    hub_y = max(half("left"), half("right"))
    for side, kind in a.items():
        flat = side in ("left", "right")
        for off in ((-GAP // 2, GAP // 2) if kind == "double" else (0,)):
            t = (HEAVY if kind == "heavy" else LIGHT) // 2
            # a double line stops at the near rail of a double crossing, at the far edge of others
            across = [a.get(s) for s in (("up", "down") if flat else ("left", "right"))]
            hub = hub_x if flat else hub_y
            reach = hub
            if "double" in across and kind is not None:
                low = off < 0                      # the lower or the left rail
                near = across[1 if low == flat else 0] if kind == "double" else None
                if kind == "double":
                    reach = -(GAP // 2 - LIGHT // 2) if near == "double" else GAP // 2 + LIGHT // 2
                elif all(x == "double" for x in across):
                    reach = -(GAP // 2 - LIGHT // 2)
            if side == "left":
                rect(pen, 0, MY + off - t, MX + reach, MY + off + t)
            elif side == "right":
                rect(pen, MX - reach, MY + off - t, W, MY + off + t)
            elif side == "up":
                rect(pen, MX + off - t, MY - reach, MX + off + t, TOP)
            else:
                rect(pen, MX + off - t, BOTTOM, MX + off + t, MY + reach)


def dashes(pen, n, heavy, vertical):
    t = (HEAVY if heavy else LIGHT) // 2
    lo, hi = (DESC, ASC) if vertical else (0, W)
    step = (hi - lo) / n
    for i in range(n):
        a, b = round(lo + step * (i + 0.2)), round(lo + step * (i + 0.8))
        if vertical:
            rect(pen, MX - t, a, MX + t, b)
        else:
            rect(pen, a, MY - t, b, MY + t)


def arc(pen, dx, dy):
    """Quarter ring from the middle of one side to the middle of the next."""
    t = LIGHT // 2
    x1, y1 = (W if dx > 0 else 0), (TOP if dy > 0 else BOTTOM)
    r = MX
    cy = MY + dy * r
    outer, inner = r + t, r - t
    def p(rad, u, v):
        return (round(MX + dx * r - dx * rad * u), round(cy - dy * rad * v))
    pts_o = [p(outer, 1, 0), p(outer, 1, 1), p(outer, 0, 1)]
    pts_i = [p(inner, 0, 1), p(inner, 1, 1), p(inner, 1, 0)]
    pen.moveTo((pts_o[0][0], y1))
    pen.lineTo(pts_o[0])
    pen.qCurveTo(p(outer, 1, 0.4142), p(outer, 0.4142, 1), pts_o[2])
    pen.lineTo(pts_i[0])
    pen.qCurveTo(p(inner, 0.4142, 1), p(inner, 1, 0.4142), pts_i[2])
    pen.lineTo((pts_i[2][0], y1))
    pen.closePath()


def diagonal(pen, rising):
    t = 50
    y0, y1 = (DESC, ASC) if rising else (ASC, DESC)
    poly(pen, (0, y0 - t), (0, y0 + t), (W, y1 + t), (W, y1 - t))


def box(pen, cp, name):
    body = name.replace("BOX DRAWINGS ", "")
    if "DASH" in body:
        n = {"DOUBLE": 2, "TRIPLE": 3, "QUADRUPLE": 4}[body.split()[1]]
        dashes(pen, n, "HEAVY" in body, "VERTICAL" in body)
    elif "ARC" in body:
        arc(pen, 1 if "RIGHT" in body else -1, 1 if "UP" in body else -1)
    elif "DIAGONAL" in body:
        if cp in (0x2571, 0x2573):
            diagonal(pen, True)
        if cp in (0x2572, 0x2573):
            diagonal(pen, False)
    else:
        lines(pen, arms(body))


def block(pen, cp):
    h = TOP - BOTTOM
    if cp == 0x2580:
        rect(pen, 0, MY, W, TOP)
    elif 0x2581 <= cp <= 0x2588:
        rect(pen, 0, BOTTOM, W, BOTTOM + h * (cp - 0x2580) // 8)
    elif 0x2589 <= cp <= 0x258F:
        rect(pen, 0, BOTTOM, W * (0x2590 - cp) // 8, TOP)
    elif cp == 0x2590:
        rect(pen, MX, BOTTOM, W, TOP)
    elif cp in (0x2591, 0x2592, 0x2593):
        cell, dot = 100, {0x2591: 50, 0x2592: 71, 0x2593: 87}[cp]
        for i in range(W // cell):
            for j in range(h // cell):
                rect(pen, i * cell, BOTTOM + j * cell, i * cell + dot, BOTTOM + j * cell + dot)
    elif cp == 0x2594:
        rect(pen, 0, TOP - h // 8, W, TOP)
    elif cp == 0x2595:
        rect(pen, W - W // 8, BOTTOM, W, TOP)
    else:
        ul, ur, ll, lr = 1, 2, 4, 8
        on = {0x2596: ll, 0x2597: lr, 0x2598: ul, 0x2599: ul | ll | lr, 0x259A: ul | lr,
              0x259B: ul | ur | ll, 0x259C: ul | ur | lr, 0x259D: ur, 0x259E: ur | ll,
              0x259F: ur | ll | lr}[cp]
        for bit, x, y0, y1 in ((ul, 0, MY, TOP), (ur, MX, MY, TOP), (ll, 0, BOTTOM, MY), (lr, MX, BOTTOM, MY)):
            if on & bit:
                rect(pen, x, y0, x + MX, y1)


def powerline(pen, cp):
    x0, x1 = (0, W) if cp in (0xE0B0, 0xE0B1) else (W, 0)
    if cp in (0xE0B0, 0xE0B2):
        poly(pen, (x0, DESC), (x0, ASC), (x1, MY))
        return
    t = LIGHT if x1 > x0 else -LIGHT
    poly(pen, (x0, ASC), (x0 + t, ASC), (x1, MY), (x0 + t, DESC), (x0, DESC), (x1 - t, MY))


def main():
    out = sys.argv[1] if len(sys.argv) > 1 else os.path.join(os.path.dirname(os.path.abspath(__file__)), "MythicBox-Regular.ttf")
    cps = list(range(0x2500, 0x25A0)) + list(range(0xE0B0, 0xE0B4))
    glyphs, cmap = {".notdef": TTGlyphPen(None).glyph()}, {}
    for cp in cps:
        pen = TTGlyphPen(None)
        if cp < 0x2580:
            box(pen, cp, unicodedata.name(chr(cp)))
        elif cp < 0x25A0:
            block(pen, cp)
        else:
            powerline(pen, cp)
        glyphs[f"u{cp:04X}"] = pen.glyph()
        cmap[cp] = f"u{cp:04X}"
    fb = FontBuilder(1000, isTTF=True)
    fb.setupGlyphOrder(list(glyphs))
    fb.setupCharacterMap(cmap)
    fb.setupGlyf(glyphs)
    fb.setupHorizontalMetrics({g: (W, glyphs[g].xMin if hasattr(glyphs[g], "xMin") else 0) for g in glyphs})
    fb.setupHorizontalHeader(ascent=ASC, descent=DESC)
    fb.setupNameTable({"familyName": "Mythic Box", "styleName": "Regular"})
    fb.setupOS2(sTypoAscender=ASC, sTypoDescender=DESC, usWinAscent=TOP, usWinDescent=-BOTTOM, sCapHeight=730, sxHeight=550, version=4)
    fb.setupPost(keepGlyphNames=False)
    fb.updateHead(created=0, modified=0)
    fb.font.recalcTimestamp = False
    fb.save(out)
    print(f"{len(cps)} characters, {os.path.getsize(out)} bytes -> {out}")


if __name__ == "__main__":
    main()
