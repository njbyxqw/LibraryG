"""Proof the TS prototype panel with package art in its serialized RectTransforms."""

import argparse
import re
from dataclasses import dataclass
from pathlib import Path

from preview_board import CELL, COLUMNS, ROWS, Image, ImageDraw, ImageOps, draw_cell, font


PREFAB = "Assets/Module/Activity/MergeTwo/ResDLC/Default/Gameplay/Prefab/UIActMergeJoyPanel.prefab"
ART = "Assets/Game/MergeTwo/Res/Joy"
SCALE = 0.39
PAPER = "#f7f5ef"
DARK = "#26343b"
DEFAULT_CANVAS_PPU = 100.0


def vector(block, key):
    pair = re.search(rf"^  {key}: \{{x: ([^,]+), y: ([^}}]+)\}}", block, re.M)
    if not pair:
        raise ValueError(f"incomplete prefab RectTransform: {key}")
    return tuple(map(float, pair.groups()))


def number(block, key, default):
    match = re.search(rf"^  {key}: ([^\n]+)", block, re.M)
    return type(default)(match[1]) if match else default


@dataclass
class SpriteInfo:
    name: str
    border: tuple
    ppu: float


@dataclass
class Node:
    name: str
    transform: str
    children: list
    sprite: str
    preserve_aspect: bool
    has_graphic: bool
    has_text: bool
    image_type: int
    fill_method: int
    fill_origin: int
    fill_amount: float
    fill_center: bool
    ppu_multiplier: float
    info: SpriteInfo | None


def panel_tree(project):
    data = (project / PREFAB).read_text(encoding="utf-8")
    guids = {}
    for meta in (project / ART).glob("*.png.meta"):
        data_meta = meta.read_text(encoding="utf-8")
        guid = re.search(r"^guid: (\w+)", data_meta, re.M)
        if guid:
            border = re.search(r"^  spriteBorder: \{x: ([^,]+), y: ([^,]+), z: ([^,]+), w: ([^}]+)\}", data_meta, re.M)
            if not border:
                raise ValueError(f"missing sprite border in {meta}")
            guids[guid[1]] = SpriteInfo(meta.name[:-9], tuple(map(float, border.groups())),
                                       number(data_meta, "spritePixelsToUnits", 100.0))
    if not guids:
        raise ValueError(f"missing target Joy sprite metadata: {project / ART}")
    names, rects, components = {}, {}, {}
    for kind, doc_id, block in re.findall(r"^--- !u!(\d+) &(-?\d+)\n(.*?)(?=^--- |\Z)", data, re.S | re.M):
        if kind == "1":
            names[doc_id] = re.search(r"^  m_Name: ([^\n]*)", block, re.M)[1]
        elif kind in ("224", "114"):
            owner = re.search(r"  m_GameObject: \{fileID: (\d+)", block)[1]
            if kind == "224":
                rects[doc_id] = (owner, block)
            else:
                components.setdefault(owner, []).append(block)
    nodes = {}
    for doc_id, (owner, block) in rects.items():
        graphics = "\n".join(components.get(owner, []))
        sprite = re.search(r"^  m_Sprite: \{fileID: \d+, guid: (\w+)", graphics, re.M)
        children = re.search(r"^  m_Children:([^\n]*(?:\n  - \{fileID: \d+\})*)", block, re.M)[1]
        info = guids.get(sprite[1]) if sprite else None
        nodes[doc_id] = Node(
            names[owner], block, re.findall(r"fileID: (\d+)", children),
            info.name if info else "",
            "  m_PreserveAspect: 1" in graphics, "  m_Sprite:" in graphics, "  m_text:" in graphics,
            number(graphics, "m_Type", 0), number(graphics, "m_FillMethod", 0),
            number(graphics, "m_FillOrigin", 0), number(graphics, "m_FillAmount", 1.0),
            bool(number(graphics, "m_FillCenter", 1)), number(graphics, "m_PixelsPerUnitMultiplier", 1.0), info,
        )
    panel = next((key for key, value in nodes.items() if value.name == "Panel"), None)
    if panel is None:
        raise ValueError("missing prototype Panel")
    return nodes, panel


def bounds(parent, node):
    # Unity local Y points upwards. Reconstruct the pivot in the parent rectangle.
    x, y, w, h = parent
    amin, amax, pivot, offset, delta = (
        vector(node.transform, key) for key in ("m_AnchorMin", "m_AnchorMax", "m_Pivot", "m_AnchoredPosition", "m_SizeDelta")
    )
    width = w * (amax[0] - amin[0]) + delta[0]
    height = h * (amax[1] - amin[1]) + delta[1]
    left = x + w * amin[0] + offset[0] - delta[0] * pivot[0]
    bottom = h * amin[1] + offset[1] - delta[1] * pivot[1]
    return left, y + h - bottom - height, width, height


def geometry(rect):
    x, y, w, h = rect
    return round(x * SCALE), round(y * SCALE), max(1, round(w * SCALE)), max(1, round(h * SCALE))


def sliced_axis(source_px, logical_size, display_px, near, far, ppu):
    if min(near, far) < 0 or near + far > source_px or ppu <= 0:
        raise ValueError("invalid nine-slice border or PPU for packaged sprite")
    # Unity divides sprite-pixel borders by multipliedPixelsPerUnit, then reduces
    # both borders proportionately when their sum exceeds the target UI rect.
    shrink = min(1.0, logical_size * ppu / (near + far)) if near + far else 1.0
    ui_to_display = display_px / logical_size
    first = round(near / ppu * shrink * ui_to_display)
    last = round(display_px - far / ppu * shrink * ui_to_display)
    return (0, round(near), round(source_px - far), source_px), (0, first, last, display_px)


def render_sprite(slot, node, logical_size, display_size, canvas_ppu):
    if node.image_type == 1 and any(node.info.border):
        left, bottom, right, top = node.info.border
        ppu = node.info.ppu / canvas_ppu * node.ppu_multiplier
        sx, dx = sliced_axis(slot.width, logical_size[0], display_size[0], left, right, ppu)
        sy, dy = sliced_axis(slot.height, logical_size[1], display_size[1], top, bottom, ppu)
        out = Image.new("RGBA", display_size)
        for row in range(3):
            for col in range(3):
                if col == row == 1 and not node.fill_center:
                    continue
                size = (dx[col + 1] - dx[col], dy[row + 1] - dy[row])
                if min(size) < 1 or sx[col + 1] <= sx[col] or sy[row + 1] <= sy[row]:
                    continue
                patch = slot.crop((sx[col], sy[row], sx[col + 1], sy[row + 1]))
                out.paste(patch.resize(size, Image.Resampling.LANCZOS), (dx[col], dy[row]))
        return out
    out = (ImageOps.contain(slot, display_size, Image.Resampling.LANCZOS) if node.preserve_aspect
           else slot.resize(display_size, Image.Resampling.LANCZOS))
    if node.image_type == 3 and node.fill_amount < 1:
        if node.fill_method != 1 or node.fill_origin not in (0, 1):
            raise ValueError(f"{node.name}: preview supports vertical fills from top or bottom")
        height = round(out.height * max(0, node.fill_amount))
        start = 0 if node.fill_origin == 1 else out.height - height
        visible = Image.new("RGBA", out.size)
        visible.paste(out.crop((0, start, out.width, start + height)), (0, start))
        return visible
    return out


def qa_board(sprites, size):
    grid = Image.new("RGBA", (CELL * COLUMNS, CELL * ROWS))
    items = sorted((key for key in sprites if re.fullmatch(r"joy_main_\d+", key)), key=lambda k: int(k.split("_")[-1]))
    for row in range(ROWS):
        for col in range(COLUMNS):
            index = row * COLUMNS + col
            item = items[index % len(items)] if items else None
            state = "covered" if row < 2 else "restricted" if row == 2 else "free"
            tile = draw_cell(sprites, item, state, (row + col) % 2)
            grid.alpha_composite(tile, (col * CELL, row * CELL))
    return grid.resize(size, Image.Resampling.LANCZOS)


def panel_view(nodes, panel, sprites, state, canvas_ppu=DEFAULT_CANVAS_PPU):
    w, h = vector(nodes[panel].transform, "m_SizeDelta")
    canvas = Image.new("RGBA", (round(w * SCALE), round(h * SCALE)), "#e7e7de")
    drew_board = False

    def paint(target, key, rect):
        nonlocal drew_board
        node = nodes[key]
        if node.name == "Dialog" or (node.name in ("Play", "Supply") and node.name != state):
            return
        x, y, width, height = geometry(rect)
        slot = sprites.get(node.sprite)
        draw = ImageDraw.Draw(target)
        if node.name == "Board":
            target.alpha_composite(qa_board(sprites, (width, height)), (x, y))
            drew_board = True
        elif slot is not None:
            size = (width, height)
            img = render_sprite(slot, node, rect[2:], size, canvas_ppu)
            target.alpha_composite(img, (x + (width - img.width) // 2, y + (height - img.height) // 2))
        elif node.has_text:
            label = {"Title": "QA TITLE", "Clock": "01:23", "Time": "01:23", "Count": "3", "Guide": "QA guide"}.get(node.name, node.name)
            if node.name == "Label":
                label = "Play" if state == "Play" and y > target.height // 2 else "?"
            draw.text((x + width // 2, y + height // 2), label, font=font(min(15, max(9, height // 2))), fill=DARK, anchor="mm", stroke_width=1, stroke_fill=PAPER)
        elif node.has_graphic and node.name not in ("Panel", "Progress", "Items"):
            draw.rectangle((x, y, x + width - 1, y + height - 1), outline="#9aa49e")
            if width >= 48 and height >= 21:
                draw.text((x + 3, y + 2), node.name, fill=DARK, font=font(10), stroke_width=1, stroke_fill=PAPER)

        # The runtime adds a rectangular viewport mask to the progress strip.
        child_layer = Image.new("RGBA", target.size) if node.name == "Progress" else target
        for child in node.children:
            paint(child_layer, child, bounds(rect, nodes[child]))
        if child_layer is not target:
            target.alpha_composite(child_layer.crop((x, y, x + width, y + height)), (x, y))

    paint(canvas, panel, (0, 0, w, h))
    if not drew_board:
        raise ValueError("missing prototype Board")
    return canvas


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("package", type=Path)
    parser.add_argument("output", type=Path)
    parser.add_argument("--project", type=Path, required=True, help="TileScape worktree containing the Joy prototype prefab")
    parser.add_argument("--canvas-ppu", type=float, default=DEFAULT_CANVAS_PPU,
                        help="target Canvas referencePixelsPerUnit (Unity default: 100)")
    args = parser.parse_args()
    if not 0 < args.canvas_ppu < float("inf"):
        parser.error("canvas PPU must be positive and finite")
    directory = (args.package / "sprites").resolve()
    output = args.output.resolve()
    if output.suffix.lower() != ".png" or directory in output.parents:
        parser.error("choose an output PNG outside the packaged sprites directory")
    try:
        nodes, panel = panel_tree(args.project)
        sprites = {}
        for path in directory.glob("joy_*.png"):
            with Image.open(path) as source:
                sprites[path.stem] = source.convert("RGBA")
        if not sprites:
            raise ValueError(f"missing packaged Joy sprites: {directory}")
        states = ("Supply", "Play")
        views = [panel_view(nodes, panel, sprites, state, args.canvas_ppu) for state in states]
        w, h = views[0].size
        page = Image.new("RGB", (w * 2 + 72, h + 126), PAPER)
        draw = ImageDraw.Draw(page)
        draw.text((24, 16), "Theme panel proof", fill=DARK, font=font(24))
        draw.text((24, 49), "Prefab geometry  /  QA board and text  /  outlines mark missing or shared artwork", fill=DARK, font=font(14))
        for i, (state, view) in enumerate(zip(states, views)):
            x = 24 + (w + 24) * i
            draw.text((x, 76), state, fill=DARK, font=font(17))
            page.paste(view.convert("RGB"), (x, 102))
        output.parent.mkdir(parents=True, exist_ok=True)
        page.save(output)
    except (OSError, ValueError, KeyError) as exc:
        parser.exit(1, f"preview_ui.py: {exc}\n")
    print(output)


if __name__ == "__main__":
    main()
