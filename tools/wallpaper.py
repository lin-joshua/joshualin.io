#!/usr/bin/env python3
# /// script
# dependencies = ["numpy", "pillow>=11.3"]
# ///
"""The picture behind the pages: the candidates, and which one the site shows.

    uv run tools/wallpaper.py                    list the candidates, and which page shows which
    uv run tools/wallpaper.py use orion-nebula   show a candidate on every page
    uv run tools/wallpaper.py use orion-nebula index.html
                                                 show a candidate on some pages only
    uv run tools/wallpaper.py use none           show no picture: the plain background, --background in site.css
    uv run tools/wallpaper.py build [NAME ...]   remake candidates' images from their originals

Each candidate in WALLPAPERS is a photograph whose original is far too large
to serve or to keep in the repository (.gitignore leaves the originals out).
`build` makes the copies the pages use, in assets/images/, at each width in
WIDTHS, as AVIF and as JPEG (for browsers without AVIF):

- <name>-<width>: the picture, dimmed to the candidate's `dim` as a whole, so
  that it sits behind the words rather than in front of them.
- <name>-held-<width>: the same, with its bright light eased down, shown only
  behind the column of text (site.css, "The picture behind"). No pixel is
  brighter than CEILING (relative luminance), so the text, #e8e6df, stands
  out from every pixel by at least 7 to 1. Light fainter than KNEE, most of
  the stars and the dark lanes of dust, is not changed; above it, light
  rolls off smoothly towards CEILING. A pixel's red, green and blue are
  scaled together, so it keeps its colour.

After writing them it reads the held copies back and reports how far the
text stands out from them, as compressing them brightens a few pixels.

The copies of every candidate are kept in the repository, so `use` needs no
original: it rewrites the picture's markup in each page it is given (all of
PAGES by default), between the "Wallpaper" comments, with the candidate's
files, its framing and the `sizes` its shape calls for, and the page's
<meta name="wallpaper">, which names the picture for the page's <head>.
Visitors cannot change the picture: each page shows the candidate last
chosen for it with `use`. Pages may show different candidates.

It needs NumPy and Pillow, which `uv run` installs for it.
"""

import argparse
import math
import pathlib
import re
import sys
from dataclasses import dataclass

import numpy as np
from PIL import Image

ROOT = pathlib.Path(__file__).resolve().parent.parent
IMAGES = ROOT / "assets/images"
PAGES = (ROOT / "index.html", ROOT / "anthology.html")


@dataclass(frozen=True)
class Wallpaper:
    original: str  # its file in assets/images/
    title: str  # for the comment in the pages
    dim: float  # the whole picture is multiplied by this
    focus: str  # object-position: the point kept in view when the window cuts the picture
    focus_narrow: str  # the same, in windows under 600px wide


WALLPAPERS = {
    "galactic-center": Wallpaper(
        original="Roman (Galactic Center).jpeg",
        title="The centre of the Milky Way",
        dim=0.8,
        # Its orange core low in the window, under a page's opening lines; on
        # a phone, the left middle of the picture, where the core is.
        focus="32% 55%",
        focus_narrow="24% 50%",
    ),
    "orion-nebula": Wallpaper(
        original="Roman (Orion Nebula).jpeg",
        title="The Orion Nebula",
        # Darker than the Galactic Center away from its heart, so dimmed less.
        dim=0.92,
        # The bright heart of the nebula below a page's opening lines; on a
        # phone, the middle of the picture, where the heart is.
        focus="50% 18%",
        focus_narrow="52% 50%",
    ),
}

WIDTHS = (1280, 1920, 2560)
CEILING = 0.066
KNEE = 0.03
JPEG_QUALITY = 80
AVIF_QUALITY = 60
TEXT = "#e8e6df"

START = "<!-- Wallpaper:"
END = "<!-- /Wallpaper -->"
BLOCK = re.compile(r"^[ \t]*<!-- Wallpaper:.*?<!-- /Wallpaper -->[ \t]*$", re.S | re.M)
META = re.compile(r'<meta name="wallpaper" content="([^"]*)">')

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


def contrast(path):
    """How far the text stands out from the picture at `path`: at the worst
    pixel, and at the worst but for one pixel in a thousand."""
    srgb = np.asarray(Image.open(path).convert("RGB"), dtype=np.float32) / 255
    y = to_linear(srgb) @ LUMA
    text = to_linear(np.array([int(TEXT[i : i + 2], 16) for i in (1, 3, 5)], dtype=np.float32) / 255) @ LUMA
    ratio = (text + 0.05) / (y + 0.05)
    return float(ratio.min()), float(np.percentile(ratio, 0.1))


def save(srgb, stem):
    image = Image.fromarray((np.clip(srgb, 0, 1) * 255 + 0.5).astype(np.uint8))
    image.save(f"{stem}.jpg", quality=JPEG_QUALITY, progressive=True, optimize=True)
    image.save(f"{stem}.avif", quality=AVIF_QUALITY, speed=4)


def build(name):
    wallpaper = WALLPAPERS[name]
    source = IMAGES / wallpaper.original
    if not source.exists():
        sys.exit(f"{name}: its original, {source.relative_to(ROOT)}, is not there")
    Image.MAX_IMAGE_PIXELS = None
    original = Image.open(source)
    # Decode at a quarter of the size, which JPEG can do directly and
    # quickly; every copy is smaller than that.
    original.draft("RGB", (original.width // 4, original.height // 4))
    original = original.convert("RGB")
    print(f"{name}: decoded {source.name} at {original.width} x {original.height}")

    for width in WIDTHS:
        height = round(original.height * width / original.width)
        small = original.resize((width, height), Image.LANCZOS)
        srgb = np.asarray(small, dtype=np.float32) / 255 * wallpaper.dim
        save(srgb, IMAGES / f"{name}-{width}")
        save(held(srgb), IMAGES / f"{name}-held-{width}")
        report = "; ".join(
            "{} {:.1f}:1 at the worst pixel, {:.1f}:1 at 99.9%".format(
                kind, *contrast(IMAGES / f"{name}-held-{width}.{kind}")
            )
            for kind in ("avif", "jpg")
        )
        print(f"{name}: wrote {width} x {height}; the text over the held copy: {report}")


def files(name):
    return [
        IMAGES / f"{name}{copy}-{width}.{kind}"
        for copy in ("", "-held")
        for width in WIDTHS
        for kind in ("avif", "jpg")
    ]


# The name `use` takes for no picture: the page shows its plain background.
NONE = "none"


def markup(name):
    if name == NONE:
        return "\n".join(
            [
                f"    {START} none; the page shows its plain background.",
                "         Written by `uv run tools/wallpaper.py use none`. -->",
                f"    {END}",
            ]
        )
    wallpaper = WALLPAPERS[name]
    width, height = Image.open(IMAGES / f"{name}-{WIDTHS[0]}.jpg").size
    # With object-fit: cover, a window of a narrower shape than the picture
    # shows it as tall as the window, and as wide as the picture's shape
    # makes it; a window of a wider shape shows it as wide as the window.
    divisor = math.gcd(width, height)
    sizes = (
        f"(max-aspect-ratio: {width // divisor}/{height // divisor}) "
        f"{math.ceil(100 * width / height)}vh, 100vw"
    )
    style = f"--focus: {wallpaper.focus}; --focus-narrow: {wallpaper.focus_narrow}"

    def picture(stem, classes):
        def srcset(kind):
            return ", ".join(f"./assets/images/{stem}-{w}.{kind} {w}w" for w in WIDTHS)

        return [
            f'    <div class="{classes}" style="{style}" aria-hidden="true">',
            "      <picture>",
            f'        <source type="image/avif" srcset="{srcset("avif")}" sizes="{sizes}">',
            f'        <img src="./assets/images/{stem}-{WIDTHS[1]}.jpg" srcset="{srcset("jpg")}" '
            f'sizes="{sizes}" alt="">',
            "      </picture>",
            "    </div>",
        ]

    return "\n".join(
        [
            f"    {START} {wallpaper.title}. Behind the words, a copy with its",
            '         bright light eased down (site.css, "The picture behind").',
            f"         Written by `uv run tools/wallpaper.py use {name}`. -->",
            *picture(name, "wallpaper"),
            *picture(f"{name}-held", "wallpaper wallpaper-held"),
            f"    {END}",
        ]
    )


def use(name, pages):
    missing = [] if name == NONE else [path.name for path in files(name) if not path.exists()]
    if missing:
        sys.exit(f"{name}: not built (missing {', '.join(missing)}); run `uv run tools/wallpaper.py build {name}`")
    block = markup(name)
    # Check every page before changing any, so a page in the wrong shape
    # leaves them all as they were.
    texts = {}
    for page in pages:
        text = page.read_text()
        for pattern, what in ((BLOCK, f"{START} ... {END} block"), (META, '<meta name="wallpaper">')):
            found = len(pattern.findall(text))
            if found != 1:
                sys.exit(f"{page.name}: expected one {what}, found {found}")
        texts[page] = text
    for page, text in texts.items():
        text = BLOCK.sub(lambda _: block, text)
        text = META.sub(f'<meta name="wallpaper" content="{name}">', text)
        page.write_text(text)
        print(f"{page.name}: now shows {'no picture' if name == NONE else name}")


def show():
    shown = {}
    for page in PAGES:
        match = META.search(page.read_text())
        shown[page.name] = match.group(1) if match else None
    for name, wallpaper in WALLPAPERS.items():
        pages = [page for page, value in shown.items() if value == name]
        if pages:
            state = "shown on " + ", ".join(pages)
        else:
            state = "built" if all(path.exists() for path in files(name)) else "not built"
        print(f"{name:18} {wallpaper.title:30} {state}")
    bare = [page for page, value in shown.items() if value == NONE]
    if bare:
        print(f"{NONE:18} {'No picture':30} shown on {', '.join(bare)}")


def main():
    parser = argparse.ArgumentParser(description="The picture behind the pages.")
    commands = parser.add_subparsers(dest="command")
    commands.add_parser("list", help="list the candidates, and which page shows which (the default)")
    using = commands.add_parser("use", help="show a candidate on every page, or on the pages named")
    using.add_argument("name", choices=[*WALLPAPERS, NONE])
    using.add_argument("pages", nargs="*", metavar="PAGE", help=f"any of {', '.join(p.name for p in PAGES)}; default: all")
    building = commands.add_parser("build", help="remake candidates' images from their originals")
    building.add_argument("names", nargs="*", metavar="NAME", help=f"any of {', '.join(WALLPAPERS)}; default: all")
    args = parser.parse_args()

    if args.command == "use":
        by_name = {page.name: page for page in PAGES}
        unknown = [page for page in args.pages if page not in by_name]
        if unknown:
            parser.error(f"no such page: {', '.join(unknown)} (choose from {', '.join(by_name)})")
        use(args.name, [by_name[page] for page in args.pages] or PAGES)
    elif args.command == "build":
        unknown = [name for name in args.names if name not in WALLPAPERS]
        if unknown:
            parser.error(f"no such candidate: {', '.join(unknown)} (choose from {', '.join(WALLPAPERS)})")
        for name in args.names or WALLPAPERS:
            build(name)
    else:
        show()


if __name__ == "__main__":
    main()
