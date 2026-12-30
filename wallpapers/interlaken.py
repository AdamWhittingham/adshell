#!/usr/bin/env python3
"""Draws a contour map of the valley around Interlaken as a wallpaper.

Usage: interlaken.py [--style STYLE] [--highlight HEIGHTS] OUT_DIR WIDTHxHEIGHT [WIDTHxHEIGHT ...]
STYLE is one of these, or several such as terrain,tiltshift,lights:
  flat       lines on a subtle gradient (the default)
  tiltshift  sharp where the two lakes meet, blurred and darker further away
  terrain    light and shadow on the hills, lit from the north-west
  lights     a soft golden light for each building, brighter in the towns
             (from OpenStreetMap, (c) OpenStreetMap contributors, ODbL)
HEIGHTS are the lines to draw in green, separated by commas: "shore" for the
lake shores (the default), or a height above sea level in m or ft, such as
650m. The shores are then grey, unless "shore" is in the list too. The lakes
are at about 560 m. The lakes are always filled as flat, darker shapes.
Writes OUT_DIR/interlaken-WIDTHxHEIGHT.png for each size. The name also gets the
style if it is not flat, and the heights if they are not just the shore, e.g.
interlaken-2560x1440-terrain-1500m.png
"""
import argparse
import io
import json
import math
import urllib.parse
import urllib.request

import matplotlib
import numpy as np
from PIL import Image, ImageColor, ImageDraw, ImageFilter

matplotlib.use("Agg")
import matplotlib.pyplot as plt  # noqa: E402

# Lake Thun to the east end of Lake Brienz, and south to Lauterbrunnen
NORTH, WEST, SOUTH, EAST = 46.775, 7.60, 46.565, 8.12
ZOOM = 12
FOCUS = 46.6855, 7.8585  # Interlaken, between the two lakes
STYLES = ("flat", "tiltshift", "terrain", "lights")
BUILDINGS = "https://overpass-api.de/api/interpreter"
LAMP, GLOW = (255, 206, 128), (255, 170, 70)
TILES = "https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png"

BACKGROUND_TOP, BACKGROUND_BOTTOM = "#0b0c0f", "#06070b"
LINE, INDEX_LINE, GREEN = "#2b2c32", "#47484e", "#558b76"
LINE_STEP, INDEX_STEP = 75, 300  # metres
LAKE_LEVELS = 557, 560  # Lake Thun and Lake Brienz, as the height data has them
LAKE_FILL = "#050609"
LAKE_POINTS = (46.695, 7.720), (46.727, 7.970)  # a point in the middle of each lake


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


def buildings():
    """Returns the position of each building, as fractions of the area."""
    query = f'[out:json][timeout:180];way["building"]({SOUTH},{WEST},{NORTH},{EAST});out center;'
    request = urllib.request.Request(BUILDINGS, data=urllib.parse.urlencode({"data": query}).encode(),
                                     headers={"User-Agent": "interlaken-wallpaper"})
    with urllib.request.urlopen(request, timeout=200) as r:
        found = json.load(r)["elements"]
    return [position(e["center"]["lat"], e["center"]["lon"]) for e in found]


def crowding(points, width, height, cell):
    """Returns how built-up the surroundings of each point are, from 0 to 1."""
    x, y = np.array(points).T
    bins = height // cell + 1, width // cell + 1
    counts, _, _ = np.histogram2d(y, x, bins=bins, range=((0, bins[0] * cell), (0, bins[1] * cell)))
    counts = blur(counts, 1)
    near = counts[(y // cell).astype(int), (x // cell).astype(int)]
    return np.clip(np.sqrt(near / np.percentile(near, 85)), 0, 1)


def add_lights(image, points):
    """Adds a lamp at each point, brighter where there are many, with a warm glow."""
    width, height = image.size
    scale = min(width, height) / 1440
    points = [(x, y) for x, y in points if 0 <= x < width and 0 <= y < height]
    # Draw at three times the size and shrink, so that the lamps are smooth
    lamps = Image.new("L", (width * 3, height * 3))
    pen = ImageDraw.Draw(lamps)
    random = np.random.default_rng(2)
    for (x, y), busy in zip(points, crowding(points, width, height, max(1, round(20 * scale)))):
        radius = random.uniform(1.6, 2.6) * scale
        brightness = min(255, int((35 + 185 * busy) * random.uniform(0.8, 1.15)))
        pen.ellipse((x * 3 - radius, y * 3 - radius, x * 3 + radius, y * 3 + radius), fill=brightness)
    lamps = lamps.resize((width, height), Image.LANCZOS)
    light = np.asarray(image.convert("RGB"), dtype=np.float64) / 255
    for colour, radius, strength in ((GLOW, 14, 0.9), (GLOW, 4, 0.55), (LAMP, 0, 0.9)):
        layer = lamps.filter(ImageFilter.GaussianBlur(radius * scale)) if radius else lamps
        layer = np.clip(np.asarray(layer, dtype=np.float64) / 255 * strength, 0, 1)
        light = 1 - (1 - light) * (1 - layer[..., None] * np.array(colour) / 255)  # screen blend
    return Image.fromarray((light * 255).round().astype(np.uint8))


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


def position(lat, lon):
    """Returns a place as fractions of the width and height of the area."""
    left, top = tile_position(NORTH, WEST)
    right, bottom = tile_position(SOUTH, EAST)
    x, y = tile_position(lat, lon)
    return (x - left) / (right - left), (y - top) / (bottom - top)


def smoothstep(value, start, end):
    t = np.clip((value - start) / (end - start), 0, 1)
    return t * t * (3 - 2 * t)


def hillshade(dem, width, height, metres_per_pixel):
    """Returns how much lighter or darker than flat ground each pixel is."""
    dy, dx = np.gradient(dem, metres_per_pixel)
    dx, dy = dx * 1.6, dy * 1.6  # exaggerate the slopes
    east, south, up = -0.5, -0.5, math.sqrt(0.5)  # towards the sun
    shade = (-dx * east - dy * south + up) / np.sqrt(dx ** 2 + dy ** 2 + 1) - up
    image = Image.fromarray(shade.astype(np.float32), mode="F")
    return np.asarray(image.resize((width, height), Image.BICUBIC))


def add_relief(image, shade):
    """Lifts the dark background a little, so that there is room for shadows."""
    pixels = np.asarray(image.convert("RGB"), dtype=np.float64)
    light = 4 + np.where(shade > 0, shade * 70, shade * 12)
    pixels = np.clip(pixels + light[..., None], 0, 255)
    return Image.fromarray(pixels.astype(np.uint8)).convert("RGBA")


def tilt_shift(image, focus_x, focus_y):
    """Blurs and darkens the image further from the focus point."""
    width, height = image.size
    scale = min(width, height) / 1440
    y, x = np.mgrid[0:height, 0:width]
    # An ellipse, wider than it is tall, in units of the shorter side
    distance = np.hypot((x - focus_x * width) / 1.6, y - focus_y * height) / min(width, height)
    result = image
    for radius, start, end in ((2.5, 0.12, 0.3), (7, 0.3, 0.65)):
        mask = Image.fromarray((smoothstep(distance, start, end) * 255).astype(np.uint8))
        result = Image.composite(image.filter(ImageFilter.GaussianBlur(radius * scale)), result, mask)
    shadow = 1 - 0.55 * smoothstep(distance, 0.2, 0.9)
    pixels = np.asarray(result, dtype=np.float64) * shadow[..., None]
    noise = np.random.default_rng(1).random((height, width, 1))  # hides banding
    return Image.fromarray(np.clip(pixels + noise, 0, 255).astype(np.uint8))


def background(width, height):
    """Returns a vertical gradient, with noise so that it has no visible bands."""
    top, bottom = (np.array(ImageColor.getrgb(c)) for c in (BACKGROUND_TOP, BACKGROUND_BOTTOM))
    rows = np.linspace(top, bottom, height)[:, None, :]
    noise = np.random.default_rng(0).random((height, width, 1))
    return Image.fromarray((rows + noise).astype(np.uint8)).convert("RGBA")


def highlight(image, line):
    """Draws a green line with a soft glow onto the image."""
    # Blur only the alpha, because the clear pixels are white and turn the glow grey
    glow = Image.new("RGBA", line.size, GREEN)
    glow.putalpha(line.getchannel("A").filter(ImageFilter.GaussianBlur(6)).point(lambda a: int(a * 0.4)))
    image.alpha_composite(glow)
    image.alpha_composite(line)


def lake_mask(dem):
    """Returns where the lakes are. The data gives each one a single height."""
    water = np.logical_or.reduce([np.abs(dem - level) < 0.3 for level in LAKE_LEVELS])
    mask = Image.fromarray(water.astype(np.uint8) * 255)
    # Remove specks of low ground, then close small holes in the lakes
    for f in (ImageFilter.MinFilter(5), ImageFilter.MaxFilter(5), ImageFilter.MaxFilter(5), ImageFilter.MinFilter(5)):
        mask = mask.filter(f)
    # Keep only the water that joins a lake, not stray pieces of river
    for point in LAKE_POINTS:
        x, y = position(*point)
        ImageDraw.floodfill(mask, (int(x * mask.width), int(y * mask.height)), 128)
    return (np.asarray(mask) == 128).astype(np.float32)


def parse_heights(text):
    """Turns "shore,650m" into ["shore", 650.0]: heights in metres."""
    result = []
    for item in text.split(","):
        if item == "shore":
            result.append(item)
            continue
        unit = "ft" if item.endswith("ft") else "m"
        try:
            value = float(item.removesuffix(unit))
        except ValueError:
            raise argparse.ArgumentTypeError(f"not a height: {item}")
        if unit == "ft":
            value *= 0.3048
        if value <= max(LAKE_LEVELS):
            raise argparse.ArgumentTypeError(f"not above the lakes: {item}")
        result.append(value)
    return result


def parse_style(text):
    """Checks a style, or several separated by commas."""
    parts = text.split(",")
    if any(p not in STYLES for p in parts) or (len(parts) > 1 and "flat" in parts):
        raise argparse.ArgumentTypeError(f"not a style: {text}")
    return text


def draw(dem, width, height, style="flat", highlights=("shore",), town=()):
    # Crop to the screen's shape about the centre, then smooth so that the
    # lines are soft curves and not pixel steps
    water = lake_mask(dem)  # before the crop, which can cut off a lake point
    h, w = dem.shape
    lamps = list(town)
    focus_x, focus_y = position(*FOCUS)
    if w / h > width / height:
        crop = int(h * width / height)
        dem, water = (a[:, (w - crop) // 2:(w - crop) // 2 + crop] for a in (dem, water))
        focus_x = (focus_x * w - (w - crop) // 2) / crop
        lamps = [((x * w - (w - crop) // 2) / crop, y) for x, y in lamps]
    else:
        crop = int(w * height / width)
        dem, water = (a[(h - crop) // 2:(h - crop) // 2 + crop, :] for a in (dem, water))
        focus_y = (focus_y * h - (h - crop) // 2) / crop
        lamps = [(x, (y * h - (h - crop) // 2) / crop) for x, y in lamps]
    # Ground distance between pixels of the half-size image used below
    ground = 40075016 * math.cos(math.radians(FOCUS[0])) / (256 * 2 ** ZOOM)
    metres_per_pixel = ground * dem.shape[1] / (width // 2)
    water = Image.fromarray(water, mode="F")
    water = blur(np.asarray(water.resize((width // 2, height // 2), Image.BICUBIC), dtype=np.float64), 2)
    small = Image.fromarray(dem.astype(np.float32), mode="F")
    dem = blur(np.asarray(small.resize((width // 2, height // 2), Image.BICUBIC), dtype=np.float64), 3)

    image = background(width, height)
    if "terrain" in style:
        image = add_relief(image, hillshade(dem, width, height, metres_per_pixel))
    fill = np.clip((water - 0.3) / 0.4, 0, 1)
    fill = Image.fromarray((fill * 255).astype(np.uint8)).resize((width, height), Image.BICUBIC)
    image.paste(LAKE_FILL, (0, 0), fill)
    image.alpha_composite(contours(dem, width, height, np.arange(600, 4100, LINE_STEP), LINE, 0.9))
    image.alpha_composite(contours(dem, width, height, np.arange(600, 4100, INDEX_STEP), INDEX_LINE, 1.4))
    if "shore" not in highlights:
        image.alpha_composite(contours(water, width, height, [0.5], INDEX_LINE, 1.4))
    for level in highlights:
        if level == "shore":
            highlight(image, contours(water, width, height, [0.5], GREEN, 2.2))
        else:
            highlight(image, contours(dem, width, height, [level], GREEN, 2.2))
    image = image.convert("RGB")
    if "lights" in style:
        image = add_lights(image, [(x * width, y * height) for x, y in lamps])
    if "tiltshift" in style:
        image = tilt_shift(image, focus_x, focus_y)
    return image


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    parser.add_argument("--style", type=parse_style, default="flat")
    parser.add_argument("--highlight", default="shore", metavar="HEIGHTS")
    parser.add_argument("out_dir")
    parser.add_argument("sizes", nargs="+", metavar="WIDTHxHEIGHT")
    args = parser.parse_args()
    try:
        highlights = parse_heights(args.highlight)
    except argparse.ArgumentTypeError as error:
        parser.error(f"argument --highlight: {error}")
    names = [n for n, usual in ((args.style, "flat"), (args.highlight, "shore")) if n != usual]
    suffix = "".join(f"-{n.replace(',', '-')}" for n in names)
    dem = heights()
    town = buildings() if "lights" in args.style else ()
    for size in args.sizes:
        width, height = map(int, size.split("x"))
        draw(dem, width, height, args.style, highlights, town).save(f"{args.out_dir}/interlaken-{size}{suffix}.png")
