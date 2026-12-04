"""Synchronize listed Royal Match XAPKs from APKPure into the Windows analysis library."""
import argparse
import json
import msvcrt
import re
import shutil
import subprocess
import sys
import tempfile
import zipfile
from datetime import datetime
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import parse_qs, urlsplit

from packages import ASSETS, auto_compare, catalog, file_hash, index, read, stamp, write_json

PACKAGE = "com.dreamgames.royalmatch"
BASE = f"https://apkpure.net/royal-match/{PACKAGE}"
LIST = BASE + "/versions"
USER_SOURCE = f"https://apkpure.com/cn/royal-match/{PACKAGE}/versions"
ROOT = ASSETS / "RoyalMatch"
INBOX = ROOT / "Incoming"
STATUS = INBOX / "apkpure-status.json"
BASELINE = 38911


class Tags(HTMLParser):
    def __init__(self, content):
        super().__init__()
        self.versions = set()
        self.dates = {}
        self.current = None
        self.in_date = False
        self.buttons = []
        self.feed(content)

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        code = attrs.get("data-dt-version-code", "")
        if tag == "li" and attrs.get("data-dt-package-name") == PACKAGE and code.isdecimal():
            self.versions.add(int(code))
            self.current = code
        if tag == "p" and "version-date" in attrs.get("class", "").split():
            self.in_date = True
        if tag == "a" and "download-start-btn" in attrs.get("class", "").split():
            self.buttons.append(attrs.get("href", ""))

    def handle_endtag(self, tag):
        if tag == "p":
            self.in_date = False
        if tag == "li":
            self.current = None

    def handle_data(self, data):
        if self.current and self.in_date and data.startswith("Updated on "):
            date = datetime.strptime(data[11:].strip(), "%b %d, %Y").date()
            self.dates[self.current] = {"date": date.isoformat(), "source": LIST}


def curl(url, seconds, *extra):
    args = ["curl.exe", "--fail", "--silent", "--show-error", "--location", "--proto", "=https",
            "--proto-redir", "=https", "--connect-timeout", "20", "--max-time", str(seconds), *extra, url]
    result = subprocess.run(args, capture_output=True)
    if result.returncode:
        raise OSError(result.stderr.decode("utf-8", errors="replace").strip() or f"curl {result.returncode}")
    return result.stdout


def details(version):
    page = f"{BASE}/download/{version}"
    html = curl(page, 60).decode("utf-8")
    buttons = set()
    for url in Tags(html).buttons:
        u = urlsplit(url)
        if (u.scheme == "https" and u.hostname in {"d.apkpure.net", "d.apkpure.com"}
                and u.path == f"/b/XAPK/{PACKAGE}" and parse_qs(u.query).get("versionCode") == [str(version)]):
            buttons.add(url)
    checksums = set(re.findall(r'SHA-?256:\s*</(?:span|div)>\s*<(?:span|p) class="value">([a-fA-F0-9]{64})<', html))
    if len(buttons) != 1 or len(checksums) != 1:
        raise ValueError("无法在版本详情页唯一确认主下载按钮和文件 SHA-256")
    return dict(source=USER_SOURCE, listing=LIST, page=page, url=buttons.pop(),
                version_code=str(version), sha256=checksums.pop().lower(), retrieved=stamp())


def verify(path, item):
    if file_hash(path) != item["sha256"]:
        raise ValueError("XAPK 文件和 APKPure 详情页的 SHA-256 不符")
    with zipfile.ZipFile(path) as archive:
        manifest = json.loads(archive.read("manifest.json"))
    if manifest["package_name"] != PACKAGE or str(manifest["version_code"]) != item["version_code"]:
        raise ValueError("XAPK 清单的包名或版本与下载页不符")


def acquire(version, original=None):
    item = details(version)
    target = INBOX / f"RoyalMatch_{version}_APKPure.xapk"
    if target.exists():
        verify(target, item)
        manifest, status = index(target, ROOT, PACKAGE, expected_version=str(version))
    else:
        with tempfile.TemporaryDirectory(dir=INBOX) as temp:
            part = Path(temp) / target.name
            if original is None:
                curl(item["url"], 1200, "--output", str(part))
            else:
                shutil.copyfile(original, part)
            verify(part, item)
            manifest, status = index(part, ROOT, PACKAGE, expected_version=str(version))
            try:
                part.rename(target)
            except FileExistsError:
                verify(target, item)
    record = read(manifest)
    auto_compare(ROOT, manifest)
    catalog(ROOT)
    item.update(bytes=target.stat().st_size, inventory=str(manifest), splits=sorted(record["splits"]), ingest=status)
    receipt = ROOT / str(version) / "00-Package" / f"APKPure-{item['sha256']}.json"
    write_json(receipt, item)
    return str(receipt)


def sync(force, imports):
    INBOX.mkdir(parents=True, exist_ok=True)
    with (INBOX / ".apkpure-sync.lock").open("a+b") as lock:
        lock.seek(0)
        try:
            msvcrt.locking(lock.fileno(), msvcrt.LK_NBLCK, 1)
        except OSError:
            if force or imports:
                raise RuntimeError("已有 APKPure 同步正在进行")
            return True
        return sync_locked(force, imports)


def sync_locked(force, imports):
    today = datetime.now().astimezone().date().isoformat()
    if not force and STATUS.is_file():
        previous = read(STATUS)
        if previous.get("last_success_day") == today and not imports:
            return True
    status = dict(checked=stamp(), baseline=BASELINE, listing=LIST, receipts={}, errors={})
    try:
        listing = Tags(curl(LIST, 60).decode("utf-8"))
        versions = listing.versions
        if not versions or max(versions) < BASELINE:
            raise ValueError("公开版本页缺少可识别的版本列表")
        status["listed"] = sorted(versions, reverse=True)
        dates_path = ROOT / "Incoming" / "version-dates.json"
        dates = read(dates_path) if dates_path.exists() else {}
        dates.update(listing.dates)
        write_json(dates_path, dates)
        missing = imports.keys() - {v for v in versions if v >= BASELINE}
        if missing:
            raise ValueError(f"导入目标未在约定的版本列表范围出现 {sorted(missing)}")
        for version in sorted(v for v in versions if v >= BASELINE):
            existing = list((ROOT / str(version) / "01-Decoded/package-index").glob("*/inventory.json"))
            # Recover if the process stopped between creating an inventory and writing its source receipt.
            target = INBOX / f"RoyalMatch_{version}_APKPure.xapk"
            has_receipt = any((ROOT / str(version) / "00-Package").glob("APKPure-*.json"))
            # An indexed automatic download can outlive an interrupted handoff.
            automatic = any(Path(read(p)["source_path"]).name == target.name for p in existing)
            if existing and (has_receipt or not (target.exists() or automatic)) and version not in imports:
                continue
            try:
                status["receipts"][str(version)] = acquire(version, imports.get(version))
            except Exception as e:
                status["errors"][str(version)] = str(e)
    except Exception as e:
        status["errors"]["listing"] = str(e)
    if not status["errors"]:
        status["last_success_day"] = today
    write_json(STATUS, status)
    return not status["errors"]


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--cycle", action="store_true", help="同时执行本机收件扫描，供 Windows 计划任务使用")
    parser.add_argument("--force", action="store_true", help="当天重新检查版本源")
    parser.add_argument("--use", action="append", nargs=2, metavar=("VERSION", "DOWNLOADED_XAPK"), default=[],
                        help="校验并复用已完整下载的样本")
    options = parser.parse_args()
    inputs = {int(version): Path(path) for version, path in options.use}
    try:
        ok = sync(options.force, inputs)
    finally:
        if options.cycle:
            inbox = subprocess.run([sys.executable, "-B", str(Path(__file__).with_name("packages.py")), "inbox"])
            reports = subprocess.run([sys.executable, "-B", str(Path(__file__).with_name("difference_ledger.py"))],
                                     capture_output=True)
            view = subprocess.run([sys.executable, "-B", str(Path(__file__).with_name("version_web.py"))],
                                  capture_output=True) if reports.returncode == 0 else None
            report_code = reports.returncode or view.returncode
            catalog(ROOT)
            write_json(INBOX / "product-report-status.json", dict(checked=stamp(), exit_code=report_code,
                       web_view="可视化/Royal Match版本观察.html",
                       target="Royal Match版本差异基础表.csv", result=reports.stdout.decode(errors="replace").strip(),
                       error=(reports.stderr+(view.stderr if view else b"")).decode(errors="replace")[-2000:]))
    raise SystemExit(0 if ok and (not options.cycle or (inbox.returncode == report_code == 0)) else 1)
