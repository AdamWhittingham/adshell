#!/usr/bin/env python3
"""Writes the Adcode Plasma theme. It removes the background of the dock, draws
short lines under open apps, and gives the status pill (the top panel), the
desktop widgets, KRunner and the other pop-ups a rounded, neutral background.
Highlights and focused search fields are grey instead of the accent colour.
Everything else falls back to Breeze.

Usage: plasma-theme.py [data dir]  (default: ~/.local/share)
"""

import gzip
import json
import os
import sys
import xml.etree.ElementTree as ET

NS = "http://www.w3.org/2000/svg"
ET.register_namespace("", NS)
BASE = "/usr/share/plasma/desktoptheme/default"
ACCENT = "#00e588"
RADIUS = 14
PILL_OPACITY = 0.55
WIDGET_OPACITY = {"": 0.7, "translucent/": 0.45}
PADDING = 6
NEUTRAL = "#121419"  # pop-ups and widgets: darker and less blue than the windows
# Folder: opacity of pop-ups. "translucent" is used when the background is blurred
DIALOG_OPACITY = {"": 0.95, "translucent/": 0.8}
LINE = 5  # width of the line under an open app
FOCUS_LINE = 16


def add(parent, tag, **attributes):
    return ET.SubElement(parent, f"{{{NS}}}{tag}", {k.rstrip("_").replace("_", "-"): str(v) for k, v in attributes.items()})


def load(path):
    return ET.ElementTree(ET.fromstring(gzip.open(path).read()))


def stretch(root):
    """Plasma leaves seams between tiles, so stretch the frame pieces instead."""
    for parent in list(root.iter()):
        for child in list(parent):
            if child.get("id") == "hint-tile-center":
                parent.remove(child)
    add(root, "rect", id="hint-stretch-borders", x=0, y=700, width=1, height=1, fill="none")


def hints(root, prefix, y, top, side):
    for name in ("top", "bottom", "left", "right"):
        width, height = (side, 1) if name in ("left", "right") else (1, top)
        add(root, "rect", id=f"{prefix}hint-{name}-margin", x=0, y=y, width=width, height=height, fill="none")


def rounded_frame(root, prefix, colour, opacity, x, y):
    """A nine-part rounded rectangle."""
    r, n = RADIUS, 32
    parts = {
        "topleft": (0, 0, f"M0 {r}A{r} {r} 0 0 1 {r} 0V{r}Z"),
        "top": (r, 0, f"M0 0H{n}V{r}H0Z"),
        "topright": (r + n, 0, f"M0 0A{r} {r} 0 0 1 {r} {r}H0Z"),
        "left": (0, r, f"M0 0H{r}V{n}H0Z"),
        "center": (r, r, f"M0 0H{n}V{n}H0Z"),
        "right": (r + n, r, f"M0 0H{r}V{n}H0Z"),
        "bottomleft": (0, r + n, f"M{r} {r}A{r} {r} 0 0 1 0 0H{r}Z"),
        "bottom": (r, r + n, f"M0 0H{n}V{r}H0Z"),
        "bottomright": (r + n, r + n, f"M{r} 0A{r} {r} 0 0 1 0 {r}V0Z"),
    }
    for name, (px, py, shape) in parts.items():
        group = add(root, "g", id=prefix + name, transform=f"translate({x + px} {y + py})")
        if colour.startswith("#"):
            add(group, "path", d=shape, fill=colour, fill_opacity=opacity)
        else:
            add(group, "path", d=shape, class_=colour, fill="currentColor", fill_opacity=opacity)


def panel(source, destination):
    """Adds frames for the bottom panel ("south": clear) and the top one ("north")."""
    tree = load(source)
    root = tree.getroot()
    # An invisible dock has no background and no blur area
    rounded_frame(root, "south-", "ColorScheme-Background", 0, 0, 200)
    rounded_frame(root, "mask-south-", "ColorScheme-Text", 0, 100, 200)
    # KWin blurs the whole window if the area is empty, so give it one pixel
    corner = next(g for g in root.iter() if g.get("id") == "mask-south-topleft")
    add(corner, "rect", width=1, height=1, fill="#000000")
    hints(root, "south-", 320, top=PADDING, side=PADDING + 4)
    rounded_frame(root, "north-", "ColorScheme-Background", PILL_OPACITY, 0, 400)
    rounded_frame(root, "mask-north-", "ColorScheme-Text", 1, 100, 400)  # blur area
    hints(root, "north-", 520, top=2, side=10)
    stretch(root)
    tree.write(destination)


def dialog(source, destination, opacity):
    """Rounds the background of pop-ups and desktop widgets."""
    tree = load(source)
    root = tree.getroot()
    names = ("topleft", "top", "topright", "left", "center", "right", "bottomleft", "bottom", "bottomright")
    # Desktop widgets have a second frame for when the background is blurred
    blurred = any(e.get("id") == "blurred-center" for e in root.iter())
    prefixes = ("", "mask-") + (("blurred-", "blurred-mask-") if blurred else ())
    frame = {prefix + name for prefix in prefixes for name in names}
    for parent in list(root.iter()):
        for child in list(parent):
            if child.get("id") in frame:
                parent.remove(child)
    rounded_frame(root, "", NEUTRAL, opacity, 0, 200)
    rounded_frame(root, "mask-", "ColorScheme-Text", 1, 100, 200)  # blur area
    if blurred:
        rounded_frame(root, "blurred-", NEUTRAL, opacity, 0, 600)
        rounded_frame(root, "blurred-mask-", "ColorScheme-Text", 1, 100, 600)
    stretch(root)
    tree.write(destination)


def highlight(destination):
    """Makes the selected row in lists a soft tile with no outline."""
    tree = load(f"{BASE}/widgets/viewitem.svgz")
    root = tree.getroot()
    states = {"hover": 0.08, "selected": 0.1, "selected+hover": 0.13}
    names = ("topleft", "top", "topright", "left", "center", "right", "bottomleft", "bottom", "bottomright")
    frame = {f"{state}-{name}" for state in states for name in names}
    for parent in list(root.iter()):
        for child in list(parent):
            if child.get("id") in frame:
                parent.remove(child)
    for index, (state, opacity) in enumerate(states.items()):
        for row, row_name in enumerate(("top", "", "bottom")):
            for column, column_name in enumerate(("left", "", "right")):
                name = (row_name + column_name) or "center"
                group = add(root, "g", id=f"{state}-{name}", transform=f"translate({column * 10} {300 + index * 40 + row * 10})")
                add(group, "rect", width=10, height=10, fill="#ffffff", fill_opacity=opacity)
    stretch(root)
    tree.write(destination)


def search_field(destination):
    """Draws the outline of a focused or hovered text field in grey."""
    svg = gzip.open(f"{BASE}/widgets/lineedit.svgz").read().decode()
    for name in ("ColorScheme-ViewFocus", "ColorScheme-ViewHover"):
        svg = svg.replace(f'class="{name}"', 'class="ColorScheme-Frame"')
    with open(destination, "w") as file:
        file.write(svg)


def tasks(destination):
    """Replaces the highlight boxes on the task icons with lines."""
    tree = load(f"{BASE}/widgets/tasks.svgz")
    root = tree.getroot()
    # state: (line colour, line width, background opacity)
    states = {
        "normal": (ACCENT, LINE, 0),
        "focus": (ACCENT, FOCUS_LINE, 0),
        "hover": (None, LINE, 0.12),
        "minimized": ("#8a90a6", LINE, 0),
        "attention": ("#f67400", LINE, 0),
    }
    for parent in list(root.iter()):
        for child in list(parent):
            if child.get("id", "").startswith(tuple(f"{state}-" for state in states)):
                parent.remove(child)
    for index, (state, (colour, line, background)) in enumerate(states.items()):
        y = 200 + index * 80
        # Wide corners leave a middle piece about as wide as the line
        side = (52 - line) // 2
        columns = (("left", 0, side), ("", side, 10), ("right", side + 10, side))
        for row_index, row in enumerate(("top", "", "bottom")):
            for column, x, width in columns:
                name = (row + column) or "center"
                group = add(root, "g", id=f"{state}-{name}", transform=f"translate({x} {y + row_index * 10})")
                add(group, "rect", width=width, height=10, fill="#ffffff", fill_opacity=background)
                if row == "bottom" and not column and colour:
                    add(group, "rect", y=7, width=width, height=3, fill=colour)
        hints(root, f"{state}-", y + 40, top=4, side=4)
    stretch(root)
    tree.write(destination)


def build(data_dir):
    theme = os.path.join(data_dir, "plasma/desktoptheme/adcode")
    for folder in ("widgets", "translucent/widgets"):
        os.makedirs(f"{theme}/{folder}", exist_ok=True)
        panel(f"{BASE}/{folder}/panel-background.svgz", f"{theme}/{folder}/panel-background.svg")
    for folder, opacity in DIALOG_OPACITY.items():
        os.makedirs(f"{theme}/{folder}dialogs", exist_ok=True)
        dialog(f"{BASE}/{folder}dialogs/background.svgz", f"{theme}/{folder}dialogs/background.svg", opacity)
    for folder, opacity in WIDGET_OPACITY.items():
        dialog(f"{BASE}/widgets/background.svgz" if not folder else f"{BASE}/{folder}widgets/background.svgz",
               f"{theme}/{folder}widgets/background.svg", opacity)
    highlight(f"{theme}/widgets/viewitem.svg")
    search_field(f"{theme}/widgets/lineedit.svg")
    tasks(f"{theme}/widgets/tasks.svg")
    with open(f"{theme}/metadata.json", "w") as file:
        json.dump({"KPlugin": {"Id": "adcode", "Name": "Adcode", "Version": "1"}, "X-Plasma-API": "5.0"}, file)
    with open(f"{theme}/plasmarc", "w") as file:
        file.write("[AdaptiveTransparency]\nenabled=true\n")


if __name__ == "__main__":
    build(sys.argv[1] if len(sys.argv) > 1 else os.path.expanduser("~/.local/share"))
