"""Build a reviewable theme pack from a slot plan and generated PNG masters."""

import argparse
import hashlib
import html
import json
import re
import sys
import tempfile
from collections import defaultdict
from pathlib import Path

try:
    from PIL import Image
except ImportError:
    sys.exit("pack.py requires a Python interpreter with Pillow installed.")


def size_policy(slot):
    if "size_policy" in slot:
        return slot["size_policy"]
    return "cell-fit" if re.fullmatch(r"joy_(?:main|coin|box)_\d+", slot["id"]) else "fixed-canvas"


def validate_plan(plan):
    slots = plan.get("slots") if isinstance(plan, dict) else None
    if not isinstance(slots, list) or not slots:
        raise ValueError("plan.slots must be a non-empty list")
    ids = set()
    for index, slot in enumerate(slots):
        label = f"slots[{index}]"
        if not isinstance(slot, dict):
            raise ValueError(f"{label} must be an object")
        name = slot.get("id")
        if not isinstance(name, str) or not re.fullmatch(r"[A-Za-z0-9][A-Za-z0-9_.-]*", name):
            raise ValueError(f"{label}.id must be a filename-safe ASCII identifier")
        if name.casefold() in ids:
            raise ValueError(f"duplicate slot id: {name}")
        ids.add(name.casefold())
        if not isinstance(slot.get("group"), str) or not slot["group"].strip():
            raise ValueError(f"{name}: group must be a non-empty string")
        policy = size_policy(slot)
        if policy not in ("cell-fit", "fixed-canvas"):
            raise ValueError(f"{name}: size_policy must be cell-fit or fixed-canvas")
        if policy == "fixed-canvas" or "width" in slot or "height" in slot:
            for key in ("width", "height"):
                if type(slot.get(key)) is not int or slot[key] < 1:
                    raise ValueError(f"{name}: width and height must both be positive integers")
        preserve = slot.get("preserve_frame", False)
        if type(preserve) is not bool or (preserve and policy != "fixed-canvas"):
            raise ValueError(f"{name}: preserve_frame requires a boolean and a fixed canvas when enabled")
        if type(slot.get("alpha")) is not bool:
            raise ValueError(f"{name}: alpha must be true or false")
        opaque = slot.get("opaque", not slot["alpha"])
        if type(opaque) is not bool or opaque == slot["alpha"]:
            raise ValueError(f"{name}: opaque must be boolean and compatible with alpha")
        for field in ("visible_bbox", "target_bbox_alpha128"):
            bounds = slot.get(field)
            if bounds is None:
                continue
            if "width" not in slot:
                raise ValueError(f"{name}: {field} describes historical pixels and requires width and height")
            if not isinstance(bounds, list) or len(bounds) != 4 or any(type(v) is not int for v in bounds):
                raise ValueError(f"{name}: {field} must be [left, top, right, bottom]")
            left, top, right, bottom = bounds
            if not (0 <= left < right <= slot["width"] and 0 <= top < bottom <= slot["height"]):
                raise ValueError(f"{name}: {field} is empty or outside target canvas")
    return plan


def alpha128_bbox(alpha):
    """Bounding box of pixels with at least half opacity; faint pixels still affect fitting."""
    bounds = alpha.point([0] * 128 + [255] * 128).getbbox()
    return list(bounds) if bounds else None


def half_cover_warning(slot, body):
    target = slot.get("target_bbox_alpha128")
    if slot["id"] != "joy_half" or target is None or size_policy(slot) != "fixed-canvas":
        return None
    if body is None:
        return "半盖未检测到 Alpha ≥ 128 的像素，请在棋盘上复核遮挡效果。"
    target_height = target[3] - target[1]
    body_height = body[3] - body[1]
    # One pixel of interpolation drift is immaterial. Other differences are reported
    # for this bottom-anchored layer only; the artist judges them in the board proof.
    if body_height < target_height - 1 or body[3] < target[3] - 1:
        return (f"半盖主体（Alpha ≥ 128）高 {body_height} px，目标 {target_height} px；"
                f"距画布底 {slot['height'] - body[3]} px，目标 {slot['height'] - target[3]} px。"
                "请叠在棋子上复核遮挡高度和底边。")
    return None


def sliced_border(slot):
    border = slot.get("importer", {}).get("spriteBorder", "")
    if isinstance(border, str):
        return any(float(v) != 0 for v in re.findall(r"[xyzw]:\s*([-+\d.eE]+)", border))
    if isinstance(border, dict):
        return any(border.get(k, 0) != 0 for k in "xyzw")
    return False


def fit_to_reference_bounds(slot):
    return (slot.get("preserve_frame") is False and slot["alpha"]
            and slot.get("visible_bbox") is not None and not sliced_border(slot))


def fit_fixed_canvas(slot, rgba, source_bounds):
    size = (slot["width"], slot["height"])
    if not fit_to_reference_bounds(slot):
        if rgba.size == size:
            return rgba, "identity", []
        if rgba.width * size[1] != rgba.height * size[0]:
            raise ValueError(f"locked frame requires the aspect ratio of {size[0]}×{size[1]}; "
                             f"received {rgba.width}×{rgba.height}. Recompose the complete master.")
        return rgba.resize(size, Image.Resampling.LANCZOS), "full-frame", []

    region = slot["visible_bbox"]
    layer = rgba.crop(source_bounds)
    width, height = region[2] - region[0], region[3] - region[1]
    scale = min(width / layer.width, height / layer.height)
    scaled = tuple(max(1, round(side * scale)) for side in layer.size)
    offset = (region[0] + (width - scaled[0]) // 2, region[1] + (height - scaled[1]) // 2)
    output = Image.new("RGBA", size)
    output.paste(layer.resize(scaled, Image.Resampling.LANCZOS), offset)
    occupied = min(scaled[0] / width, scaled[1] / height)
    warnings = []
    # Report when at least one third of an available dimension remains empty.
    if occupied <= 2 / 3:
        warnings.append(f"等比放置后在目标区域内占宽 {scaled[0]/width:.0%}、高 {scaled[1]/height:.0%}，请复核留白。")
    return output, "visible-bounds", warnings


def cell_body_fractions(alpha, body):
    # Fit the intact canvas uniformly into a square logical cell. All ratios
    # therefore use its longer edge, including any transparent margins.
    side = max(alpha.size)
    width = body[2] - body[0] if body else 0
    height = body[3] - body[1] if body else 0
    return {
        "width_fraction": round(width / side, 6),
        "height_fraction": round(height / side, 6),
        "area_fraction": round(sum(alpha.histogram()[128:]) / side**2, 6),
    }


def prepare_png(slot, source, dest):
    with Image.open(source) as master:
        if master.format != "PNG" or master.n_frames != 1:
            raise ValueError("expected a single-frame PNG")
        rgba = master.convert("RGBA")
    alpha = rgba.getchannel("A")
    alpha_min, alpha_max = alpha.getextrema()
    if alpha_max == 0:
        raise ValueError("image is fully transparent")
    if slot["alpha"] and alpha_min != 0:
        raise ValueError("cutout needs fully transparent background pixels")
    if not slot["alpha"] and alpha_min != 255:
        raise ValueError("opaque slot requires every source pixel to be opaque")

    policy = size_policy(slot)
    source_bounds = alpha.getbbox()
    if policy == "cell-fit":
        output, fit, warnings = rgba, "native-cell-canvas", []
    else:
        output, fit, warnings = fit_fixed_canvas(slot, rgba, source_bounds)
    band = output.getchannel("A")
    if not band.getbbox() or (slot["alpha"] and band.getextrema()[0] != 0):
        raise ValueError("target-size resampling lost required visible or transparent pixels")
    body_bounds = alpha128_bbox(band)
    warning = half_cover_warning(slot, body_bounds)
    if warning:
        warnings.append(warning)
    output.save(dest)
    entry = {
        **slot,
        "size_policy": policy,
        "export_size": list(output.size),
        "file": f"sprites/{dest.name}",
        "source_size": list(rgba.size),
        "fit": fit,
        "source_visible_bounds": list(source_bounds),
        "visible_bounds": list(band.getbbox()),
        "output_bbox_alpha128": body_bounds,
        "warnings": warnings,
        "sha256": hashlib.sha256(dest.read_bytes()).hexdigest(),
    }
    if policy == "cell-fit":
        entry["cell_body"] = cell_body_fractions(band, body_bounds)
    return entry


def write_review(path, entries):
    groups = defaultdict(list)
    for entry in entries:
        groups[entry["group"]].append(entry)
    body = ["""<!doctype html><html lang="zh-CN"><meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>主题资源校样</title><style>
body{margin:2rem;color:#19242b;font:16px system-ui,sans-serif;background:#f4f4f1}
h2{border-bottom:1px solid #bbc4c6;padding-bottom:.4rem}section{display:flex;flex-wrap:wrap;gap:.8rem}
figure{width:170px;margin:0;padding:.5rem;background:white;border-radius:.5rem}
.tile{height:130px;display:grid;place-items:center;background:repeating-conic-gradient(#dedede 0 25%,#f8f8f8 0 50%) 0 0/16px 16px}
img{max-width:100%;max-height:130px;object-fit:contain}figcaption{padding-top:.4rem;overflow-wrap:anywhere}
small{color:#505b61}
</style><body><h1>主题资源校样</h1>"""]
    for group, slots in groups.items():
        body.append(f"<h2>{html.escape(group)}</h2><section>")
        for slot in slots:
            name = html.escape(slot["id"])
            file = html.escape(slot["file"], quote=True)
            warnings = "<br>".join(html.escape(warning) for warning in slot["warnings"])
            width, height = slot["export_size"]
            dimensions = f"固定成品 {width} × {height} px"
            if slot["size_policy"] == "cell-fit":
                body_size = slot["cell_body"]
                history = f"历史画布 {slot['width']} × {slot['height']} px" if "width" in slot else "未指定历史画布"
                dimensions = (f"{history}<br>本次导出 {width} × {height} px<br>"
                              f"1×1 格内主体宽 {body_size['width_fraction']:.0%}、高 {body_size['height_fraction']:.0%}，"
                              f"实色面积 {body_size['area_fraction']:.0%}（Alpha ≥ 128）。请在棋盘查看饱满度。")
            body.append(
                f'<figure><a class="tile" href="{file}"><img src="{file}" alt="{name}"></a>'
                f'<figcaption>{name}<br><small>{dimensions}</small>'
                f'<br>{warnings}</figcaption></figure>'
            )
        body.append("</section>")
    path.write_text("\n".join(body) + "</body></html>\n", encoding="utf-8")


def pack(plan_path, inputs, output):
    plan = validate_plan(json.loads(plan_path.read_text(encoding="utf-8")))
    if not inputs.is_dir():
        raise ValueError(f"missing generated PNG directory: {inputs}")
    if output.exists() or output.is_symlink():
        raise FileExistsError(f"choose a new package directory: {output}")
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(prefix=".pack-", dir=output.parent) as workspace:
        stage = Path(workspace) / "package"
        sprites = stage / "sprites"
        sprites.mkdir(parents=True)
        entries = []
        errors = []
        for slot in plan["slots"]:
            filename = slot["id"] + ".png"
            try:
                entries.append(prepare_png(slot, inputs / filename, sprites / filename))
            except (OSError, ValueError, Image.DecompressionBombError) as err:
                errors.append(f"{filename}: {err}")
        if errors:
            raise ValueError("\n".join(errors))
        manifest = {**plan, "slots": entries}
        (stage / "manifest.json").write_text(
            json.dumps(manifest, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
        )
        write_review(stage / "review.html", entries)
        stage.rename(output)
    return len(entries)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("input", type=Path, help="generated <slot-id>.png masters")
    parser.add_argument("output", type=Path, help="new candidate package directory")
    args = parser.parse_args()
    try:
        count = pack(args.plan, args.input, args.output)
    except (ValueError, OSError) as err:
        parser.exit(1, f"{err}\n")
    print(f"Packaged {count} sprites. Review: {args.output / 'review.html'}")


if __name__ == "__main__":
    main()
