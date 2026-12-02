#!/usr/bin/env python3
"""Build the MixMeasureBuddy A4 marketing flyer as PDF and editable SVG.

Requirements: Python 3.10+ and ReportLab (including its Pillow dependency).
Install: python -m pip install reportlab
Run from any directory: python build_flyer.py

Keep assets/cover_artwork.png beside this script. All marketing copy, positions,
colors and QR payloads are editable below. No network connection is required.
The original illustration is reused unchanged from the project user manual.
"""

from __future__ import annotations

import base64
from dataclasses import dataclass
from html import escape
from pathlib import Path
from typing import Final

from reportlab.graphics.barcode.qr import QrCodeWidget
from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen import canvas

ROOT: Final = Path(__file__).resolve().parent
WIDTH, HEIGHT = A4
INK: Final = "#17201D"
MUTED: Final = "#5D6862"
YELLOW: Final = "#FFD449"
LINE: Final = "#D6DCD5"
GITHUB: Final = "https://github.com/RBEGamer/MixMeasureBuddy"
WEBSITE: Final = "https://rbegamer.github.io/MixMeasureBuddy/"
REGULAR: Final = "MMB-Sans"
BOLD: Final = "MMB-Sans-Bold"
FONT_DIR: Final = ROOT / "assets/fonts"
pdfmetrics.registerFont(TTFont(REGULAR, str(FONT_DIR / "LiberationSans-Regular.ttf")))
pdfmetrics.registerFont(TTFont(BOLD, str(FONT_DIR / "LiberationSans-Bold.ttf")))


@dataclass(frozen=True)
class Feature:
    """One concise, source-supported marketing benefit."""

    title: str
    body: str
    x_mm: float
    width_mm: float


FEATURES: Final = (
    Feature("Guided pours", "Follow each ingredient on the display and watch the LED ring.", 16, 53),
    Feature("Recipes offline", "Keep saved recipes on the device and mix without WiFi.", 80, 53),
    Feature("Make it yours", "Open-source design, a 3D-printed housing and recipes you can customize.", 144, 50),
)


class Layout:
    """Render the same explicit layout into a PDF and a live-text SVG."""

    def __init__(self) -> None:
        self.pdf_path = ROOT / "MixMeasureBuddy_Flyer_A4.pdf"
        self.svg_path = ROOT / "MixMeasureBuddy_Flyer_A4.svg"
        self.pdf = canvas.Canvas(str(self.pdf_path), pagesize=A4, pageCompression=1)
        self.pdf.setTitle("MixMeasureBuddy A4 marketing flyer")
        self.pdf.setAuthor("MixMeasureBuddy")
        self.pdf.setSubject("Open-source DIY cocktail scale")
        self.svg: list[str] = [
            '<?xml version="1.0" encoding="UTF-8"?>',
            f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" '
            f'width="210mm" height="297mm" viewBox="0 0 {WIDTH:.6f} {HEIGHT:.6f}">',
            '<title>MixMeasureBuddy marketing flyer</title>',
            '<desc>A4 flyer for the open-source DIY cocktail scale, with GitHub and website QR codes.</desc>',
            f'<rect width="{WIDTH:.6f}" height="{HEIGHT:.6f}" fill="white"/>',
        ]
        # Embed the actual typefaces in both formats to avoid font substitution.
        css = []
        for filename, weight in (("LiberationSans-Regular.ttf",400),
                                 ("LiberationSans-Bold.ttf",700)):
            data = base64.b64encode((FONT_DIR / filename).read_bytes()).decode()
            css.append("@font-face{font-family:MMBFlyer;font-weight:"+str(weight)+
                       ";src:url(data:font/ttf;base64,"+data+") format('truetype');}")
        self.svg.append('<defs><style type="text/css">'+''.join(css)+'</style></defs>')
        self.bounds: list[dict[str, object]] = []

    def rect(self, x_mm: float, y_mm: float, w_mm: float, h_mm: float,
             color: str) -> None:
        """Draw a rectangle; y coordinates are measured from the top."""
        x, y, w, h = (v * mm for v in (x_mm, y_mm, w_mm, h_mm))
        self.pdf.setFillColor(colors.HexColor(color))
        self.pdf.rect(x, HEIGHT-y-h, w, h, fill=1, stroke=0)
        self.svg.append(f'<rect x="{x:.6f}" y="{y:.6f}" width="{w:.6f}" '
                        f'height="{h:.6f}" fill="{color}"/>')

    def text(self, value: str, x_mm: float, top_mm: float,
             size: float = 11, bold: bool = False, color: str = INK,
             align: str = "left") -> float:
        """Write editable, selectable text and return its width in points."""
        font = BOLD if bold else REGULAR
        width = pdfmetrics.stringWidth(value, font, size)
        ascent = pdfmetrics.getFont(font).face.capHeight * size / 1000
        x, baseline = x_mm*mm, top_mm*mm+ascent
        if align == "right":
            x -= width
        self.pdf.setFillColor(colors.HexColor(color))
        self.pdf.setFont(font, size)
        self.pdf.drawString(x, HEIGHT-baseline, value)
        self.svg.append(
            f'<text x="{x:.6f}" y="{baseline:.6f}" fill="{color}" '
            f'font-family="MMBFlyer, Liberation Sans, Arial, sans-serif" font-size="{size}" '
            f'font-weight="{700 if bold else 400}">{escape(value)}</text>'
        )
        self.bounds.append({"text": value, "left": x/mm, "right": (x+width)/mm,
                            "top": top_mm, "bottom": (baseline+size*.22)/mm})
        return width

    def paragraph(self, value: str, x_mm: float, top_mm: float, width_mm: float,
                  size: float = 9.5, leading: float = 13.5,
                  color: str = MUTED) -> float:
        """Wrap prose using the actual PDF font metrics."""
        words = value.split()
        lines: list[str] = []
        current = ""
        for word in words:
            trial = f"{current} {word}".strip()
            if current and pdfmetrics.stringWidth(trial, REGULAR, size) > width_mm*mm:
                lines.append(current)
                current = word
            else:
                current = trial
        lines.append(current)
        for index, line in enumerate(lines):
            self.text(line, x_mm, top_mm+index*leading/mm, size, color=color)
        return top_mm+(len(lines)-1)*leading/mm+size/mm

    def artwork(self, x_mm: float, top_mm: float, width_mm: float) -> None:
        """Place the unchanged artwork, preserving its aspect ratio."""
        path = ROOT / "assets/cover_artwork.png"
        reader = ImageReader(str(path))
        iw, ih = reader.getSize()
        width = width_mm*mm
        height = width*ih/iw
        x, top = x_mm*mm, top_mm*mm
        self.pdf.drawImage(reader, x, HEIGHT-top-height, width, height, mask="auto")
        data = base64.b64encode(path.read_bytes()).decode()
        self.svg.append(f'<image x="{x:.6f}" y="{top:.6f}" width="{width:.6f}" '
                        f'height="{height:.6f}" preserveAspectRatio="xMidYMid meet" '
                        f'xlink:href="data:image/png;base64,{data}"/>')

    def qr(self, payload: str, x_mm: float, top_mm: float,
           size_mm: float = 28) -> None:
        """Render a real QR matrix with a four-module quiet zone on every side."""
        qr = QrCodeWidget(payload, barLevel="M")
        qr.qr.make()
        matrix = qr.qr.modules
        dimension = len(matrix)
        unit = size_mm / (dimension+8)
        self.svg.append(f'<a xlink:href="{escape(payload)}">')
        for row in range(dimension):
            for col in range(dimension):
                if matrix[row][col]:
                    self.rect(x_mm+(col+4)*unit, top_mm+(row+4)*unit,
                              unit, unit, "#000000")
        self.svg.append('</a>')

    def link(self, uri: str, x_mm: float, top_mm: float,
             width_mm: float, height_mm: float) -> None:
        """Make the whole associated QR-and-label area clickable in the PDF."""
        self.pdf.linkURL(uri, (x_mm*mm, HEIGHT-(top_mm+height_mm)*mm,
                              (x_mm+width_mm)*mm, HEIGHT-top_mm*mm),
                         relative=0, thickness=0)

    def finish(self) -> None:
        """Save both final formats and reject clipped text before delivery."""
        invalid = [box for box in self.bounds if float(box["left"]) < 14
                   or float(box["right"]) > 196 or float(box["bottom"]) > 291]
        if invalid:
            raise ValueError(f"Text exceeds the flyer grid: {invalid}")
        self.pdf.showPage()
        self.pdf.save()
        self.svg.append('</svg>')
        self.svg_path.write_text("\n".join(self.svg), encoding="utf-8")
        print(f"Created {self.pdf_path.name} and {self.svg_path.name}")


def build() -> None:
    """Build the English, single-sided A4 flyer."""
    layout = Layout()
    layout.rect(16, 10, 178, 1.2, YELLOW)
    layout.text("MixMeasureBuddy", 16, 17, 23.2, True)
    layout.text("OPEN-SOURCE / DIY", 194, 21, 7.7, True, MUTED, "right")

    layout.text("Mix by weight.", 16, 37, 35, True)
    layout.text("Make it your own.", 16, 51.5, 35, True)
    layout.text("The open-source cocktail scale for your home bar.", 16, 70, 11.3)

    layout.artwork(20, 81, 170)

    for feature in FEATURES:
        layout.rect(feature.x_mm, 210, 8, .9, YELLOW)
        layout.text(feature.title, feature.x_mm, 215, 11.6, True)
        layout.paragraph(feature.body, feature.x_mm, 222, feature.width_mm, 9.3, 13.2)

    layout.rect(16, 246, 178, .25, LINE)
    layout.qr(GITHUB, 13, 250, 28)
    layout.text("Get the build files", 47, 253.5, 10.4, True)
    layout.text("github.com/RBEGamer/", 47, 262.5, 8.1, color=MUTED)
    layout.text("MixMeasureBuddy", 47, 267, 8.1, color=MUTED)
    layout.link(GITHUB, 13, 250, 89, 29)

    layout.qr(WEBSITE, 109, 250, 28)
    layout.text("Explore the project", 143, 253.5, 10.4, True)
    layout.text("rbegamer.github.io/", 143, 262.5, 8.1, color=MUTED)
    layout.text("MixMeasureBuddy/", 143, 267, 8.1, color=MUTED)
    layout.link(WEBSITE, 109, 250, 85, 29)

    layout.text("Open-source DIY project. Assemble and calibrate before use.",
                16, 287, 7.5, color=MUTED)
    layout.finish()


if __name__ == "__main__":
    build()
