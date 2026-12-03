# MixMeasureBuddy marketing flyer

One-sided A4 flyer in English, with matching project artwork, concise product
benefits, and scannable QR codes for the GitHub repository and project website.

- [Printable A4 PDF](MixMeasureBuddy_Flyer_A4.pdf)
- [Shareable PNG](MixMeasureBuddy_Flyer_A4.png)
- [Editable SVG](MixMeasureBuddy_Flyer_A4.svg)

Files:

- `MixMeasureBuddy_Flyer_A4.pdf`: printable A4 flyer with clickable links.
- `MixMeasureBuddy_Flyer_A4.svg`: editable vector layout with live text and an
  embedded illustration. Opens in common vector editors and browsers.
- `MixMeasureBuddy_Flyer_A4.png`: shareable 180 dpi preview of the PDF.
- `build_flyer.py`: source for rebuilding the PDF and SVG.
- `assets/cover_artwork.png`: original illustration, reused from the manual.

## Alternate layouts

| Format | Printable PDF | Editable SVG | 300 dpi PNG |
| --- | --- | --- | --- |
| 20 × 20 cm square | [PDF](MixMeasureBuddy_Flyer_20x20cm.pdf) | [SVG](MixMeasureBuddy_Flyer_20x20cm.svg) | [PNG](MixMeasureBuddy_Flyer_20x20cm.png) |
| A4 portrait with a side-by-side headline and illustration | [PDF](MixMeasureBuddy_Flyer_A4_TwoColumn.pdf) | [SVG](MixMeasureBuddy_Flyer_A4_TwoColumn.svg) | [PNG](MixMeasureBuddy_Flyer_A4_TwoColumn.png) |

## Rebuild the original A4 layout

Requires Python 3.10+ and ReportLab. The original artwork must remain in `assets`.

```sh
python -m pip install reportlab
python build_flyer.py
```

Re-export the PNG from the PDF if the design changes. The PDF and SVG embed
Liberation Sans for consistent rendering. If your vector editor does not support
embedded SVG fonts, install the supplied typefaces from `assets/fonts` first.
The supplied PDF is the fixed-layout master. Font notices are included alongside
the font files.

Both QR codes have a four-module white quiet zone and encode these exact URLs:

- https://github.com/RBEGamer/MixMeasureBuddy
- https://rbegamer.github.io/MixMeasureBuddy/

The product copy was checked against the repository and firmware behavior. It
does not claim a specific weighing accuracy, price, certification, or currently
available retail product. The footer identifies the project as DIY.

The artwork matches the MixMeasureBuddy user manual; it is an illustration,
not a photograph. Source reference: repository commit
`2b8bcf078349ff08660cb16804d42ec052b4bf2c`.
