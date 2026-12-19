"""Check both desktop and web exports."""

import unittest
from io import BytesIO

import uharfbuzz as hb
from fontTools.ttLib import TTFont
from PIL import ImageFont

from build import OUT, STEM


def shaped(font, text):
    binary = BytesIO()
    font.save(binary)
    face = hb.Font(hb.Face(binary.getvalue()))
    buf = hb.Buffer()
    buf.add_str(text)
    buf.guess_segment_properties()
    hb.shape(face, buf)
    return [(g.codepoint, p.x_advance) for g, p in zip(buf.glyph_infos, buf.glyph_positions)]


class FilterMono(unittest.TestCase):
    def test_metadata(self):
        for ext in ("ttf", "woff2"):
            font = TTFont(OUT / f"{STEM}.{ext}")
            names = font["name"]
            self.assertEqual(names.getBestFamilyName(), "Filter Mono")
            self.assertEqual(names.getBestSubFamilyName(), "Regular")
            self.assertEqual(names.getDebugName(6), "FilterMono-Regular")
            self.assertIn("civico GmbH", names.getDebugName(0))
            self.assertEqual(font["OS/2"].usWeightClass, 400)
            self.assertEqual(
                names.getDebugName(13),
                "This Font Software is licensed under the SIL Open Font License, Version 1.1.",
            )

    def test_cells(self):
        required = set(range(32, 127)) | set(map(ord, "ÄÖÜẞäöüß€→←↑↓✓─│┌┐└┘├┤┬┴┼▀▄█▌▐"))
        charset = set(TTFont(OUT / f"{STEM}.ttf").getBestCmap())
        self.assertFalse(required - charset)
        self.assertEqual(len(charset), 159)
        width, top, bottom = 600, 900, -300
        for ext in ("ttf", "woff2"):
            with self.subTest(format=ext):
                font = TTFont(OUT / f"{STEM}.{ext}")
                self.assertEqual(set(font.getBestCmap()), charset)
                self.assertEqual(font["head"].unitsPerEm, 1000)
                self.assertEqual(font["OS/2"].fsType, 0)
                self.assertIn("Open Font License", font["name"].getDebugName(13))
                self.assertEqual(font["post"].isFixedPitch, 1)
                self.assertEqual(font["OS/2"].panose.bProportion, 9)
                self.assertEqual(font["OS/2"].xAvgCharWidth, width)
                self.assertEqual({adv for adv, _ in font["hmtx"].metrics.values()}, {width})
                self.assertEqual((font["hhea"].ascent, font["hhea"].descent), (top, bottom))
                for code, key in font.getBestCmap().items():
                    g = font["glyf"][key]
                    if chr(code).isspace():
                        self.assertEqual(g.numberOfContours, 0)
                        continue
                    self.assertGreater(g.numberOfContours, 0, key)
                    self.assertTrue(0 <= g.xMin < g.xMax <= width, key)
                    self.assertTrue(bottom <= g.yMin < g.yMax <= top, key)
                for ch in "─█":
                    g = font["glyf"][font.getBestCmap()[ord(ch)]]
                    self.assertEqual((g.xMin, g.xMax), (0, width))
                for ch in "│█":
                    g = font["glyf"][font.getBestCmap()[ord(ch)]]
                    self.assertEqual((g.yMin, g.yMax), (bottom, top))

    def test_code_and_identifiers(self):
        line = 'if (O0[i] !== null) { log("Grüße"); } // ✓'
        width = 600
        path = OUT / f"{STEM}.ttf"
        font = TTFont(path)
        run = shaped(font, line)
        self.assertEqual(len(run), len(line))
        self.assertTrue(all(gid and advance == width for gid, advance in run))
        self.assertEqual(shaped(font, "äöü"), shaped(font, "a\u0308o\u0308u\u0308"))
        self.assertEqual(shaped(font, "\u0378"), [(0, width)])
        for size in (20, 40):
            raster = ImageFont.truetype(path, size)
            labels = "0Oo1lI|8B5S"
            self.assertEqual(len({bytes(raster.getmask(c)) for c in labels}), len(labels))
            self.assertEqual(raster.getlength("0" * 80), 80 * size * width / 1000)

    def test_formats_match(self):
        desktop = TTFont(OUT / f"{STEM}.ttf")
        web = TTFont(OUT / f"{STEM}.woff2")
        self.assertEqual(desktop.getBestCmap(), web.getBestCmap())
        self.assertEqual(desktop["hmtx"].metrics, web["hmtx"].metrics)
        for key in desktop.getGlyphOrder():
            self.assertEqual(desktop["glyf"][key], web["glyf"][key], key)

    def test_accented_vowels(self):
        font = TTFont(OUT / f"{STEM}.ttf")

        def lowercase(ch):
            # Compare the exact curves before platform-specific rasterization.
            glyph = font["glyf"][font.getBestCmap()[ord(ch)]]
            body = []
            start = 0
            for end in glyph.endPtsOfContours:
                coords = glyph.coordinates[start : end + 1]
                if max(y for _, y in coords) <= 560:
                    body.append((coords, glyph.flags[start : end + 1]))
                start = end + 1
            self.assertTrue(body)
            return body

        for group in ("aàá", "eèé", "iìí", "oòó", "uùú"):
            for c in group[1:]:
                with self.subTest(char=c):
                    self.assertEqual(lowercase(c), lowercase(group[0]))
                    glyph = font["glyf"][font.getBestCmap()[ord(c)]]
                    self.assertGreater(glyph.yMax, 700)


if __name__ == "__main__":
    unittest.main()
