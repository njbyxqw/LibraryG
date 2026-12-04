"""Read two pinned arm64 package sets and compare their bundled numbered level assets."""
import argparse
import io
import json
import re
import zipfile
from pathlib import Path

import capstone
import UnityPy
from elftools.elf.elffile import ELFFile
from levels_38911 import canonical, decode_level
from baseline_38911 import REPORT_ZIP, VERSION, check, sha
from packages import file_hash

SAMPLES = {"38911": "43946b2a5a4b3cf659a7fadcba634f96cb86fdf9077a3a796780a67c47daf60c",
           "39781": "1b9175aaca1d071626431b4fe0b6b342db359e7376bdc44906449184fe6103bd"}


def native_proof(library):
    audit = VERSION / "04-ReverseEngineering"
    symbols = (audit / "CommonTools-Audit/dump/dump/script.json").read_bytes()
    names = {r["Address"]: r["Name"] for r in json.loads(symbols)["ScriptMethod"]}
    decoder = capstone.Cs(capstone.CS_ARCH_ARM64, capstone.CS_MODE_LITTLE_ENDIAN)
    elf = ELFFile(io.BytesIO(library))
    def decode(start, length):
        off = next(elf.address_offsets(start, length))
        data = library[off:off + length]
        instructions = []
        for i in decoder.disasm(data, start):
            target = names.get(int(i.op_str[1:], 0), "") if i.mnemonic in ("bl", "b") else ""
            instructions.append(f"{i.address:#x} {i.mnemonic} {i.op_str} {target}".rstrip())
        check(len(instructions) * 4 == length, hex(start))
        return dict(start=hex(start), bytes_sha256=sha(data), instructions=instructions)
    methods = {}
    for cls, wanted in {"BoxItemModel": [".ctor","CanExplodeWithNearMatch","IsFallable","IsSwappable","TryExplode"],
                        "ItemModel": ["FinalExplodeCompleted"], "BoxItemView": ["Damage","Explode"]}.items():
        [path] = (audit / "Windows-Audit/isil").rglob(cls + ".txt")
        for method in wanted:
            [block] = [b for b in path.read_text("utf-8-sig").split("Method: ")[1:]
                       if f" {method}(" in b.splitlines()[0]]
            pcs = [int(x,16) for x in re.findall(r"^\s*(0x[\dA-F]+) \w+",block.split("ISIL:")[0],re.M)]
            check(pcs == list(range(pcs[0], pcs[-1]+4, 4)) and
                  names[pcs[0]].endswith("." + cls + "$$" + method), method)
            methods[cls + "." + method] = decode(pcs[0], len(pcs)*4)
    return dict(library_sha256=sha(library), symbols_sha256=sha(symbols), methods=methods,
                factory_box_constructor_call=decode(0x23ed920, 48))


def sample(version, schema):
    folder = VERSION.parent / version
    key = SAMPLES[version]
    inventory = json.loads((folder / "01-Decoded/package-index" / key / "inventory.json").read_bytes())
    check(inventory["package"] == "com.dreamgames.royalmatch" and inventory["version_code"] == version, version)
    check(sha(json.dumps(inventory["sources"], sort_keys=True).encode()) == key, "inventory key")
    original = folder / "00-Package" / key
    for filename, digest in inventory["sources"].items():
        check(file_hash(original / filename) == digest, filename)
    def member(split, entry):
        record = inventory["splits"][split]
        if version == "38911":
            [filename] = inventory["sources"]
            with zipfile.ZipFile(original / filename) as outer:
                payload = outer.read(record["member"])
            check(sha(payload) == record["sha256"], split)
            source = io.BytesIO(payload)
        else:
            source = original / record["member"]
            check(inventory["sources"][source.name] == record["sha256"], split)
        with zipfile.ZipFile(source) as archive:
            result = archive.read(entry)
        check(sha(result) == record["entries"][entry][1], entry)
        return result
    library = member("config.arm64_v8a","lib/arm64-v8a/libil2cpp.so")
    check(ELFFile(io.BytesIO(library))["e_machine"] == "EM_AARCH64", "architecture")
    native = native_proof(library) if version == "38911" else None
    bundle = member("UnityDataAssetPack","assets/bin/Data/datapack.unity3d")
    env = UnityPy.Environment()
    env.load_file(bundle, name="datapack.unity3d")
    rows = {}
    example = None
    changed_examples = {}
    for obj in env.objects:
        if obj.type.name != "TextAsset" or obj.assets_file.name != "resources.assets":
            continue
        name = obj.peek_name()
        if not name or not re.fullmatch("[1-9][0-9]*", name):
            continue
        check(name not in rows, ("duplicate", name))
        payload = obj.read().m_Script.encode("utf-8","surrogateescape")
        rows[name] = dict(path_id=obj.path_id, sha256=sha(payload))
        if name in ("8", "281", "1110", "1137", "1260", "1271", "1330"):
            level = decode_level(payload, schema)
            grid = level["Grid"]
            width = grid["Width"]
            summary = dict(level=name, moves=level["Move"], width=width, height=grid["Height"],
                           goals=level["Goals"], grid_sha256=sha(canonical(grid)),
                           decoded_sha256=sha(canonical(level)))
            if name == "8":
                example = dict(**summary, box1_cells=grid["Items"].count(21),
                               tutorial_target_item=grid["Items"][6*width+4])
            else:
                changed_examples[name] = summary
    check(example is not None, version)
    return dict(sources=inventory["sources"], arch="arm64-v8a", library_sha256=sha(library),
                bundle_sha256=sha(bundle), numbered_assets=rows, level8=example,
                changed_examples=changed_examples), native


def build():
    baseline = json.loads((VERSION/"01-Decoded/baseline-38911/receipt.json").read_bytes())
    check(file_hash(REPORT_ZIP) == baseline["reference_zip_sha256"], "schema source")
    with zipfile.ZipFile(REPORT_ZIP) as archive:
        schema_bytes = archive.read("gameplay/flatbuffer-schema.json")
    schema = {key: {int(n): (v["field"], v["value"], v["vector"]) for n,v in table.items()}
              for key,table in json.loads(schema_bytes).items()}
    old, native = sample("38911", schema)
    new, _ = sample("39781", schema)
    a, b = old["numbered_assets"], new["numbered_assets"]
    ordered = lambda values: sorted(values, key=int)
    common = a.keys() & b.keys()
    changed = ordered(k for k in common if a[k]["sha256"] != b[k]["sha256"])
    return dict(schema_sha256=sha(schema_bytes), samples={"38911":old, "39781":new},
                common=len(common), identical=len(common)-len(changed), changed=changed,
                added=ordered(b.keys()-a.keys()), removed=ordered(a.keys()-b.keys()),
                native_38911=native, tools=dict(UnityPy=UnityPy.__version__, capstone=capstone.__version__),
                script_sha256=file_hash(Path(__file__)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    data = json.dumps(build(), ensure_ascii=False, indent=2, sort_keys=True).encode()
    with args.out.open("xb") as out:
        out.write(data)
    print(sha(data))
