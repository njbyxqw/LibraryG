"""Decode the present FlatBuffer fields of every 38911 level and verify the archived report."""
import argparse
import csv
import gzip
import json
import struct
import tempfile
import zipfile
from pathlib import Path

import UnityPy
from baseline_38911 import REPORT_ZIP, SOURCE_HASH, VERSION, check, save, sha


def decode_level(data, schema):
    u16 = struct.Struct("<H").unpack_from
    u32 = struct.Struct("<I").unpack_from
    i32 = struct.Struct("<i").unpack_from

    def target(pos):
        return pos + u32(data, pos)[0]

    def value(pos, kind):
        if kind == "Int32":
            return i32(data, pos)[0]
        if kind == "Boolean":
            return bool(data[pos])
        start = target(pos)
        if kind == "String":
            size = u32(data, start)[0]
            return data[start + 4:start + 4 + size].decode("utf-8")
        return table(start, kind)

    def table(pos, kind):
        vtable = pos - i32(data, pos)[0]
        length = u16(data, vtable)[0]
        fields = {}
        for index in range((length - 4) // 2):
            offset = u16(data, vtable + 4 + 2 * index)[0]
            if not offset:
                continue
            name, field_type, vector = schema[kind][index]
            field = pos + offset
            if vector:
                start = target(field)
                count = u32(data, start)[0]
                stride = 1 if field_type == "Boolean" else 4
                fields[name] = [value(start + 4 + n * stride, field_type) for n in range(count)]
            else:
                fields[name] = value(field, field_type)
        return fields

    return table(target(0), "FTiledLevel")


def canonical(row):
    return json.dumps(row, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode("utf-8")


def run(directory, out):
    receipt = json.loads((directory / "receipt.json").read_text(encoding="utf8"))
    check(receipt["xapk_sha256"] == SOURCE_HASH, "XAPK identity")
    members = json.loads((directory / "members.json").read_text(encoding="utf8"))
    [(_, member, _, digest, local)] = [row for row in members if row[1].endswith("/datapack.unity3d")]
    data = (directory / local).read_bytes()
    check(sha(data) == digest, member)
    env = UnityPy.Environment()
    env.load_file(data, name=member)
    objects = {(o.assets_file.name, o.path_id): o for o in env.objects if o.type.name == "TextAsset"}
    check(sha(REPORT_ZIP.read_bytes()) == receipt["reference_zip_sha256"], "source of schema and reference")
    count = 0
    with zipfile.ZipFile(REPORT_ZIP) as ref, (out / "level-index.tsv").open("w", encoding="utf8", newline="") as f:
        schema_bytes = ref.read("gameplay/flatbuffer-schema.json")
        schema = {name: {int(n): (s["field"], s["value"], s["vector"]) for n,s in fields.items()}
                  for name, fields in json.loads(schema_bytes).items()}
        tab = csv.writer(f, delimiter="\t", lineterminator="\n")
        tab.writerow(["asset", "family", "collection", "path_id", "payload_sha256", "decoded_sha256", "moves", "width", "height", "goals"])
        with gzip.GzipFile(fileobj=ref.open("gameplay/levels-full.jsonl.gz")) as stream:
            for line in stream:
                row = json.loads(line)
                key = (row["collection"], row["path_id"])
                obj = objects.pop(key).read()
                payload = obj.m_Script.encode("utf8","surrogateescape")
                check(obj.m_Name == row["asset"] and sha(payload) == row["sha256"], key)
                level = decode_level(payload, schema)
                check(level == row["level"], f"field mismatch {key} ({row['asset']})")
                grid = level.get("Grid", {})
                tab.writerow([row["asset"], row["family"], *key, sha(payload), sha(canonical(level)),
                              level.get("Move"), grid.get("Width"), grid.get("Height"), canonical(level.get("Goals")).decode()])
                count += 1
    check(count == receipt["expected_levels"], "level coverage")
    save(out / "receipt.json", dict(levels_matched=count, xapk_sha256=SOURCE_HASH, bundle_sha256=digest,
        schema_sha256=sha(schema_bytes), script_sha256=sha(Path(__file__).read_bytes()),
        baseline_receipt_sha256=sha((directory / "receipt.json").read_bytes()),
        level_index_sha256=sha((out / "level-index.tsv").read_bytes())))
    print(count, "decoded level records matched")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--baseline", type=Path, default=VERSION / "01-Decoded/baseline-38911")
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    if args.out.exists():
        parser.error("请选择新的输出目录")
    args.out.parent.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory(dir=args.out.parent) as temp:
        stage = Path(temp) / "levels"
        stage.mkdir()
        run(args.baseline, stage)
        stage.rename(args.out)
