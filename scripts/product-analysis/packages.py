"""Index Android packages, preserve original inputs and compare matched split contents."""
import argparse
import hashlib
import json
import os
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from datetime import datetime
from pathlib import Path

ASSETS = Path(__file__).resolve().parents[2] / "06-PRODUCT-ASSETS"
AAPT = os.environ.get("AAPT_EXE") or shutil.which("aapt") or (
    "E:/unity/Editors/6000.0.60f1/Editor/Data/PlaybackEngines/AndroidPlayer/SDK/build-tools/36.0.0/aapt.exe"
)
FORMATS = {".apk", ".xapk", ".apkm"}
SCHEMA = 1


def stamp():
    return datetime.now().astimezone().isoformat(timespec="seconds")


def digest(stream):
    return hashlib.file_digest(stream, "sha256").hexdigest() if hasattr(hashlib, "file_digest") else digest_blocks(stream)


def digest_blocks(stream):
    h = hashlib.sha256()
    for block in iter(lambda: stream.read(1024 * 1024), b""):
        h.update(block)
    return h.hexdigest()


def file_hash(path):
    with path.open("rb") as f:
        return digest(f)


def write_json(path, data):
    path.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=path.parent, delete=False) as f:
        tmp = Path(f.name)
        try:
            json.dump(data, f, ensure_ascii=False, indent=2)
            f.close()
            os.replace(tmp, path)
        finally:
            tmp.unlink(missing_ok=True)


def read(path):
    return json.loads(path.read_text(encoding="utf-8"))


def manifests(root):
    return root.glob("*/01-Decoded/package-index/*/inventory.json")


def archive_inputs(paths, raw, source_hashes):
    raw.parent.mkdir(parents=True, exist_ok=True)
    if not raw.exists():
        with tempfile.TemporaryDirectory(dir=raw.parent) as temp:
            stage = Path(temp) / "inputs"
            stage.mkdir()
            for path in paths:
                copy = stage / path.name
                shutil.copyfile(path, copy)
                if file_hash(copy) != source_hashes[path.name]:
                    raise ValueError("复制期间原包发生变化")
            try:
                stage.rename(raw)
            except FileExistsError:
                pass
    for name, expected in source_hashes.items():
        if file_hash(raw / name) != expected:
            raise ValueError(f"已归档样本未通过校验 {raw / name}")


def apk_members(paths, temp):
    if len(paths) == 1 and paths[0].suffix.lower() in {".xapk", ".apkm"}:
        with zipfile.ZipFile(paths[0]) as outer:
            for i, member in enumerate(outer.infolist()):
                if member.filename.lower().endswith(".apk"):
                    local = temp / f"{i}.apk"
                    with outer.open(member) as src, local.open("wb") as dst:
                        shutil.copyfileobj(src, dst)
                    yield local, member.filename
    else:
        for path in paths:
            yield path, path.name


def index(source, root, package, expected_version=None):
    source = source.resolve()
    paths = (sorted(p for p in source.iterdir() if p.is_file() and p.suffix.lower() == ".apk")
             if source.is_dir() else [source])
    if not paths or any(p.suffix.lower() not in FORMATS for p in paths):
        raise ValueError("需要 APK、XAPK、APKM 或含 APK 的目录")
    hashes = {p.name: file_hash(p) for p in paths}
    key = hashlib.sha256(json.dumps(hashes, sort_keys=True).encode()).hexdigest()
    for candidate in manifests(root):
        rec = read(candidate)
        if rec["schema"] != SCHEMA or rec["package"] != package:
            continue
        if sorted(rec["sources"].values()) != sorted(hashes.values()):
            continue
        if expected_version is not None and rec["version_code"] != expected_version:
            raise ValueError("已索引的 APK 版本与下载页不符")
        raw = root / rec["version_code"] / "00-Package" / candidate.parent.name
        if rec["sources"] == hashes:
            archive_inputs(paths, raw, hashes)
        elif not all(file_hash(raw / name) == h for name, h in rec["sources"].items()):
            raise ValueError("已有原包未通过校验")
        return candidate, "reused"

    with tempfile.TemporaryDirectory() as tmp:
        splits = {}
        versions = set()
        version_name = ""
        for apk, name in apk_members(paths, Path(tmp)):
            info = subprocess.check_output([AAPT, "dump", "badging", str(apk)], stderr=subprocess.PIPE)
            first = info.decode("utf-8", errors="replace").splitlines()[0]
            fields = dict(re.findall(r"(\w+)='([^']*)'", first))
            if fields.get("name") != package or not re.fullmatch(r"\d+", fields.get("versionCode", "")):
                raise ValueError(f"包身份不符 {name}: {first}")
            split = fields.get("split", "base")
            if split in splits:
                raise ValueError(f"重复分包 {split}")
            versions.add(fields["versionCode"])
            if split == "base":
                version_name = fields["versionName"]
            entries = {}
            with zipfile.ZipFile(apk) as z:
                for entry in z.infolist():
                    if entry.is_dir():
                        continue
                    if entry.filename in entries:
                        raise ValueError(f"重复 ZIP 成员 {entry.filename}")
                    with z.open(entry) as f:
                        entries[entry.filename] = [entry.file_size, digest(f)]
            splits[split] = dict(member=name, sha256=file_hash(apk), entries=entries)
        if len(versions) != 1 or "base" not in splits:
            raise ValueError("安装集合缺主包或分包版本不一致")
        version = versions.pop()
        if expected_version is not None and version != expected_version:
            raise ValueError("APK Manifest 版本与下载页不符")
        raw = root / version / "00-Package" / key
        archive_inputs(paths, raw, hashes)
        if any(file_hash(p) != hashes[p.name] for p in paths):
            raise ValueError("处理期间输入变化，请重试")
        path = root / version / "01-Decoded" / "package-index" / key / "inventory.json"
        write_json(path, dict(schema=SCHEMA, sampled=stamp(), package=package, version_code=version,
                              version_name=version_name, sources=hashes, source_path=str(source),
                              archive=str(raw), aapt=subprocess.check_output([AAPT, "version"]).decode().strip(),
                              python=sys.version.split()[0], splits=splits))
        return path, "indexed"


def diff(old_path, new_path, brief=True):
    old, new = read(old_path), read(new_path)
    if old["package"] != new["package"] or old["schema"] != new["schema"]:
        raise ValueError("清单身份或格式不同")
    if int(old["version_code"]) >= int(new["version_code"]):
        raise ValueError("需要按 versionCode 递增的两个版本")
    a, b = old["splits"], new["splits"]
    result = dict(old=str(old_path), new=str(new_path), package=new["package"],
                  old_only_splits=sorted(a.keys() - b.keys()), new_only_splits=sorted(b.keys() - a.keys()),
                  splits={}, totals=dict(added=0, removed=0, changed=0, unchanged=0))
    for split in sorted(a.keys() & b.keys()):
        left, right = a[split]["entries"], b[split]["entries"]
        common = left.keys() & right.keys()
        added = sorted(right.keys() - left.keys())
        removed = sorted(left.keys() - right.keys())
        changed = sorted(k for k in common if left[k] != right[k])
        unchanged = len(common) - len(changed)
        result["splits"][split] = dict(added=added, removed=removed, changed=changed, unchanged=unchanged)
        for name, count in zip(result["totals"], (len(added), len(removed), len(changed), unchanged)):
            result["totals"][name] += count
    directory = new_path.parent / "comparisons" / f"{old['version_code']}-{old_path.parent.name}"
    out = directory / "diff.json"
    write_json(out, result)
    if not brief:
        return out
    rows = ["# Android 包体版本差分", "", f"{new['package']} · {old['version_code']} → {new['version_code']}", "",
            "| 分包 | 新增 | 移除 | 内容变化 | 相同 |", "|---|---:|---:|---:|---:|"]
    for name, d in result["splits"].items():
        rows.append(f"| {name} | {len(d['added'])} | {len(d['removed'])} | {len(d['changed'])} | {d['unchanged']} |")
    rows.extend(["", "成员以分包身份、路径和解压内容 SHA-256 对位。单侧分包另记于 JSON，玩法影响须看消费者或实机。",
                 "", "[完整路径差分](diff.json) · [新版清单](../../inventory.json)"])
    (directory / "brief.md").write_text("\n".join(rows) + "\n", encoding="utf-8")
    return out


def auto_compare(root, path):
    item = read(path)
    versions = {}
    for other in manifests(root):
        meta = read(other)
        if meta["schema"] == item["schema"] and meta["package"] == item["package"]:
            versions.setdefault(int(meta["version_code"]), []).append(other)
    v = int(item["version_code"])
    older = [n for n in versions if n < v]
    newer = [n for n in versions if n > v]
    # Link both neighbours so a late-arriving intermediate build is included.
    pairs = [(p, path) for p in versions[max(older)]] if older else []
    if newer:
        pairs.extend((path, p) for p in versions[min(newer)])
    for left, right in pairs:
        target = right.parent / "comparisons" / f"{left.parents[3].name}-{left.parent.name}"
        brief = root.name != "RoyalMatch"
        if not (target / "diff.json").is_file() or (brief and not (target / "brief.md").is_file()):
            print(diff(left, right, brief=brief))


def catalog(root):
    root.mkdir(parents=True, exist_ok=True)
    dates_path = root / "Incoming/version-dates.json"
    dates = read(dates_path) if dates_path.is_file() else {}
    rows = ["# Windows 本机包体索引", "", "版本名称和构建号取自主包 AndroidManifest。日期采用链接所指平台的上架记录。", "",
            "| 游戏版本（Android） | 构建号 | 平台上架日期 | 分包数 | 包内成员数 | 样本 | 与上一已收版本比较 |",
            "|---|---:|---|---:|---:|---|---|"]
    previous = None
    versions = {}
    for path in manifests(root):
        data = read(path)
        versions.setdefault(int(data["version_code"]), []).append((path, data))
    for version, samples in sorted(versions.items()):
        for path, data in sorted(samples):
            rel = path.relative_to(root).as_posix()
            pairs = []
            if previous is not None:
                for evidence in sorted(path.parent.glob(f"comparisons/{previous}-*/diff.json")):
                    report = evidence.with_name("brief.md")
                    if not report.is_file():
                        report = evidence
                    pairs.append(f"[{previous} → {version}]({report.relative_to(root).as_posix()})")
            count = sum(len(s["entries"]) for s in data["splits"].values())
            entry = dates.get(str(version))
            date = f"[{entry['date']}]({entry['source']})" if entry else "待核"
            rows.append(f"| Royal Match {data['version_name']} | {version} | {date} | {len(data['splits'])} | {count} | [成员清单]({rel}) | {' · '.join(pairs) or '—'} |")
        previous = version
    if root.name == "RoyalMatch":
        project = root.parents[1] / "02-PROJECTS/产品分析/Royal Match"
        ledger = project / "Royal Match版本差异基础表.csv"
        if ledger.is_file():
            url = os.path.relpath(ledger, root).replace(os.sep, "/").replace(" ", "%20")
            rows.extend(["", f"[打开持续更新的版本差异基础表]({url})"])
        reports = []
        for path in project.glob("版本差异-*至*.md"):
            found = re.fullmatch(r"版本差异-(\d+)至(\d+)", path.stem)
            if found:
                old, new = found.groups()
                url = os.path.relpath(path, root).replace(os.sep, "/").replace(" ", "%20")
                reports.append((int(new), f"- [{dates.get(new, {}).get('date', '日期待核')} · Royal Match {old} → {new}]({url})"))
        if reports:
            rows.extend(["", "## 产品差异报告", ""] + [row for _, row in sorted(reports, reverse=True)])
    dest = root / "Windows版本索引.md"
    content = "\n".join(rows) + "\n"
    if not dest.exists() or dest.read_text(encoding="utf-8") != content:
        with tempfile.NamedTemporaryFile("w", encoding="utf-8", dir=root, delete=False) as temp:
            temp.write(content)
        os.replace(temp.name, dest)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("--product", default="RoyalMatch")
    p.add_argument("--package", default="com.dreamgames.royalmatch")
    sub = p.add_subparsers(dest="action", required=True)
    sub.add_parser("track").add_argument("source", type=Path)
    sub.add_parser("inbox")
    d = sub.add_parser("diff")
    d.add_argument("old", type=Path)
    d.add_argument("new", type=Path)
    args = p.parse_args()
    if args.action == "diff":
        print(diff(args.old.resolve(), args.new.resolve()))
        return
    if not re.fullmatch(r"[A-Za-z][A-Za-z0-9_-]*", args.product):
        p.error("产品目录请使用稳定英文名称")
    root = ASSETS / args.product
    if args.action == "track":
        path, status = index(args.source, root, args.package)
        print(status, path)
        auto_compare(root, path)
        catalog(root)
        return
    inbox = root / "Incoming"
    inbox.mkdir(parents=True, exist_ok=True)
    errors = {}
    state_file = inbox / "last-scan.json"
    previous = read(state_file).get("processed", {}) if state_file.exists() else {}
    processed = {}
    for item in sorted(inbox.iterdir()):
        if not item.is_file() or item.suffix.lower() not in FORMATS:
            continue
        try:
            stat = item.stat()
            identity = [stat.st_size, stat.st_mtime_ns, stat.st_ctime_ns, stat.st_ino]
            receipt = previous.get(item.name, {})
            if receipt.get("identity") == identity and Path(receipt["inventory"]).is_file():
                processed[item.name] = receipt
                continue
            path, status = index(item, root, args.package)
            auto_compare(root, path)
            processed[item.name] = dict(identity=identity, inventory=str(path), status=status, time=stamp())
            print(status, path)
        except (OSError, ValueError, zipfile.BadZipFile, subprocess.SubprocessError) as e:
            errors[item.name] = str(e)
    if processed != previous or not (root / "Windows版本索引.md").is_file():
        catalog(root)
    write_json(inbox / "last-scan.json", dict(time=stamp(), processed=processed, errors=errors))
    if errors:
        raise SystemExit(1)


if __name__ == "__main__":
    main()
