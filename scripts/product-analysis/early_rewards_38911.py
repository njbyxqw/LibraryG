"""Replay image and package provenance for the paired level 2–4 observations on device 2."""
import argparse
import csv
import io
import json
from pathlib import Path
from PIL import Image

from baseline_38911 import VERSION, SOURCE_HASH, check, sha

SESSION = VERSION / "05-Runtime/20261201-device2-castle"
FRAMES = {
    # Values transcribed from the fully displayed HUD in these individual images.
    "lv2-before": (2074, 0, 1), "lv2-balance": (2118, 1, 1),
    "fountain-settled": (2118, 0, 2), "lv3-home": (2185, 1, 2),
    "lv4-home": (2224, 2, 2), "gazebos-next": (2224, 0, 3),
}


def grass_cells(image):
    # The approved screenshot geometry is 900 × 1600; sample corners outside the pieces.
    check(image.size == (900, 1600), "board screenshot dimensions")
    hsv = image.convert("HSV")
    grass = set()
    for row in range(9):
        for col in range(9):
            x = round((25+col*38.65)*2.5)
            y = round((194+row*38.65)*2.5)
            corners = [hsv.getpixel((x+dx,y+dy)) for dx in (-40,-35,35,40) for dy in (-40,-35,35,40)]
            if sum(28<=h<=93 and s>85 for h,s,_ in corners)>=8:
                grass.add((col,row))
    return grass


def build():
    install = json.loads((SESSION/"install.json").read_bytes())
    end = json.loads((SESSION/"levels2-4-identity.json").read_bytes())
    index = json.loads(next((VERSION/"01-Decoded/package-index").glob("*/inventory.json")).read_bytes())
    check(install["installed"] == end["installed"] and install["original_sha256"]==SOURCE_HASH and
          sorted(install["installed"].values())==sorted(s["sha256"] for s in index["splits"].values()), "installed splits")
    levels = VERSION/"01-Decoded/levels-38911"
    original = (levels/"level-index.tsv").read_bytes()
    check(sha(original)==json.loads((levels/"receipt.json").read_bytes())["level_index_sha256"], "level index")
    baseline = [r for r in csv.DictReader(io.StringIO(original.decode()), delimiter="\t") if r["asset"] in ("2","3","4")]
    check(len(baseline)==3, "three ordinary levels")
    names = list(FRAMES)+["lv2-prelevel","lv2-opening","lv2-first-move","lv2-rocket","lv2-win","lv2-return",
                         "lv3-preview","lv3-opening","lv3-lightball-propeller","lv3-finish-view","lv3-win-view",
                         "lv4-preview","lv4-tutorial","lv4-opening","lv4-first-match","lv4-combo","lv4-win"]
    frames = {}
    for tag in names:
        record = json.loads((SESSION/(tag+".json")).read_bytes())
        image = (SESSION/(tag+".png")).read_bytes()
        check(sha(image)==record["image_sha256"] and record["instance"]==2 and record["version"]=="38911" and
              any("com.dreamgames.royalmatch/" in s for s in record["focus"]),tag)
        frames[tag] = dict(at=record["at"],image=tag+".png",sha256=sha(image))
        if tag in FRAMES:
            coins, stars, progress = FRAMES[tag]
            frames[tag]["hud_transcription"] = dict(coins=coins,stars=stars,castle_tasks=progress)
    before,after = [grass_cells(Image.open(SESSION/(tag+".png"))) for tag in ("lv4-opening","lv4-first-match")]
    check(len(before)==49 and len(after)==46 and after<before, "first grass match")
    cases = [(a,b,[y-x for x,y in zip(FRAMES[a],FRAMES[b])]) for a,b in zip(FRAMES,list(FRAMES)[1:])]
    return dict(xapk=SOURCE_HASH,installed=end,numbered_package_levels=baseline,frames=frames,
                grass_first_match=dict(origin="top left, zero based",before=len(before),after=len(after),
                                       removed=sorted(before-after)),
                transitions_coins_stars_castle=cases,script_sha256=sha(Path(__file__).read_bytes()))


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",required=True,type=Path)
    path=parser.parse_args().out
    data=json.dumps(build(),ensure_ascii=False,indent=2).encode("utf8")
    with path.open("xb") as f:
        f.write(data)
    print(sha(data))
