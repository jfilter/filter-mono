"""Render a one-page specimen and the repository image from the released TTF."""

from io import BytesIO

from fontTools.ttLib import TTFont
from PIL import Image, ImageDraw, ImageFont
from reportlab.lib.colors import HexColor
from reportlab.lib.pagesizes import A4
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont as EmbeddedFont
from reportlab.pdfgen.canvas import Canvas

from build import OUT, ROOT, STEM

PATH = OUT / f"{STEM}.ttf"
INK, PAPER, MINT, GOLD = "#152327", "#F8F7EE", "#96F2CB", "#FFD078"
W, H = A4
LEFT = 36
RIGHT = W - LEFT
TITLE = "Filter Mono"


def specimen():
    with TTFont(PATH) as font:
        chars = set(font.getBestCmap())
    pdfmetrics.registerFont(EmbeddedFont(STEM, str(PATH)))
    output = BytesIO()
    pdf = Canvas(output, pagesize=A4, initialFontName=STEM, invariant=True, lang="en")
    pdf.setAuthor("civico GmbH")
    pdf.setCreator("civico GmbH")
    pdf.setTitle("Filter Mono / Regular")

    def band(top, bottom, color, x=0, width=W):
        pdf.setFillColor(HexColor(color))
        pdf.rect(x, H - bottom, width, bottom - top, stroke=0, fill=1)

    def line(y, text, size, color=INK, x=LEFT):
        missing = set(map(ord, text)) - chars
        if missing:
            raise ValueError(f"Missing characters: {sorted(map(chr, missing))}")
        if x + pdfmetrics.stringWidth(text, STEM, size) > RIGHT:
            raise ValueError(f"Line too long: {text}")
        pdf.setFillColor(HexColor(color))
        pdf.setFont(STEM, size)
        pdf.drawString(x, H - y, text)

    band(0, H, PAPER)
    band(0, 344, INK)
    line(38, "REGULAR   /   400", 11, MINT)
    line(38, "159 CHARACTERS", 11, MINT, RIGHT - 14 * 6.6)
    band(51, 52, MINT, LEFT, RIGHT - LEFT)
    line(140, TITLE, 78, PAPER)
    line(245, "0O  1lI  rn", 78, MINT)
    line(310, "{}  []  ()  <=  !=  ->  =>", 31, GOLD)
    line(385, "01  /  CHARACTER SET", 11)
    line(433, "ABCDEFGHIJKLMNOPQRSTUVWXYZ", 32)
    line(474, "abcdefghijklmnopqrstuvwxyz", 32)
    line(515, "0123456789  ÄÖÜäöüßẞ  €£§", 32)
    line(551, "àáèéìíòóùú  ←↑→↓  ≤≥≠  ┌┬┐  ▀▄█", 24)
    band(579, 580, INK, LEFT, RIGHT - LEFT)
    line(610, "02  /  CODE", 11)
    for i, row in enumerate(
        [
            "def active_ids(records):",
            "    for item in records:",
            '        if item["active"]:',
            '            yield item["id"]',
        ]
    ):
        line(650 + i * 31, row, 23)
    band(784, 785, INK, LEFT, RIGHT - LEFT)
    line(811, "github.com/jfilter/filter-mono", 11)
    line(811, "SIL OFL 1.1", 11, INK, RIGHT - 11 * 6.6)
    pdf.showPage()
    pdf.save()
    return output.getvalue()


def cover():
    image = Image.new("RGB", (1600, 800), INK)
    draw = ImageDraw.Draw(image)

    def line(x, y, text, size, color):
        face = ImageFont.truetype(PATH, size)
        if x + face.getlength(text) > 1540:
            raise ValueError(f"Line too long: {text}")
        draw.text((x, y), text, font=face, fill=color, anchor="ls")

    line(76, 82, "REGULAR   /   400", 30, MINT)
    line(1270, 82, "159 CHARACTERS", 30, MINT)
    draw.line((76, 118, 1524, 118), fill=MINT, width=3)
    line(60, 353, TITLE, 220, PAPER)
    line(60, 598, "0O  1lI  rn", 220, MINT)
    line(76, 735, "{}  []  ()  <=  !=  ->  =>", 78, GOLD)
    return image


if __name__ == "__main__":
    data = specimen()
    cover().save(ROOT / "FilterMono.png")
    (ROOT / "FilterMono.pdf").write_bytes(data)
