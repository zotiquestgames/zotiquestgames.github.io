"""Zotiquest Guides wordmark, from the guide cover trade dress (approved 2026-12-01).

Usage: python3 guides.py <fonts_dir> <out_dir>
<fonts_dir> holds RALEWAY-BLACK.TTF and RALEWAY-BOLD.TTF (OFL), for example
ensemble-website/assets/fonts.
Raleway Black (OFL), cover colours: navy #1c2a39, paper #f2efe5,
red #b4442b.
"""
import os
import sys

from fontTools.pens.boundsPen import BoundsPen
from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

FONTS, OUT = sys.argv[1], sys.argv[2]
os.makedirs(OUT, exist_ok=True)
NAVY, PAPER, RED = "#1c2a39", "#f2efe5", "#b4442b"
BLACK = TTFont(os.path.join(FONTS, "RALEWAY-BLACK.TTF"))
BOLD = TTFont(os.path.join(FONTS, "RALEWAY-BOLD.TTF"))


def run(font, glyphs, tracking=0):
    """glyphs: list of glyph names. Returns path, bounds, and x of each glyph."""
    gs = font.getGlyphSet()
    pen, bpen = SVGPathPen(gs), BoundsPen(gs)
    x, xs = 0, []
    for name in glyphs:
        xs.append(x)
        t = (1, 0, 0, -1, x, 0)
        gs[name].draw(TransformPen(pen, t))
        gs[name].draw(TransformPen(bpen, t))
        x += gs[name].width + tracking
    return pen.getCommands(), bpen.bounds, xs


def names(font, text):
    cmap = font.getBestCmap()
    return [cmap[ord(c)] for c in text]


def path(d, s, tx, ty, fill):
    return f'<path fill="{fill}" transform="matrix({s:.5f} 0 0 {s:.5f} {tx:.2f} {ty:.2f})" d="{d}"/>'


def svg(w, h, body, label):
    return (f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w:.0f} {h:.0f}" '
            f'width="{w:.0f}" height="{h:.0f}" role="img" aria-label="{label}">{body}</svg>\n')


def guides_word(x, y, height, fill, dot):
    """'Guides' in Raleway Black, the i dot replaced by a coloured circle."""
    g = names(BLACK, "Guides")
    i = g.index("i")
    g[i] = "dotlessi"
    d, b, xs = run(BLACK, g)
    s = height / (b[3] - b[1])
    tx, ty = x - b[0] * s, y - b[1] * s
    body = path(d, s, tx, ty, fill)
    # dot: centred on the dotless i stem, above the x-height, same size as Raleway's dot
    gs = BLACK.getGlyphSet()
    bp = BoundsPen(gs)
    gs["dotlessi"].draw(bp)
    ib = bp.bounds
    xh = ib[3]
    stem = ib[2] - ib[0]
    r = stem * 0.55
    cx = tx + (xs[i] + (ib[0] + ib[2]) / 2) * s
    cy = ty + (-(xh + stem * 0.62)) * s
    body += f'<circle cx="{cx:.2f}" cy="{cy:.2f}" r="{r * s:.2f}" fill="{dot}"/>'
    return body, (b[2] - b[0]) * s


def small_caps(text, x, y, width, fill, tracking=120):
    d, b, _ = run(BOLD, names(BOLD, text), tracking)
    s = width / (b[2] - b[0])
    return path(d, s, x - b[0] * s, y - b[1] * s, fill), (b[3] - b[1]) * s


def wordmark(ink, dot):
    """ZOTIQUEST small tracked caps over 'Guides', red i dot."""
    pad = 24
    gh = 220
    word, gw = guides_word(pad, 0, gh, ink, dot)
    caps, ch = small_caps("ZOTIQUEST", pad + 4, pad, gw * 0.62, ink)
    y = pad + ch + 34
    word, gw = guides_word(pad, y, gh, ink, dot)
    return svg(pad * 2 + gw, y + gh + pad, caps + word, "Zotiquest Guides")


files = {
    "zotiquest-guides-wordmark.svg": wordmark(NAVY, RED),
    "zotiquest-guides-wordmark-neg.svg": wordmark(PAPER, RED),
}
for name, text in files.items():
    with open(os.path.join(OUT, name), "w") as f:
        f.write(text)
    print(name)
