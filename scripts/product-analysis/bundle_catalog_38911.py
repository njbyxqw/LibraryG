"""Rebuild the four resource catalogs from the 38911 XAPK and check the first research export."""
import argparse
import hashlib
import io
import json
import zipfile
from collections import Counter
from pathlib import Path, PurePosixPath

from baseline_38911 import REPORT_ZIP, SOURCE_HASH, VERSION, check, sha


def rebuild():
    [package] = VERSION.glob("00-Package/*/*.xapk")
    with package.open("rb") as f:
        check(hashlib.file_digest(f, "sha256").hexdigest() == SOURCE_HASH, "XAPK")
    with zipfile.ZipFile(package) as z, zipfile.ZipFile(io.BytesIO(z.read("UnityDataAssetPack.apk"))) as apk:
        paths = set(apk.namelist())
        names = sorted(p for p in paths if p.startswith("assets/android/") and p.endswith("_bundle_config.json"))
        check(len(names) == 4, names)
        sources, rows, coverage = {}, [], {}
        for member in names:
            payload = apk.read(member)
            sources[member] = sha(payload)
            for group in json.loads(payload)["groups"]:
                for item in group["singleBundleConfigs"]:
                    group_name = group["groupName"]
                    asset = item["n"]
                    included = "assets/android/" + asset in paths
                    rows.append(dict(config=PurePosixPath(member).name, group=group_name,
                                     asset=asset, in_package=included, raw=item))
                    counts = coverage.setdefault(group_name, Counter())
                    counts["listed"] += 1
                    counts["matching_package_member"] += int(included)
    def key(row):
        return row["config"], row["group"], row["asset"]
    with zipfile.ZipFile(REPORT_ZIP) as old:
        reference = old.read("assets/bundle-catalog.json")
    rows.sort(key=key)
    check(len({key(row) for row in rows}) == len(rows), "duplicate catalog key")
    check(rows == sorted(json.loads(reference), key=key), "catalog fields or membership differ")
    return dict(xapk_sha256=SOURCE_HASH, split="UnityDataAssetPack.apk", source_members=sources,
                earlier_catalog_sha256=sha(reference), script_sha256=sha(Path(__file__).read_bytes()),
                counts_by_file=Counter(r["config"] for r in rows), groups=dict(sorted(coverage.items())), records=rows)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    path = parser.parse_args().out
    data = json.dumps(rebuild(), ensure_ascii=False, indent=2).encode()
    with path.open("xb") as f:
        f.write(data)
    print(sha(data))
