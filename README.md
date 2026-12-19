# Filter Mono

A monospaced typeface for code and terminal text. The slashed zero, curved
lowercase *l* and broad foot of the digit *1* help distinguish similar
characters. Every glyph advances by 0.6 em.

[![Filter Mono Regular with examples of similar letters, numbers and operators](FilterMono.png)](FilterMono.pdf)

[Desktop font (TTF)](https://raw.githubusercontent.com/jfilter/filter-mono/main/fonts/FilterMono-Regular.ttf) · [Web font (WOFF2)](https://raw.githubusercontent.com/jfilter/filter-mono/main/fonts/FilterMono-Regular.woff2) · [Specimen (PDF)](FilterMono.pdf)

## Use

Install the TTF and select **Filter Mono** in your editor. Regular (400)
covers 159 characters, including printable ASCII, German umlauts, ß, ẞ,
arrows and basic box-drawing and block characters.

Filter Mono was first published as
[Ostsatz Terminal](https://github.com/jfilter/ostsatz/tree/f56a32e9ffcae5998b45a8ded6d1075fbf7a6d2c).
The outlines and spacing are unchanged. If you used that version, update
the family name in your settings and replace any old font URLs.

## Edit and build

Edit the [UFO master](sources/FilterMono-Regular.ufo) in a font editor.
Run the following commands with Python 3.12 from the repository root.

```sh
python3.12 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python build.py
.venv/bin/python specimen.py
.venv/bin/python -m unittest -v test_fonts
```

The build writes both formats to `fonts/`. The specimen script uses the
built TTF to create the PDF and the image above.

## License

Copyright (c) 2026, civico GmbH. The font and its source are distributed
under the [SIL Open Font License 1.1](OFL.txt).
