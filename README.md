<h1>
  <img alt="Tantau logo" src="./docs/assets/tantau-icon.png" width="70" valign="middle">
  &nbsp;Tantau
</h1>

Tantau is a variable sans serif for interfaces, with a weight you can set to any value between 100 and 900.

It comes in nine named weights and four widths, with optical sizes, an italic, a rounded and a monospaced cut. Every outline is drawn from scratch in Python.

<img src="./docs/assets/hero.jpg" width="830" alt="The letter a in Tantau, stretching from Black in the dark to a bright Ultralight in front, with the circles and guides its curves and stems follow">

## Get started

### Requirements

- macOS to install from the disk image. The font files themselves work anywhere TrueType fonts do.
- An app with support for variable fonts to choose weights in between. All others show the named styles or use the static fonts.
- Python 3 to build from source.

### Installation

#### Mac

1. Download the current `Tantau-x.y.z.dmg` from [Releases](../../releases/latest)
2. Open it and **drag the four font files onto the Fonts folder** next to them
3. Confirm with your password and restart apps that are already open

To install for your own user only, without a password, double-click a font file and choose **Install** in Font Book.

#### Everything else

`Tantau-x.y.z.zip` from the same release contains the variable fonts, 108 static fonts, the web fonts and the license.

##### Build from source

```bash
python3 -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cd sources
python build.py && python statics.py && python specimen.py && python check.py
```

Pack a release with `./scripts/make-dmg.sh x.y.z`.

## Usage

### Cuts

| Font | Weight | Width | Optical size |
| --- | --- | --- | --- |
| Tantau | 100–900 | 62.5–125 % | 17–28 |
| Tantau Italic | 100–900 | 62.5–125 % | 17–28 |
| Tantau Rounded | 100–900 | 62.5–125 % | |
| Tantau Mono | 100–900 | | |
| Tantau Web, Web Italic | 100–700 | | 9–80 |

Weights: Ultralight 100, Thin 200, Light 300, Regular 400, Medium 500, Semibold 600, Bold 700, Heavy 800, Black 900.

Widths: Compressed 62.5, Condensed 78, Normal 100, Expanded 125.

Each font except Tantau Web has 464 characters and covers most European languages written in the Latin alphabet, including the capital ẞ. Cyrillic and Greek are not included.

### Web

```css
@font-face {
  font-family: Tantau;
  src: url(Tantau.woff2) format("woff2");
  font-weight: 100 900;
  font-stretch: 62.5% 125%;
}

h1 { font-family: Tantau; font-weight: 635; }
```

#### Tantau Web

`Tantau-Web.woff2` and `Tantau-Web-Italic.woff2` are a cut for websites. The letters are narrower and spaced like a typical system font, so text takes up about the same room. Spacing adjusts to the font size on its own: open at 12 px, tight in headlines.

```css
@font-face {
  font-family: "Tantau Web";
  src: url(Tantau-Web.woff2) format("woff2");
  font-weight: 100 700;
}
```

This cut has no width axis and 404 characters per font.

### OpenType features

| Feature | Effect |
| --- | --- |
| `ss01` | Single-storey a |
| `ss02` | l with a tail |
| `zero` | Slashed zero |
| `tnum` | Figures of equal width |
| `frac` | Fractions |
| `case` | Punctuation aligned to capitals |

In Tantau Mono the zero is always slashed; `ss02`, `zero` and `tnum` do not exist there.

## Next steps

- [Specimen with sliders](Tantau%20Schriftprobe.html): one file, in German; download it and open it in a browser
- [Letters](sources/letters.py)
- [Weights and widths](sources/engine.py)
- [Release script](scripts/make-dmg.sh)

## Contributing

Change the drawings in `sources/`, never the font files. The number of points in a glyph must not depend on weight or width, otherwise the variable font breaks. Look at every change at 100, 400 and 900 and in Rounded, and run `check.py`.

## License

SIL Open Font License 1.1. See [LICENSE](LICENSE).

You may use, embed, modify and share the fonts, also commercially, but not sell them on their own. The logo in `docs/assets` is not part of the Font Software and is not covered by this license.
