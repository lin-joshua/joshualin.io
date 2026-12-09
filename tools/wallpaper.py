#!/usr/bin/env python3
# /// script
# dependencies = ["numpy", "pillow>=11.3"]
# ///
"""Rebuild the picture behind the pages, the centre of the Milky Way, from
the full-size original.

    uv run tools/wallpaper.py

The original, assets/images/Roman (Galactic Center).jpeg, is 43442 by 51739
pixels (808 MB), far too large to serve or to keep in the repository
(.gitignore leaves it out). This makes the copies the pages use, in
assets/images/, at each width in WIDTHS, as AVIF and as JPEG (for browsers
without AVIF):

- galactic-center-<width>: the picture, dimmed to DIM as a whole, so that it
  sits behind the words rather than in front of them.
- galactic-center-held-<width>: the same, with its bright light eased down,
  shown only behind the column of text (site.css, "The picture behind").
  No pixel is brighter than CEILING (relative luminance), so the text,
  #e8e6df, stands out from every pixel by at least 7 to 1. Light fainter
  than KNEE, most of the stars and the dark lanes of dust, is not changed;
  above it, light rolls off smoothly towards CEILING. A pixel's red, green
  and blue are scaled together, so it keeps its colour.

It needs NumPy and Pillow, which `uv run` installs for it.
"""

import pathlib

import numpy as np
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
SOURCE = ROOT / "assets/images/Roman (Galactic Center).jpeg"
OUT = ROOT / "assets/images"

WIDTHS = (1280, 1920, 2560)
DIM = 0.8
CEILING = 0.066
KNEE = 0.03
JPEG_QUALITY = 80
AVIF_QUALITY = 60

# sRGB's weights for relative luminance.
LUMA = np.array([0.2126, 0.7152, 0.0722], dtype=np.float32)


def to_linear(c):
    return np.where(c <= 0.04045, c / 12.92, ((c + 0.055) / 1.055) ** 2.4)


def to_srgb(c):
    c = np.clip(c, 0, 1)
    return np.where(c <= 0.0031308, c * 12.92, 1.055 * c ** (1 / 2.4) - 0.055)


def held(srgb):
    """The picture with its light above KNEE eased down towards CEILING."""
    linear = to_linear(srgb)
    y = linear @ LUMA
    span = CEILING - KNEE
    eased = np.where(y <= KNEE, y, KNEE + span * (1 - np.exp(-(y - KNEE) / span)))
    scale = np.where(y > 0, eased / np.maximum(y, 1e-9), 1).astype(np.float32)
    return to_srgb(linear * scale[..., None])


def save(srgb, stem):
    image = Image.fromarray((np.clip(srgb, 0, 1) * 255 + 0.5).astype(np.uint8))
    image.save(f"{stem}.jpg", quality=JPEG_QUALITY, progressive=True, optimize=True)
    image.save(f"{stem}.avif", quality=AVIF_QUALITY, speed=4)


def main():
    Image.MAX_IMAGE_PIXELS = None
    original = Image.open(SOURCE)
    # Decode at a quarter of the size (about 10900 pixels wide), which JPEG
    # can do directly and quickly; every copy is smaller than that.
    original.draft("RGB", (original.width // 4, original.height // 4))
    original = original.convert("RGB")
    print(f"decoded {SOURCE.name} at {original.width} x {original.height}")

    for width in WIDTHS:
        height = round(original.height * width / original.width)
        small = original.resize((width, height), Image.LANCZOS)
        srgb = np.asarray(small, dtype=np.float32) / 255 * DIM
        save(srgb, OUT / f"galactic-center-{width}")
        save(held(srgb), OUT / f"galactic-center-held-{width}")
        print(f"wrote galactic-center-{width} and galactic-center-held-{width} ({width} x {height})")


if __name__ == "__main__":
    main()
