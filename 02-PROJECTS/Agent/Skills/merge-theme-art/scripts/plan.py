"""Compile theme subjects and target sprite geometry into one prompt per slot."""
import argparse
import json
import re
import sys
from pathlib import Path

from PIL import Image

from pack import alpha128_bbox, fit_to_reference_bounds, size_policy, validate_plan


def nonempty(value, name):
    if not isinstance(value, str) or not value.strip():
        raise ValueError(f"{name} must contain text")
    return value.strip()


def group_for(key):
    groups = {"main": "主链", "coin": "奖励链 A", "box": "奖励链 B"}
    chain = re.fullmatch(r"joy_(main|coin|box)_(\d+)", key)
    if chain:
        return groups[chain[1]]
    if key in ("joy_cover", "joy_half"):
        return "覆盖物"
    if key.startswith("joy_floor") or key in ("joy_border", "joy_frame"):
        return "棋盘与面板"
    return "界面与场景"


def natural(path):
    return [int(x) if x.isdigit() else x for x in re.split(r"(\d+)", path.stem)]


def read_target(directory):
    source = sorted(directory.glob("*.png"), key=natural)
    if not source:
        raise ValueError(f"No target PNGs in {directory}")
    slots = []
    for path in source:
        with Image.open(path) as im:
            if im.format != "PNG":
                raise ValueError(f"Invalid PNG: {path}")
            a = im.convert("RGBA").getchannel("A")
            box = a.getbbox()
            if not box:
                raise ValueError(f"Empty target: {path}")
            alpha = a.getextrema()[0] < 255
            slot = dict(id=path.stem, width=im.width, height=im.height, alpha=alpha,
                        opaque=not alpha, visible_bbox=list(box), group=group_for(path.stem),
                        target_bbox_alpha128=alpha128_bbox(a))
            slot["size_policy"] = size_policy(slot)
        meta = path.with_suffix(".png.meta")
        if meta.is_file():
            values = re.findall(r"^  (spriteMode|spritePixelsToUnits|spritePivot|spriteBorder|alignment): (.+)$",
                                meta.read_text(encoding="utf-8"), re.M)
            slot["importer"] = dict(values)
        slots.append(slot)
    return slots


def read_json(path):
    return json.loads(path.read_text(encoding="utf-8"))


def slot_art_rules(rules, ids):
    """Assign the same art direction to related assets across functional groups."""
    notes = {key: [] for key in ids}
    if not isinstance(rules, list):
        raise ValueError("art_rules must be a list")
    for rule in rules:
        if not isinstance(rule, dict):
            raise ValueError("each art rule needs slots and direction")
        members = rule.get("slots")
        if not isinstance(members, list) or not members:
            raise ValueError("art rule slots must be a nonempty list")
        direction = nonempty(rule.get("direction"), "art rule direction")
        for key in members:
            if not isinstance(key, str) or key not in notes:
                raise ValueError(f"unknown art rule slot: {key}")
            if direction not in notes[key]:
                notes[key].append(direction)
    return notes


def build(args):
    brief = read_json(args.brief)
    theme = nonempty(brief["theme"], "theme")
    style = nonempty(brief["style"], "style")
    subjects = brief["subjects"]
    if not isinstance(subjects, dict):
        raise ValueError("subjects must map slot IDs to descriptions")
    slots = read_target(args.target) if args.target else read_json(args.contract)["slots"]
    validate_plan({"slots": slots})
    ids = [s["id"] for s in slots]
    requested = set(args.only or ids)
    unknown = (requested | subjects.keys()) - set(ids)
    missing = requested - subjects.keys()
    if unknown or missing:
        raise ValueError(f"Unknown slots {sorted(unknown)}; missing subjects {sorted(missing)}")
    directions = slot_art_rules(brief.get("art_rules", []), ids)
    results = []
    for s in slots:
        key = s["id"]
        if key not in requested:
            continue
        subject = nonempty(subjects[key], key)
        policy = size_policy(s)
        if policy == "cell-fit":
            geometry = "保留自然长宽与设计留白，按整条链统一的方格尺度呈现本级主体与视觉重心。"
            if key.startswith(("joy_coin_", "joy_box_")):
                geometry += "沿用 TS 共用奖励链本级的固定样式与体量。"
            elif key.startswith("joy_main_") or s["group"] in ("主链", "主合成链"):
                geometry += (f"这是主链槽位 {key}。早段留出成长空间，中后段整体更饱满；"
                             "按阶段变化安排主体长边与实色面积，小图能读出本级独有的主形。")
        else:
            geometry = f"成品固定 {s['width']}×{s['height']} px，按此比例绘制并保留约定留白。"
            if fit_to_reference_bounds(s):
                geometry += f"此槽按参考可见框 {s['visible_bbox']} 等比放置主体。"
            else:
                geometry += "按最终构图保留整幅画布、边缘及内容位置；有安全区时将主视觉和文案置于区内。"
        group = nonempty(s["group"], f"{key} group")
        backdrop = "透明区域保留真实 Alpha，保持主体和功能留空完整。" if s["alpha"] else "画面铺满目标区域，整图不透明。"
        art = " ".join(directions[key])
        prompt = (f"{theme}；{style}。用途为{group}，画面主体：{subject}。"
                  f"{art}"
                  f"{geometry}{backdrop}按实际展示大小检查辨识度。"
                  "文字与数字按交付稿的独立排版要求处理。输出单张原创 PNG。")
        entry = {**s, "size_policy": policy, "subject": subject, "prompt": prompt}
        if directions[key]:
            entry["art_directions"] = directions[key]
        results.append(entry)
    return {"theme": theme, "style": style, "target": str(args.target or args.contract),
            "target_slot_count": len(ids), "scope": "subset" if len(results) < len(ids) else "all",
            "slots": results}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("brief", type=Path)
    parser.add_argument("output", type=Path)
    target = parser.add_mutually_exclusive_group(required=True)
    target.add_argument("--target", type=Path, help="flat folder of target PNGs and optional .meta files")
    target.add_argument("--contract", type=Path, help="slot JSON; fixed canvases require pixel width and height")
    parser.add_argument("--only", nargs="+", help="subset of slot IDs")
    args = parser.parse_args()
    try:
        plan = build(args)
        result = json.dumps(plan, indent=2, ensure_ascii=False) + "\n"
        with args.output.open("x", encoding="utf-8") as f:
            f.write(result)
        print(f"{len(plan['slots'])} slots -> {args.output}")
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as exc:
        sys.exit(f"plan: {exc}")


if __name__ == "__main__":
    main()
