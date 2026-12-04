"""Validate the High sprite variants against their original 38911 atlas and texture bytes."""
import argparse
import json
import platform
import zipfile
from collections import Counter
from pathlib import Path

import PIL
import UnityPy
from UnityPy.classes.PPtr import PPtr
from UnityPy.enums import TextureFormat
from UnityPy.export.SpriteHelper import get_image_from_sprite
from baseline_38911 import REPORT_ZIP, SOURCE_HASH, VERSION, check, sha


def render_key(key):
    guid, index = key
    return (guid.data_0_, guid.data_1_, guid.data_2_, guid.data_3_, index)


def audit():
    base = VERSION / "01-Decoded/baseline-38911"
    receipt = json.loads((base / "receipt.json").read_bytes())
    index = (base / "members.json").read_bytes()
    check(receipt["xapk_sha256"] == SOURCE_HASH and receipt["members_sha256"] == sha(index), "baseline")
    [member] = [row for row in json.loads(index) if row[1].endswith("/datapack.unity3d")]
    data = (base / member[4]).read_bytes()
    check(sha(data) == member[3], "datapack hash")
    env = UnityPy.Environment()
    bundle = env.load_file(data, name=member[1])
    objects = [o for o in env.objects if o.assets_file.name == "resources.assets"]
    sidecar = bundle.files["resources.assets.resS"].bytes
    with zipfile.ZipFile(REPORT_ZIP) as previous:
        report = json.loads(previous.read("assets/media-summary.json"))
    expected = report["status_counts"]["Sprite"]["standard_variant"]
    tagged = {o.path_id for o in objects if o.type.name == "Sprite" and
              any(tag.endswith("High") for tag in o.read().m_AtlasTags or [])}
    counts, rows, textures, atlases = Counter(), [], {}, {}
    for obj in objects:
        if obj.type.name != "SpriteAtlas":
            continue
        atlas = obj.read()
        if not atlas.m_Tag.endswith("High"):
            continue
        check(atlas.m_IsVariant and atlas.m_Tag not in atlases, atlas.m_Tag)
        mapped = {render_key(key): value for key, value in atlas.m_RenderDataMap}
        keys = set()
        for ptr in atlas.m_PackedSprites:
            sprite_obj = ptr.deref()
            sprite = sprite_obj.read()
            key = render_key(sprite.m_RenderDataKey)
            check(atlas.m_Tag in sprite.m_AtlasTags and key not in keys and key in mapped, sprite.m_Name)
            keys.add(key)
            entry = mapped[key]
            tex_obj = entry.texture.deref()
            tex = tex_obj.read()
            tid = tex_obj.path_id
            if tid not in textures:
                stream = tex.m_StreamData
                check(stream.path == "resources.assets.resS", stream.path)
                payload = sidecar[stream.offset:stream.offset + stream.size]
                check(len(payload) == stream.size and payload == tex.get_image_data() and atlas.m_Tag in tex.m_Name, tex.m_Name)
                textures[tid] = dict(name=tex.m_Name, size=[tex.m_Width, tex.m_Height],
                                     format=TextureFormat(tex.m_TextureFormat).name, stream_offset=stream.offset,
                                     stream_bytes=stream.size, stream_sha256=sha(payload), object_sha256=sha(tex_obj.get_raw_data()))
            rect = entry.textureRect
            check(0 <= rect.x < rect.x + rect.width <= tex.m_Width and
                  0 <= rect.y < rect.y + rect.height <= tex.m_Height, sprite.m_Name)
            # Resolve the tag explicitly. The decoded object exists only in memory.
            original_atlas_pointer = sprite.m_SpriteAtlas.m_PathID
            sprite.m_SpriteAtlas = PPtr(m_FileID=0, m_PathID=obj.path_id, assetsfile=obj.assets_file)
            image = get_image_from_sprite(sprite).convert("RGBA")
            check(image.width > 0 and image.height > 0, sprite.m_Name)
            rows.append(dict(sprite=sprite.m_Name, path_id=sprite_obj.path_id, object_sha256=sha(sprite_obj.get_raw_data()),
                             source_atlas_pointer=original_atlas_pointer, tag=atlas.m_Tag, render_key=key,
                             texture_id=tid, rect=[rect.x,rect.y,rect.width,rect.height], settings=entry.settingsRaw,
                             pixel_size=list(image.size), alpha_range=image.getchannel("A").getextrema(),
                             rgba_sha256=sha(image.tobytes())))
            counts[atlas.m_Tag] += 1
        check(keys == set(mapped), atlas.m_Tag)
        atlases[atlas.m_Tag] = dict(path_id=obj.path_id, name=atlas.m_Name, object_sha256=sha(obj.get_raw_data()),
                                   packed_sprites=len(keys))
    check(len(rows) == expected and len(tagged) == expected and tagged == {r["path_id"] for r in rows}, "coverage")
    return dict(xapk_sha256=SOURCE_HASH, bundle=member[1], bundle_sha256=member[3],
                collection="resources.assets", sidecar="resources.assets.resS", sidecar_sha256=sha(sidecar),
                reference_count=expected, atlas_counts=dict(sorted(counts.items())), atlases=atlases, textures=textures,
                sprites=sorted(rows,key=lambda r:r["path_id"]), python=platform.python_version(),
                unitypy=UnityPy.__version__, pillow=PIL.__version__, script_sha256=sha(Path(__file__).read_bytes()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    path = parser.parse_args().out
    result = audit()
    data = json.dumps(result, ensure_ascii=False, indent=2).encode()
    with path.open("xb") as f:
        f.write(data)
    print(len(result["sprites"]), len(result["textures"]), sha(data))
