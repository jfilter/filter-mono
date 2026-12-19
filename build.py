"""Compile the Filter Mono UFO into desktop and web fonts."""

import os
from pathlib import Path

from ufo2ft import compileTTF
from ufoLib2 import Font

ROOT = Path(__file__).parent.resolve()
OUT = ROOT / "fonts"
STEM = "FilterMono-Regular"
SOURCE = ROOT / "sources" / f"{STEM}.ufo"


def main():
    font = Font.open(SOURCE)
    if font.info.familyName != "Filter Mono" or font.info.styleName != "Regular":
        raise ValueError("Expected the Filter Mono Regular master")
    binary = compileTTF(font, removeOverlaps=True, overlapsBackend="pathops")
    timestamp = int(os.environ.get("SOURCE_DATE_EPOCH", "1797638400")) + 2082844800
    binary.recalcTimestamp = False
    binary["head"].created = binary["head"].modified = timestamp
    OUT.mkdir(exist_ok=True)
    for ext in ("ttf", "woff2"):
        binary.flavor = None if ext == "ttf" else ext
        binary.save(OUT / f"{STEM}.{ext}")


if __name__ == "__main__":
    main()
