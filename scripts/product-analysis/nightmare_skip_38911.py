"""Replay the archived instance-2 rescue detour before ordinary level 9."""
import argparse
import csv
import io
import json
import platform
from pathlib import Path
from zipfile import ZipFile

from elftools.elf.elffile import ELFFile
from PIL import Image, ImageChops

from baseline_38911 import LG, REPORT_ZIP, SOURCE_HASH, VERSION, check, sha


SESSION = VERSION / "05-Runtime/20261201-device2-castle"
# Observations transcribed by reading the original images, in sampling order.
SCREENS = {
    "lv8-win": "Level 8 victory",
    "lv9-preview": "King's Nightmare, +50 coins advertised, Play and Skip",
    "lv9-opening": "20 moves, bring water to the sprinkler",
    "nightmare-after-tutorial": "Match on sand to remove it",
    "nightmare-first-match": "19 moves",
    "nightmare-returned": "Home: King's Nightmare, 2405 coins, five full lives, zero stars, Castle 5/6",
    "nightmare-skip": "Home: Level 9, 2405 coins, five full lives, zero stars, Castle 5/6",
    "main9-preview": "Level 9, 40 boxes, three pre-level boosters offered",
    "main9-opening": "40 boxes, 30 moves",
    "lv9-win": "Level 9 victory",
    "lv9-home": "Level 10 button",
}


def verify_frames():
    frames = []
    for tag, observation in SCREENS.items():
        record = (SESSION / (tag + ".json")).read_bytes()
        meta = json.loads(record)
        png = (SESSION / (tag + ".png")).read_bytes()
        check(meta["instance"] == 2 and meta["version"] == "38911" and meta["android_user"] == "0", tag)
        check(meta["image_sha256"] == sha(png) and meta["width_height"] == [900, 1600], tag)
        check(any("com.dreamgames.royalmatch/" in line for line in meta["focus"]), tag)
        frames.append(dict(stem=tag, at=meta["at"], png_sha256=sha(png), record_sha256=sha(record),
                           visual_transcription=observation))
    times = [row["at"] for row in frames]
    check(times == sorted(set(times)), "frame order")
    before, after = [Image.open(SESSION / (name + ".png")).convert("RGB")
                     for name in ("nightmare-returned", "nightmare-skip")]
    crops = {}
    for label, box in {"balances": (160, 53, 780, 145), "area": (520, 1220, 875, 1400),
                       "play_button": (20, 1200, 465, 1400)}.items():
        left, right = before.crop(box), after.crop(box)
        diff = ImageChops.difference(left, right).getbbox()
        check(bool(diff) == (label == "play_button"), label)
        crops[label] = dict(xyxy=box, before_rgb_sha256=sha(left.tobytes()),
                            after_rgb_sha256=sha(right.tobytes()), changed_bbox_in_crop=diff)
    return frames, crops


def verify_code(library):
    audit = VERSION / "04-ReverseEngineering"
    path = audit / "CommonTools-Audit/dump/dump/script.json"
    symbols = path.read_bytes()
    methods = {x["Address"]: x["Name"] for x in json.loads(symbols)["ScriptMethod"]}
    elf = ELFFile(io.BytesIO(library))
    check(elf["e_machine"] == "EM_AARCH64", "architecture")
    start = 0x114F854
    check(methods[start].endswith("KingNightmarePlayDialog$$Skip"), "method identity")
    calls = {}
    for pc, suffix in {0x114F900: "AnalyticsManager$$SkipStoryLevel",
                       0x114F958: "UserInventory$$MarkSideProgressionLevelPlayed",
                       0x114F988: "EventsHelper$$SkipStoryLevel",
                       0x114F9AC: "UserManager$$SendDataToBackend",
                       0x114FAC0: "HomeSection$$PrepareButtons"}.items():
        off = next(elf.address_offsets(pc, 4))
        ins = int.from_bytes(library[off:off + 4], "little")
        check(ins >> 26 == 0b100101, hex(pc))
        imm = ins & 0x3ffffff
        dest = pc + ((imm ^ 0x2000000) - 0x2000000) * 4
        check(methods[dest].endswith(suffix), suffix)
        calls[hex(pc)] = dict(instruction=hex(ins), target=hex(dest), symbol=methods[dest])
    return dict(start=hex(start), method=methods[start], calls=calls, symbols=str(path.relative_to(LG)),
                symbols_sha256=sha(symbols), library_sha256=sha(library))


def build(package):
    original = package.read_bytes()
    check(sha(original) == SOURCE_HASH, "source XAPK")
    install_bytes = (SESSION / "install.json").read_bytes()
    install = json.loads(install_bytes)
    check(install["name"] == "产品分析-38911" and int(install["instance"]) == 2 and
          install["original_sha256"] == SOURCE_HASH, "device provenance")
    with ZipFile(io.BytesIO(original)) as xapk:
        splits = {p: sha(xapk.read(p)) for p in xapk.namelist() if p.endswith(".apk")}
        check(sorted(splits.values()) == sorted(install["installed"].values()), "installed vs original")
        with ZipFile(io.BytesIO(xapk.read("config.arm64_v8a.apk"))) as arm:
            native = verify_code(arm.read("lib/arm64-v8a/libil2cpp.so"))
    with ZipFile(REPORT_ZIP) as z:
        index = z.read("gameplay/level-index.tsv")
    rows = csv.DictReader(io.StringIO(index.decode("utf-8-sig")), delimiter="\t")
    [level] = [row for row in rows if row["family"] == "numbered" and row["asset"] == "9"]
    check((level["base_moves"], level["goals_raw_id:count:board"], level["path_id"]) ==
          ("30", "11:40:0", "1630"), "ordinary level 9")
    frames, crops = verify_frames()
    return dict(python=platform.python_version(), source=str(package), xapk_sha256=SOURCE_HASH, splits=splits,
                install=install, install_record_sha256=sha(install_bytes), session=str(SESSION.relative_to(LG)),
                frames=frames, paired_home_pixel_checks=crops, default_level9=level,
                level_index_source=str(REPORT_ZIP.relative_to(LG)) + "#gameplay/level-index.tsv",
                index_sha256=sha(index), skip_method=native, script_sha256=sha(Path(__file__).read_bytes()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--package", type=Path, default=Path("D:/Downloads/Royal+Match_38911_APKPure.xapk"))
    parser.add_argument("--out", required=True, type=Path)
    args = parser.parse_args()
    data = json.dumps(build(args.package), ensure_ascii=False, indent=2).encode("utf-8")
    with args.out.open("xb") as stream:
        stream.write(data)
    print(sha(data))
