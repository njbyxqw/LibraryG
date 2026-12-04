"""Capture a pair of Royal Match scene observations on the dedicated Windows MuMu."""
import argparse
import hashlib
import json
import os
import re
import subprocess
import tempfile
from datetime import datetime
from pathlib import Path

LG = Path(__file__).resolve().parents[2]
MUMU = Path(os.environ.get("MUMU_BIN", "E:/MuMuPlayer/nx_main"))
PACKAGE = "com.dreamgames.royalmatch"


def now():
    return datetime.now().astimezone().isoformat(timespec="seconds")


def command(*args):
    return subprocess.check_output(list(map(str, args)), timeout=90)


def save(path, data):
    path.write_text(json.dumps(data, ensure_ascii=False, indent=2), encoding="utf-8")


def changes(old, new):
    return {"added": sorted(new.keys() - old.keys()), "removed": sorted(old.keys() - new.keys()),
            "changed": sorted(k for k in old.keys() & new.keys() if old[k] != new[k])}


def capture(opts):
    if opts.instance <= 0 or not re.fullmatch(r"产品分析(?:-[^/\\]+)?", opts.instance_name):
        raise ValueError("请选择产品分析专用设备；实例 0 不参与调研")
    mgr = json.loads(command(MUMU / "MuMuManager.exe", "info", "-v", opts.instance))
    if (str(mgr.get("index")) != str(opts.instance) or mgr.get("name") != opts.instance_name
            or mgr.get("is_main") is not False or mgr.get("info_source") != "rpc"
            or not mgr.get("is_android_started") or mgr.get("adb_host_ip") != "127.0.0.1"):
        raise ValueError("专用实例的编号、名称、运行状态或本地端点尚未核实")
    serial = f"127.0.0.1:{int(mgr['adb_port'])}"
    adb = MUMU / "adb.exe"
    command(adb, "connect", serial)

    def shell(line):
        return command(adb, "-s", serial, "shell", line).decode("utf-8").strip()

    user = int(shell("am get-current-user"))
    desc = shell(f"dumpsys package {PACKAGE}")
    version = re.search(r"\bversionCode=(\d+)", desc).group(1)
    version_name = re.search(r"\bversionName=(\S+)", desc).group(1)
    def identity():
        paths = shell(f"pm path --user {user} {PACKAGE}").splitlines()
        hashes = {}
        for line in paths:
            if not re.fullmatch(r"package:/[A-Za-z0-9/_.=~+-]+\.apk", line):
                raise ValueError("无法识别安装路径")
            path = line.removeprefix("package:")
            hashes[path.rsplit("/", 1)[1]] = shell(f"sha256sum '{path}'").split()[0]
        if "base.apk" not in hashes:
            raise ValueError("未发现基础 APK")
        return hashes

    def focus():
        line = next((l for l in shell("dumpsys activity activities").splitlines()
                     if "topResumedActivity=" in l and PACKAGE + "/" in l), None)
        if not line:
            raise ValueError("目标应用当前未在前台")
        return line.strip()

    base = LG / "06-PRODUCT-ASSETS" / "RoyalMatch" / version / "05-Runtime"
    base.mkdir(parents=True, exist_ok=True)
    if opts.phase == "before":
        session = Path(tempfile.mkdtemp(prefix=datetime.now().strftime("%Y%m%d-%H%M%S-scene-"), dir=base))
    else:
        if not opts.session:
            raise ValueError("after 需要 --session")
        session = Path(opts.session).resolve()
        if session.parent != base.resolve() or not (session / "before.json").is_file():
            raise ValueError("找不到同版起始样本")
    start = now()
    hashes = identity()
    binding = dict(serial=serial, instance=mgr["name"], index=mgr["index"], android_user=user,
                   account_sample=opts.account, package=PACKAGE, version_code=version,
                   version_name=version_name, installed_sha256=hashes)
    if opts.phase == "after":
        before = json.loads((session / "before.json").read_text(encoding="utf-8"))
        if binding != before["binding"]:
            raise ValueError("两次采样的安装集合、实例或样本别名不同")
    if (session / f"{opts.phase}.json").exists():
        raise FileExistsError("本阶段已完成，原始采样已保留")
    with tempfile.TemporaryDirectory(dir=session) as tmp:
        tmp = Path(tmp)
        root = f"/storage/emulated/{user}/Android/data/{PACKAGE}/files/RemoteLevels"
        listing = shell(f"cd '{root}' && find . -type f -exec sha256sum {{}} +")
        files = {}
        for line in listing.splitlines():
            checksum, name = line.split(None, 1)
            if not re.fullmatch("[0-9a-f]{64}", checksum):
                raise ValueError("缓存哈希读取不完整")
            files[name] = checksum
        activity = focus()
        device_time = shell("date -Iseconds")
        png = command(adb, "-s", serial, "exec-out", "screencap", "-p")
        if not png.startswith(b"\x89PNG\r\n\x1a\n") or b"IEND" not in png[-12:]:
            raise ValueError("截图不完整")
        focus()
        if identity() != hashes:
            raise ValueError("采样期间安装集合发生变化")
        record = dict(start=start, end=now(), device_time=device_time, binding=binding, note=opts.note,
                      activity=activity, cache_dir=root, cache_sha256=files,
                      screenshot_sha256=hashlib.sha256(png).hexdigest(), tool="scene.py v1")
        phase = opts.phase
        (tmp / f"{phase}.png").write_bytes(png)
        save(tmp / f"{phase}.json", record)
        if phase == "after":
            save(tmp / "delta.json", changes(before["cache_sha256"], files))
        for name in [f"{phase}.png"] + (["delta.json"] if phase == "after" else []):
            os.replace(tmp / name, session / name)
        os.replace(tmp / f"{phase}.json", session / f"{phase}.json")
    print(session)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("phase", choices=["before", "after"])
    parser.add_argument("--instance", type=int, default=1)
    parser.add_argument("--instance-name", default="产品分析", help="新建研究专机使用 产品分析-用途，与实例编号同时指定")
    parser.add_argument("--account", required=True, help="研究样本别名")
    parser.add_argument("--note", required=True, help="现场操作或页面说明")
    parser.add_argument("--session")
    capture(parser.parse_args())
