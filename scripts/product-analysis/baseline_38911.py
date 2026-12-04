"""Rebuild the Royal Match 38911 evidence inventory from its pinned Windows archive."""
import argparse
import collections
import csv
import gc
import gzip
import hashlib
import json
import struct
import platform
import tempfile
import zipfile
from pathlib import Path

import UnityPy

LG = Path(__file__).resolve().parents[2]
VERSION = LG / "06-PRODUCT-ASSETS/RoyalMatch/38911"
SOURCE_HASH = "31cdc1f3150ecbf912d9d02fdaefc18bbf2682f0eb7b35c7fe74a61e601a3899"
PACKAGE = "com.dreamgames.royalmatch"
REPORT_ZIP = LG / "02-PROJECTS/产品分析/Royal Match/附件/38911产品拆解首轮-关卡经济活动数据.zip"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def check(condition, message):
    if not condition:
        raise ValueError(str(message))


def save(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf8")


def read_json(z, name):
    return json.loads(z.read(name))


def unpack(out, manifest, package):
    """Use flat ordinal filenames; ZIP paths can differ only by case on Windows."""
    members, bundles = [], []
    with zipfile.ZipFile(package) as outer:
        shell = read_json(outer, "manifest.json")
        check(shell["package_name"] == PACKAGE and str(shell["version_code"]) == "38911", "outer identity")
        split_names = {v["member"] for v in manifest["splits"].values()}
        check({n for n in outer.namelist() if n.endswith(".apk")} == split_names, "split set")
        for n, entry in enumerate(outer.infolist()):
            if entry.is_dir() or entry.filename in split_names:
                continue
            data = outer.read(entry)
            dest = out / f"outer-{n:04d}.bin"
            dest.write_bytes(data)
            members.append(["outer", entry.filename, len(data), sha(data), dest.name])
        for split, binding in sorted(manifest["splits"].items()):
            apk = out / (split + ".apk")
            apk.write_bytes(outer.read(binding["member"]))
            check(sha(apk.read_bytes()) == binding["sha256"], split)
            directory = out / split
            directory.mkdir()
            with zipfile.ZipFile(apk) as z:
                files = [e for e in z.infolist() if not e.is_dir()]
                check(len(files) == len(binding["entries"]), split + " count")
                for n, entry in enumerate(files):
                    key = entry.filename
                    data = z.read(entry)
                    h = sha(data)
                    check(binding["entries"][key] == [len(data), h], (split, key))
                    dest = directory / f"{n:04d}.bin"
                    dest.write_bytes(data)
                    members.append([split, key, len(data), h, dest.relative_to(out).as_posix()])
                    if data.startswith((b"UnityFS\x00", b"UnityRaw\x00", b"UnityWeb\x00")) or key.endswith("/unity default resources"):
                        bundles.append((split, key, dest))
    return members, bundles


def index_dex(out, members):
    """Read the DEX class definition descriptors; method_ids include references."""
    stats = {}
    with (out / "dex-classes.tsv").open("w", encoding="utf8", newline="") as f:
        tab = csv.writer(f, delimiter="\t", lineterminator="\n")
        tab.writerow(["split", "dex", "descriptor"])
        for split, name, size, checksum, local in members:
            if not name.endswith(".dex"):
                continue
            data = (out / local).read_bytes()
            check(data.startswith(b"dex\n") and sha(data) == checksum, name)
            word = lambda pos: struct.unpack_from("<I", data, pos)[0]
            strings, types = word(60), word(68)
            count, classes = word(96), word(100)
            for i in range(count):
                type_id = word(classes + i * 32)
                string_id = word(types + type_id * 4)
                pos = word(strings + string_id * 4)
                while data[pos] & 128:
                    pos += 1
                start = pos + 1
                desc = data[start:data.index(0, start)].decode("ascii", "backslashreplace")
                tab.writerow([split, name, desc])
            stats[name] = {"class_defs": count, "method_ids": word(88)}
    return stats


def build(out, inventory):
    manifest = json.loads(inventory.read_text(encoding="utf8"))
    [(name, expected)] = manifest["sources"].items()
    package = Path(manifest["archive"]) / name
    check(sha(package.read_bytes()) == expected == SOURCE_HASH, "XAPK hash")
    members, bundles = unpack(out, manifest, package)
    save(out / "members.json", members)
    dex = index_dex(out, members)
    with zipfile.ZipFile(REPORT_ZIP) as reference:
        records = read_json(reference, "文件校验.json")
        check(set(records) == {e.filename for e in reference.infolist() if not e.is_dir()} - {"文件校验.json", "阅读说明.txt"}, "evidence zip coverage")
        for name, row in records.items():
            data = reference.read(name)
            check(len(data) == row["bytes"] and sha(data) == row["sha256"], name)
        levels = {}
        with gzip.GzipFile(fileobj=reference.open("gameplay/levels-full.jsonl.gz")) as f:
            for line in f:
                row = json.loads(line)
                levels[(row["collection"], row["path_id"])] = row
        configs = {(r["collection"], r["path_id"]): r for r in read_json(reference, "events/defaults/index.json")}
        areas = read_json(reference, "economy/区域对象溯源.json")
        area_map = {(areas["collection"], r["path_id"]): r for r in areas["proof"]}
        loc = read_json(reference, "assets/localization-source.json")
        counts, checks = {}, collections.Counter()
        issues = []
        with (out / "objects.tsv").open("w", encoding="utf8", newline="") as f:
            tab = csv.writer(f, delimiter="\t", lineterminator="\n")
            tab.writerow(["split", "member", "collection", "path_id", "type", "bytes", "sha256"])
            for split, member, source in bundles:
                types = collections.Counter()
                try:
                    env = UnityPy.Environment()
                    env.load_file(source.read_bytes(), name=member)
                    for obj in sorted(env.objects, key=lambda o: (o.assets_file.name, o.path_id)):
                        raw = obj.get_raw_data()
                        h = sha(raw)
                        k = (obj.assets_file.name, obj.path_id)
                        tab.writerow([split, member, *k, obj.type.name, len(raw), h])
                        types[obj.type.name] += 1
                        if not member.endswith("/datapack.unity3d"):
                            continue
                        if k in area_map:
                            checks["area_object_hash"] += h == area_map[k]["object_sha256"]
                        if k == (loc["collection"], loc["path_id"]):
                            checks["localization_object_hash"] += h == loc["raw_object_sha256"]
                        if k in configs:
                            c = configs[k]
                            checks["config_object_hash"] += h == c["object_sha256"]
                            payload = obj.read().m_Script.encode("utf8", "surrogateescape")
                            checks["config_payload_hash"] += sha(payload) == c["payload_sha256"]
                            artifact = reference.read("events/defaults/" + c["artifact"])
                            checks["config_json_equal"] += json.loads(payload) == json.loads(artifact)
                            checks["config_artifact_hash"] += sha(artifact) == c["artifact_sha256"]
                        if k in levels:
                            lv = levels[k]
                            payload = obj.read().m_Script.encode("utf8", "surrogateescape")
                            checks["level_payload_hash"] += len(payload) == lv["bytes"] and sha(payload) == lv["sha256"]
                    if not types:
                        issues.append([member, "no addressable objects"])
                    del env
                    gc.collect()
                except Exception as error:
                    issues.append([member, type(error).__name__, str(error)[:400]])
                counts[split + "/" + member] = dict(sorted(types.items()))
        previous_counts = read_json(reference, "assets/unity-summary.json")["counts_by_bundle"]
        census_agrees = {k.split("/assets/", 1)[1]: v for k,v in counts.items()} == previous_counts
    summary = dict(dex=dex, dex_index_sha256=sha((out/"dex-classes.tsv").read_bytes()),
                   unity_type_census_matches_reference=census_agrees, xapk_sha256=expected, inventory=str(inventory), inventory_sha256=sha(inventory.read_bytes()),
                   split_hashes={k:v["sha256"] for k,v in manifest["splits"].items()},
                   extracted=collections.Counter(m[0] for m in members), unity_containers=counts,
                   objects=sum(sum(v.values()) for v in counts.values()), parse_issues=issues,
                   reference_zip=str(REPORT_ZIP), reference_zip_sha256=sha(REPORT_ZIP.read_bytes()),
                   reference_files=len(records), expected_levels=len(levels), expected_configs=len(configs),
                   expected_area_objects=len(area_map), matched=dict(checks), python=platform.python_version(),
                   unitypy=UnityPy.__version__, script_sha256=sha(Path(__file__).read_bytes()),
                   members_sha256=sha((out/"members.json").read_bytes()), objects_sha256=sha((out/"objects.tsv").read_bytes()))
    expected_matches = {"area_object_hash": len(area_map), "localization_object_hash": 1,
                        "level_payload_hash": len(levels)}
    for key in ("config_object_hash", "config_payload_hash", "config_json_equal", "config_artifact_hash"):
        expected_matches[key] = len(configs)
    check(not issues and census_agrees and checks == expected_matches,
          {"issues": issues, "census": census_agrees, "matched": dict(checks), "expected": expected_matches})
    save(out / "receipt.json", summary)
    print(json.dumps({k: summary[k] for k in ["extracted","objects","parse_issues","reference_files","expected_levels","expected_configs","expected_area_objects","matched"]}, ensure_ascii=False))


if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--out", type=Path, required=True, help="新的输出目录")
    args = p.parse_args()
    if args.out.exists():
        p.error("请指定新目录，以保留上一次回执")
    candidates = [q for q in VERSION.glob("01-Decoded/package-index/*/inventory.json")
                  if SOURCE_HASH in json.loads(q.read_text(encoding="utf8"))["sources"].values()]
    check(len(candidates) == 1, "38911 index")
    args.out.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=args.out.parent) as tmp:
        stage = Path(tmp) / "baseline"
        stage.mkdir()
        build(stage, candidates[0])
        stage.rename(args.out)
