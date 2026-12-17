#!/usr/bin/env python3
"""Snowman on his first beach job: the melting ice cream seller.

The entry is one square picture. This program takes the artwork that
ships in this repository, frames it as an exact 1024x1024 square, and
writes it to /output/entry.png (or to $MAKEFUN_OUTPUT_DIR/entry.png
when that variable is set), always under the 1 MiB gate.

The joke has to read in one glance, so the framing keeps the whole
scene: the proud grin, the striped apron, the triple scoop, the
dripping arm and the puddle he is standing in while he waves like
nothing is wrong.
"""

import os
import sys

SIZE = 1024
MAX_BYTES = 1024 * 1024  # the gate: at most 1 MiB
HERE = os.path.dirname(os.path.abspath(__file__))
ARTWORK = os.path.join(HERE, "artwork.png")


def output_path():
    """Where the entry picture goes.

    The grader reads /output/entry.png. MAKEFUN_OUTPUT_DIR, when set,
    overrides the directory so the same program can be run locally
    without touching /output.
    """
    directory = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    return os.path.join(directory, "entry.png")


def square_crop(image):
    """Center-crop to a square, then resize to SIZE x SIZE.

    The artwork is already square, so the crop is a no-op in practice,
    but doing it anyway keeps the program honest if the source art is
    ever replaced with a rectangle: the subject sits in the middle,
    so a center crop loses only edges, never the snowman.
    """
    from PIL import Image

    width, height = image.size
    side = min(width, height)
    left = (width - side) // 2
    top = (height - side) // 2
    cropped = image.crop((left, top, left + side, top + side))
    if cropped.size != (SIZE, SIZE):
        cropped = cropped.resize((SIZE, SIZE), Image.LANCZOS)
    return cropped


def encode_under_gate(image, path):
    """Save as PNG, shrinking the palette until it fits the gate.

    A full-colour 1024x1024 watercolour PNG is several megabytes, far
    over 1 MiB. Quantising to an adaptive palette keeps the colours
    that matter (sky, sea, apron stripes, carrot) and drops the rest.
    We try the richest palette first and step down only as far as the
    byte budget forces us to, so the picture stays as faithful as the
    gate allows.
    """
    from PIL import Image

    rgb = image.convert("RGB")
    for colours in (256, 192, 128, 96, 64):
        quantised = rgb.quantize(colors=colours, method=Image.MEDIANCUT)
        quantised.save(path, format="PNG", optimize=True)
        if os.path.getsize(path) <= MAX_BYTES:
            return colours
    raise RuntimeError("could not fit the picture under 1 MiB")


def main():
    from PIL import Image

    if not os.path.isfile(ARTWORK):
        print(f"missing artwork: {ARTWORK}", file=sys.stderr)
        return 1

    destination = output_path()
    os.makedirs(os.path.dirname(destination) or ".", exist_ok=True)

    with Image.open(ARTWORK) as source:
        framed = square_crop(source.convert("RGB"))

    # A gentle lift before quantising: palette reduction flattens
    # watercolour a little, so a touch more colour and sharpness up
    # front keeps the apron stripes and the sea lively afterwards,
    # without pushing the snowman's whites into glare.
    from PIL import ImageEnhance

    framed = ImageEnhance.Color(framed).enhance(1.08)
    framed = ImageEnhance.Sharpness(framed).enhance(1.15)

    colours = encode_under_gate(framed, destination)
    size = os.path.getsize(destination)
    assert framed.size == (SIZE, SIZE), framed.size
    assert size <= MAX_BYTES, size
    print(f"wrote {destination}: {SIZE}x{SIZE}, {size} bytes, "
          f"{colours}-colour palette")
    return 0


if __name__ == "__main__":
    sys.exit(main())
