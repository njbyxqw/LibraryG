"""Compose a static Joy board art proof from exported theme sprites."""

import argparse
import re
import sys
from pathlib import Path

try:
    from PIL import Image, ImageDraw, ImageFont, ImageOps
except ImportError:
    sys.exit("preview_board.py requires a Python interpreter with Pillow installed.")


CELL = 82
COLUMNS = 6
ROWS = 8
PAPER = "#f7f5ef"
INK = "#26343b"
MUTED = "#52636a"
NEUTRAL = ("#d7dfdb", "#c2cfca")


def font(size):
    for name in ("DejaVuSans.ttf", "/System/Library/Fonts/Helvetica.ttc", "arial.ttf"):
        try:
            return ImageFont.truetype(name, size)
        except OSError:
            continue
    return ImageFont.load_default()


def read_sprites(directory):
    if not directory.is_dir():
        raise ValueError(f"missing packaged sprites directory: {directory}")
    sprites = {}
    for path in sorted(directory.glob("joy_*.png")):
        if not re.fullmatch(r"joy_(main_\d+|coin_\d+|box_\d+|cover|half|floor_light|floor_dark)", path.stem):
            continue
        with Image.open(path) as source:
            sprites[path.stem] = source.convert("RGBA")
    if not sprites:
        raise ValueError("no supported Joy board sprites in the package")
    return sprites


def place(canvas, sprite, x, y, width, height, bottom=False):
    icon = ImageOps.contain(sprite, (width, height), method=Image.Resampling.LANCZOS)
    top = height - icon.height if bottom else (height - icon.height) // 2
    canvas.alpha_composite(icon, (x + (width - icon.width) // 2, y + top))


def draw_cell(sprites, item, state, dark):
    tile = Image.new("RGBA", (CELL, CELL), NEUTRAL[dark])
    draw = ImageDraw.Draw(tile)
    floor = sprites.get("joy_floor_dark" if dark else "joy_floor_light")
    if floor is not None:
        tile.alpha_composite(floor.resize(tile.size, Image.Resampling.LANCZOS))
    draw.rectangle((0, 0, CELL - 1, CELL - 1), outline="#889a93")
    if item:
        place(tile, sprites[item], 5, 5, CELL - 10, CELL - 10)
    if state == "covered":
        if "joy_cover" in sprites:
            place(tile, sprites["joy_cover"], 0, 0, CELL, CELL)
        else:
            draw.rectangle((2, 2, CELL - 3, CELL - 3), fill="#8c9a98")
            draw.text((8, 8), "QA cover", font=font(11), fill=INK)
    elif state == "restricted":
        height = round(CELL * 0.44)
        if "joy_half" in sprites:
            place(tile, sprites["joy_half"], 0, CELL - height, CELL, height, bottom=True)
        else:
            draw.rectangle((1, CELL - height, CELL - 2, CELL - 2), fill="#8c9a98")
            draw.text((8, CELL - height + 5), "QA half", font=font(11), fill=INK)
    return tile


def render(sprites):
    left, top = 28, 98
    side = left + CELL * COLUMNS + 28
    canvas = Image.new("RGBA", (side + 314, top + CELL * ROWS + 28), PAPER)
    draw = ImageDraw.Draw(canvas)
    body = font(15)
    draw.text((left, 22), "Merge theme board proof", font=font(28), fill=INK)
    draw.text((left, 63), "6 x 8  /  illustrative layout  /  static art review", font=body, fill=MUTED)
    items = sorted(
        (key for key in sprites if re.fullmatch(r"joy_(main|coin|box)_\d+", key)),
        key=lambda name: ({"main": 0, "coin": 1, "box": 2}[name.split("_")[1]], int(name.split("_")[2])),
    )
    # Start with covered rows; the lower rows expose the items on alternating floors.
    cursor = 0
    for row in range(ROWS):
        for col in range(COLUMNS):
            state = "covered" if row < 2 else "restricted" if row == 2 or (row == 3 and col % 2 == 0) else "free"
            empty = row == ROWS - 1 and col in (2, 3)
            item = items[cursor % len(items)] if items and not empty else None
            tile = draw_cell(sprites, item, state, (row + col) % 2)
            canvas.alpha_composite(tile, (left + CELL * col, top + CELL * row))
            if state == "free" and item:
                cursor += 1

    draw.text((side, top), "Cover states", fill=INK, font=font(21))
    sample = items[0] if items else None
    draw.text((side, top + 35), sample or "QA empty cell", fill=MUTED, font=body)
    for index, (state, label) in enumerate((("covered", "Full cover"), ("restricted", "Restricted"), ("free", "Free"))):
        y = top + 73 + (CELL + 18) * index
        canvas.alpha_composite(draw_cell(sprites, sample, state, 0), (side, y))
        draw.text((side + CELL + 12, y + 28), label, fill=INK, font=body)

    y = top + 394
    draw.line((side, y, canvas.width - 24, y), fill="#b8c1bb")
    draw.text((side, y + 16), "QA neutral layers", fill=INK, font=font(17))
    missing = [name for key, name in (
        ("joy_floor_light", "Light floor"), ("joy_floor_dark", "Dark floor"),
        ("joy_cover", "Full cover"), ("joy_half", "Restricted overlay"),
    ) if key not in sprites]
    if not items:
        missing.append("Item  /  empty cell")
    for i, label in enumerate(missing or ["None"], 1):
        draw.text((side, y + 29 + i * 22), label, fill=MUTED, font=body)
    return canvas.convert("RGB")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package", type=Path)
    parser.add_argument("output", type=Path)
    args = parser.parse_args()
    directory = (args.package / "sprites").resolve()
    output = args.output.resolve()
    if output.suffix.lower() != ".png" or directory in output.parents:
        parser.error("choose an output PNG outside the packaged sprites directory")
    try:
        page = render(read_sprites(directory))
        output.parent.mkdir(parents=True, exist_ok=True)
        page.save(output)
    except (OSError, ValueError) as exc:
        parser.exit(1, f"preview_board.py: {exc}\n")
    print(output)


if __name__ == "__main__":
    main()
