"""Wrap the exported README section PNGs in animated SVGs.

GitHub only animates images, so each section becomes an SVG that embeds its own
PNG and reveals it in bands (clip rectangles) with staggered CSS animations.
Delays carry a per-section offset so the page builds top to bottom.

Usage:
    python scripts/section_svg.py
"""

from __future__ import annotations

import base64
import struct
from dataclasses import dataclass
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"
SCALE = 2  # PNGs are exported at 2x

CSS = (
    ".b{opacity:0;animation:up .8s cubic-bezier(.2,.7,.2,1) forwards}"
    ".s{opacity:0;animation:slide .8s cubic-bezier(.2,.7,.2,1) forwards}"
    ".f{opacity:0;animation:fade .9s ease-out forwards}"
    "@keyframes up{from{opacity:0;transform:translateY(14px)}to{opacity:1;transform:none}}"
    "@keyframes slide{from{opacity:0;transform:translateX(-18px)}to{opacity:1;transform:none}}"
    "@keyframes fade{from{opacity:0}to{opacity:1}}"
    "@media (prefers-reduced-motion:reduce){.b,.s,.f{opacity:1;animation:none}}"
)


@dataclass(frozen=True)
class Band:
    x: float
    y: float
    w: float
    h: float
    delay: float
    kind: str = "b"


def png_size(data: bytes) -> tuple[int, int]:
    width, height = struct.unpack(">II", data[16:24])
    return width // SCALE, height // SCALE


def render(png: bytes, bands: list[Band]) -> str:
    w, h = png_size(png)
    href = "data:image/png;base64," + base64.b64encode(png).decode()
    clips = "".join(
        f'<clipPath id="c{i}"><rect x="{b.x:g}" y="{b.y:g}" width="{b.w:g}" height="{b.h:g}"/></clipPath>'
        for i, b in enumerate(bands)
    )
    layers = "".join(
        f'<g clip-path="url(#c{i})"><use href="#art" class="{b.kind}" style="animation-delay:{b.delay:.2f}s"/></g>'
        for i, b in enumerate(bands)
    )
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" '
        f'width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
        f"<style>{CSS}</style>"
        f'<defs><image id="art" width="{w}" height="{h}" href="{href}"/>{clips}</defs>'
        f'<rect width="{w}" height="{h}" fill="#0d1117"/>{layers}</svg>'
    )


def full(w: float, h: float, delay: float, kind: str = "b") -> list[Band]:
    return [Band(0, 0, w, h, delay, kind)]


SECTIONS: dict[str, list[Band]] = {
    "hero": [
        Band(0, 0, 1280, 150, 0.00, "f"),
        Band(0, 150, 1280, 175, 0.15),
        Band(0, 325, 1280, 125, 0.35),
        Band(0, 450, 640, 150, 0.55),
        Band(640, 450, 640, 150, 0.65),
    ],
    "work": full(1280, 120, 1.10, "f"),
    "work-01": full(960, 140, 1.20, "s"),
    "work-01-link": full(320, 140, 1.40, "f"),
    "work-02": full(960, 140, 1.30, "s"),
    "work-02-link": full(320, 140, 1.50, "f"),
    "work-03-row": [Band(0, 0, 960, 140, 1.40, "s"), Band(960, 0, 320, 140, 1.60, "f")],
    "work-04": full(960, 140, 1.50, "s"),
    "work-04-link": full(320, 140, 1.70, "f"),
    "work-05": full(960, 140, 1.60, "s"),
    "work-05-link": full(320, 140, 1.80, "f"),
    "stack": [
        Band(0, 0, 1280, 130, 1.90, "f"),
        Band(0, 130, 522, 250, 2.00),
        Band(522, 130, 355, 250, 2.10),
        Band(877, 130, 403, 250, 2.20),
    ],
    "contact": [Band(0, 0, 720, 280, 2.30), Band(720, 0, 560, 280, 2.45)],
}


def main() -> None:
    for name, bands in SECTIONS.items():
        png = (ASSETS / f"{name}.png").read_bytes()
        (ASSETS / f"{name}.svg").write_text(render(png, bands) + "\n")
    print(f"section_svg: wrote {len(SECTIONS)} animated sections")


if __name__ == "__main__":
    main()
