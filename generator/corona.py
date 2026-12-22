"""Build assets/corona-regni.svg, the Corona Regni banner of the profile README.

Needs: pip install fonttools brotli pillow
Run:   python generator/corona.py

The art is the game's own, from its Steam page and coronaregni.com. GitHub shows
an SVG without web fonts or external files, so the text is converted to outlines
and the pictures are embedded.
"""

import base64
import io
import re
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.ttLib import TTFont
from fontTools.varLib.instancer import instantiateVariableFont
from PIL import Image

HERE = Path(__file__).parent
ART = HERE / "art"
OUT = HERE.parent / "assets" / "corona-regni.svg"

LABEL = "Corona Regni, wishlist on Steam"
BUTTON = "Wishlist on Steam"

WIDTH, HEIGHT = 1200, 387
PIXELS = 1.6  # picture pixels per SVG unit
SHADE = "#140c14"
TITLE_X, TITLE_Y, TITLE_WIDTH = 44, 44, 380
BUTTON_X, BUTTON_Y, BUTTON_WIDTH, BUTTON_HEIGHT = 58, 268, 318, 68
BUTTON_FILL, BUTTON_INK = "#ffffff", "#171a21"
TEXT_SIZE, ICON_SIZE = 27, 36
ICON_UNITS = 24  # the Steam icon is drawn on a 24 x 24 square


def embed(file, width, **save):
    image = Image.open(ART / file)
    height = width * image.height / image.width
    image = image.resize((round(width * PIXELS), round(height * PIXELS)), Image.LANCZOS)
    buffer = io.BytesIO()
    image.save(buffer, "WEBP", method=6, **save)
    return height, "data:image/webp;base64," + base64.b64encode(buffer.getvalue()).decode()


def outline(string, x, y, size):
    font = instantiateVariableFont(TTFont(ART / "figtree.woff2"), {"wght": 700})
    glyphs, names, scale = font.getGlyphSet(), font.getBestCmap(), size / font["head"].unitsPerEm
    parts, pen_x = [], 0
    for char in string:
        glyph, pen = glyphs[names[ord(char)]], SVGPathPen(glyphs)
        glyph.draw(pen)
        parts.append(f'<path transform="translate({pen_x} 0)" d="{pen.getCommands()}"/>')
        pen_x += glyph.width
    return f'<g transform="translate({x} {y}) scale({scale:.5f} {-scale:.5f})">{"".join(parts)}</g>'


def build():
    _, hero = embed("hero.jpg", WIDTH, quality=84)
    title_height, title = embed("title.webp", TITLE_WIDTH, quality=90)
    icon = re.search(r'<path d="([^"]+)"', (ART / "steam.svg").read_text(encoding="utf-8"))[1]
    middle = BUTTON_Y + BUTTON_HEIGHT / 2
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {WIDTH} {HEIGHT}" role="img" aria-label="{LABEL}"><title>{LABEL}</title>'
        f'<linearGradient id="s"><stop stop-color="{SHADE}" stop-opacity=".85"/><stop offset=".24" stop-color="{SHADE}" stop-opacity=".55"/>'
        f'<stop offset=".46" stop-color="{SHADE}" stop-opacity="0"/></linearGradient>'
        f'<image width="{WIDTH}" height="{HEIGHT}" preserveAspectRatio="xMidYMid slice" href="{hero}"/>'
        f'<rect width="{WIDTH}" height="{HEIGHT}" fill="url(#s)"/>'
        f'<image x="{TITLE_X}" y="{TITLE_Y}" width="{TITLE_WIDTH}" height="{title_height:.1f}" href="{title}"/>'
        f'<rect x="{BUTTON_X}" y="{BUTTON_Y}" width="{BUTTON_WIDTH}" height="{BUTTON_HEIGHT}" rx="5" fill="{BUTTON_FILL}"/><g fill="{BUTTON_INK}">'
        f'<path transform="translate({BUTTON_X + 20} {middle - ICON_SIZE / 2}) scale({ICON_SIZE / ICON_UNITS})" d="{icon}"/>'
        f"{outline(BUTTON, BUTTON_X + 20 + ICON_SIZE + 14, middle + TEXT_SIZE * 0.35, TEXT_SIZE)}</g></svg>\n"
    )


if __name__ == "__main__":
    picture = build()
    OUT.parent.mkdir(exist_ok=True)
    OUT.write_text(picture, encoding="utf-8", newline="\n")
    print(f"{OUT.name}: {len(picture) // 1024} KB")
