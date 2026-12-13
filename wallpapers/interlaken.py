#!/usr/bin/env python3
"""Draws a contour map of the valley around Interlaken as a wallpaper.

Usage: interlaken.py OUT_DIR WIDTHxHEIGHT [WIDTHxHEIGHT ...]
Writes OUT_DIR/interlaken-WIDTHxHEIGHT.png for each size.
"""
import io
import math
import sys
import urllib.request

import matplotlib
import numpy as np
from PIL import Image, ImageColor, ImageFilter

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

# Lake Thun to the east end of Lake Brienz, and south to Lauterbrunnen
NORTH, WEST, SOUTH, EAST = 46.775, 7.60, 46.565, 8.12
ZOOM = 12
TILES = "https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png"

BACKGROUND_TOP, BACKGROUND_BOTTOM = "#0a0e1a", "#02071c"
LINE, INDEX_LINE, GREEN = "#2f3448", "#505569", "#00e588"
LINE_STEP, INDEX_STEP = 75, 300  # metres
LAKE_LEVEL = 566  # metres, drawn in green


def tile_position(lat, lon):
    n = 2 ** ZOOM
    x = (lon + 180) / 360 * n
    y = (1 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2 * n
    return x, y


def heights():
    """Returns the height in metres of each point in the area."""
    left, top = tile_position(NORTH, WEST)
    right, bottom = tile_position(SOUTH, EAST)
    xs = range(int(left), int(right) + 1)
    ys = range(int(top), int(bottom) + 1)
    rows = []
    for y in ys:
        row = []
        for x in xs:
            with urllib.request.urlopen(TILES.format(z=ZOOM, x=x, y=y)) as r:
                rgb = np.asarray(Image.open(io.BytesIO(r.read())).convert("RGB"), dtype=np.float64)
            row.append(rgb[..., 0] * 256 + rgb[..., 1] + rgb[..., 2] / 256 - 32768)
        rows.append(np.hstack(row))
    dem = np.vstack(rows)
    return dem[int((top - ys[0]) * 256):int((bottom - ys[0]) * 256),
               int((left - xs[0]) * 256):int((right - xs[0]) * 256)]


def blur(a, sigma):
    r = int(3 * sigma)
    k = np.exp(-np.arange(-r, r + 1) ** 2 / (2 * sigma ** 2))
    k /= k.sum()
    a = np.pad(a, r, mode="edge")
    a = np.apply_along_axis(lambda v: np.convolve(v, k, "valid"), 0, a)
    return np.apply_along_axis(lambda v: np.convolve(v, k, "valid"), 1, a)


def contours(dem, width, height, levels, colour, line_width):
    fig = plt.figure(figsize=(width / 100, height / 100), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.axis("off")
    ax.contour(dem[::-1], levels=levels, colors=colour, linewidths=line_width,
               extent=(0, width, 0, height))
    ax.set_xlim(0, width)
    ax.set_ylim(0, height)
    buffer = io.BytesIO()
    fig.savefig(buffer, format="png", transparent=True)
    plt.close(fig)
    return Image.open(buffer).convert("RGBA")


def background(width, height):
    """Returns a vertical gradient, with noise so that it has no visible bands."""
    top, bottom = (np.array(ImageColor.getrgb(c)) for c in (BACKGROUND_TOP, BACKGROUND_BOTTOM))
    rows = np.linspace(top, bottom, height)[:, None, :]
    noise = np.random.default_rng(0).random((height, width, 1))
    return Image.fromarray((rows + noise).astype(np.uint8)).convert("RGBA")


def draw(dem, width, height):
    # Crop to the screen's shape about the centre, then smooth so that the
    # lines are soft curves and not pixel steps
    h, w = dem.shape
    if w / h > width / height:
        crop = int(h * width / height)
        dem = dem[:, (w - crop) // 2:(w - crop) // 2 + crop]
    else:
        crop = int(w * height / width)
        dem = dem[(h - crop) // 2:(h - crop) // 2 + crop, :]
    small = Image.fromarray(dem.astype(np.float32), mode="F")
    dem = blur(np.asarray(small.resize((width // 2, height // 2), Image.BICUBIC), dtype=np.float64), 3)

    image = background(width, height)
    image.alpha_composite(contours(dem, width, height, np.arange(600, 4100, LINE_STEP), LINE, 0.9))
    image.alpha_composite(contours(dem, width, height, np.arange(600, 4100, INDEX_STEP), INDEX_LINE, 1.4))
    lake = contours(dem, width, height, [LAKE_LEVEL], GREEN, 2.2)
    # Blur only the alpha, because the clear pixels are white and turn the glow grey
    glow = Image.new("RGBA", (width, height), GREEN)
    glow.putalpha(lake.getchannel("A").filter(ImageFilter.GaussianBlur(6)).point(lambda a: int(a * 0.75)))
    image.alpha_composite(glow)
    image.alpha_composite(glow)
    image.alpha_composite(lake)
    return image.convert("RGB")


if __name__ == "__main__":
    out_dir, sizes = sys.argv[1], sys.argv[2:]
    dem = heights()
    for size in sizes:
        width, height = map(int, size.split("x"))
        draw(dem, width, height).save(f"{out_dir}/interlaken-{size}.png")
