"""Match the second visible row of the archived 38911 album screen to its 16 cached set icons."""
import argparse
import json
from pathlib import Path

import PIL
from PIL import Image, ImageChops, ImageStat
import UnityPy
from baseline_38911 import VERSION, sha, check


def compare():
    runtime = VERSION / "05-Runtime"
    bundle = runtime / "20261103-holiday/season16seticon"
    frame = runtime / "20261104-device1-cards/baseline.png"
    source = bundle.read_bytes()
    env = UnityPy.Environment()
    env.load_file(source, name=bundle.name)
    sprites, samples = {}, {}
    opaque = Image.new("L", (24, 17), 255)
    for obj in env.objects:
        if obj.type.name != "Sprite":
            continue
        sprite = obj.read()
        rgba = sprite.image.convert("RGBA")
        check(rgba.size == (413, 312), rgba.size)
        # Compare only the central interior, away from the outer frame and the overlaid title.
        patch = rgba.resize((40, 30), Image.Resampling.LANCZOS).crop((8, 6, 32, 23))
        opaque = ImageChops.darker(opaque, patch.getchannel("A"))
        samples[sprite.m_Name] = patch.convert("RGB")
        sprites[sprite.m_Name] = dict(path_id=obj.path_id, collection=obj.assets_file.name,
                                       raw_sha256=sha(obj.get_raw_data()))
    check(len(samples) == 16, "icon count")
    opaque = opaque.point(lambda a: 255 if a >= 250 else 0)
    check(opaque.histogram()[255] > 200, "insufficient common opaque pixels")
    with Image.open(frame) as img:
        check(img.size == (1080, 1920), "screenshot size")
        screen = img.convert("RGB").resize((216, 384), Image.Resampling.LANCZOS)
    results = {}
    for label, center in (("Bazaar", 38), ("Dance", 108), ("Cuisine", 178)):
        best = {}
        # Coordinates below are in the 1:5 preview. All 16 candidates get the same translation and scale search.
        for width in range(44, 67, 2):
            height = round(width * 312 / 413)
            for x in range(center - width // 2 - 4, center - width // 2 + 5, 2):
                for y in range(253, 269):
                    patch = screen.crop((x,y,x+width,y+height)).resize((40,30), Image.Resampling.LANCZOS).crop((8,6,32,23))
                    for name, sample in samples.items():
                        score = sum(ImageStat.Stat(ImageChops.difference(patch, sample), mask=opaque).mean) / 3
                        if name not in best or score < best[name][0]:
                            best[name] = score, [x*5, y*5, width*5, height*5]
        ranking = sorted((round(score, 4), name, box) for name, (score, box) in best.items())
        results[label] = [dict(sprite=name, rgb_mae=score, xywh=box) for score,name,box in ranking]
    return dict(bundle=bundle.relative_to(VERSION).as_posix(), bundle_sha256=sha(source),
                frame=frame.relative_to(VERSION).as_posix(), frame_sha256=sha(frame.read_bytes()),
                script_sha256=sha(Path(__file__).read_bytes()), pillow=PIL.__version__, unitypy=UnityPy.__version__,
                metric="mean absolute RGB channel error (0-255); equal interior crop, translation and scale search for all candidates",
                common_pixels=opaque.histogram()[255], sprites=dict(sorted(sprites.items())), ranking=results)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    target = parser.parse_args().out
    result = compare()
    data = json.dumps(result, ensure_ascii=False, indent=2).encode()
    with target.open("xb") as f:
        f.write(data)
    print(sha(data), {k:v[:2] for k,v in result["ranking"].items()})
