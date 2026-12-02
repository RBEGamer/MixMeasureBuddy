# MixMeasureBuddy user manual

[Read or download the illustrated A4 manual](MixMeasureBuddy_Manual_A4.pdf).

The fourteen-page guide covers calibration, controls, recipes, scale mode, USB
recipe transfer and optional WiFi updates. Its cover includes artwork and QR
codes for the GitHub repository and project website.

Compile from this directory using TeX Live or MiKTeX with pdfLaTeX:

```sh
pdflatex -jobname=MixMeasureBuddy_Manual_A4 -interaction=nonstopmode -halt-on-error main.tex
pdflatex -jobname=MixMeasureBuddy_Manual_A4 -interaction=nonstopmode -halt-on-error main.tex
```

The result is `MixMeasureBuddy_Manual_A4.pdf`, a fourteen-page A4 manual. No shell escape, network
connection, Python installation or external fonts are required. The `qrcode`
package produces two real vector QR codes directly from the exact project URLs.

Edit `main.tex` to change the text or page layout. All manual text is typeset by
LaTeX. The supplied PDF figures are vector illustrations and simulated OLED
screens, not screenshots of precomposed pages. Keep the `assets` directory next
to `main.tex`. The cover artwork is an original generated illustration.

The screen figures use the source repository's `ui.py` from commit
71d46f7db7b221443131777ec5bd6872c3121316 with a simulated framebuffer. They are
not captures from a physical device. UI line wrapping is preserved.

`Citrus_Soda.recipe` is a ready-to-copy custom recipe example for `/data`.
Use the USB file workflow in the manual to transfer it to your device.

Project: https://github.com/RBEGamer/MixMeasureBuddy
Website: https://rbegamer.github.io/MixMeasureBuddy/
