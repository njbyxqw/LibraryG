"""Reproduce Castle task costs, chest and ladder reward evidence and four archived user snapshots."""
import argparse
import base64
import io
import json
import re
import sqlite3
import struct
import zipfile
from pathlib import Path

import capstone
import UnityPy
from elftools.elf.elffile import ELFFile
from baseline_38911 import VERSION, SOURCE_HASH, check, sha
from packages import file_hash

SAMPLE_DIRS = ("20261028-device1/level79", "20261028-device1/schedule-probe-matrix",
               "20261104-device1-level553", "20261104-device1-cards")
SQL = """SELECT Key, Value FROM KeyValue WHERE Key IN
('Area','Level','Stars','Coins','InGameInventory','PreLevelInventory','LadderOfferConfig') ORDER BY Key"""


def ladder(doc):
    steps = doc["steps"]
    check([s["s"] for s in steps] == list(range(1, len(steps)+1)), "step sequence")
    return dict(version=doc.get("version"), theme=doc.get("theme"), count=len(steps),
                steps_sha256=sha(json.dumps(steps,sort_keys=True,separators=(",",":")).encode()),
                paid=[[s["s"],s["p"]] for s in steps if s["p"]],
                first_six=[{k:s[k] for k in ("s","p","a","r","c") if k in s} for s in steps[:6]])


def archived_samples():
    samples = []
    for folder in SAMPLE_DIRS:
        [db] = [p for p in (VERSION / "05-Runtime" / folder).glob("*U_*.sqlite") if "journal" not in p.name]
        with sqlite3.connect(db.as_uri()+"?mode=ro&immutable=1",uri=True) as conn:
            values = dict(conn.execute(SQL))
        cfg = values.pop("LadderOfferConfig")
        area, chest, bits = struct.unpack("<iii", base64.b64decode(values["Area"],validate=True))
        check(area == 1 and 0 <= bits < 64, folder)
        samples.append(dict(file=db.relative_to(VERSION).as_posix(), sha256=file_hash(db), values=values,
                            area_id=area, chest_status=chest, completed=[i+1 for i in range(6) if bits & (1<<i)],
                            ladder_config_sha256=sha(cfg.encode()), ladder=ladder(json.loads(cfg))))
    return samples


def native(library):
    audit = VERSION / "04-ReverseEngineering"
    symbols = (audit/"CommonTools-Audit/dump/dump/script.json").read_bytes()
    symbols_by_address = {m["Address"]:m["Name"] for m in json.loads(symbols)["ScriptMethod"]}
    elf = ELFFile(io.BytesIO(library))
    decoder = capstone.Cs(capstone.CS_ARCH_ARM64, capstone.CS_MODE_LITTLE_ENDIAN)
    methods = {}
    for cls, names in {
        "AreaManager": ("Build","ClaimChest","GetAreaChestRewards","UnlockNextArea"),
        "EpisodeChestPanel": ("OpenChest",),
        "UserAreaData": ("GetTaskValue","ToByteArray","EncodeAsString","UpdateAreaData","UpdateAreaTask"),
        "LadderOfferManager": ("IncrementStepAndAvailability",),
        "LadderOfferTypeTwoPackageView": ("BuyFree","OnComplete"),
    }.items():
        [source] = (audit/"Windows-Audit/isil").rglob(cls+".txt")
        blocks = source.read_text("utf-8-sig").split("Method: ")[1:]
        for name in names:
            [block] = [b for b in blocks if f" {name}(" in b.splitlines()[0]]
            pcs = [int(p,16) for p in re.findall(r"^\s*(0x[\dA-F]+) \w+",block.split("ISIL:")[0],re.M)]
            start = pcs[0]
            check(pcs == list(range(start, pcs[-1]+4,4)) and
                  symbols_by_address[start].endswith("."+cls+"$$"+name), (cls,name))
            length = len(pcs)*4
            off = next(elf.address_offsets(start, length))
            body = library[off:off+length]
            code = []
            for ins in decoder.disasm(body,start):
                callee = symbols_by_address.get(int(ins.op_str[1:],0),"") if ins.mnemonic in ("bl","b") else ""
                code.append(f"{ins.address:#x} {ins.mnemonic} {ins.op_str} {callee}".rstrip())
            check(len(code)==len(pcs), name)
            methods[cls+"."+name] = dict(start=hex(start), bytes_sha256=sha(body), instructions=code)
    reward_keys = {}
    for site in (0x3d1dcd0,0x3d1dce4,0x3d1dcf8,0x3d1dd0c,0x3d1dd20):
        off = next(elf.address_offsets(site-12,16))
        a,b,_,call = decoder.disasm(library[off:off+16],site-12)
        check(call.mnemonic=="bl" and call.op_str=="#0x3c961c0" and a.mnemonic==b.mnemonic=="mov"
              and a.op_str.startswith("w1, #") and b.op_str.startswith("w2, #"), hex(site))
        reward_keys[int(a.op_str.split("#")[1],0)] = int(b.op_str.split("#")[1],0)
    check(reward_keys=={1:250,6:1,13:1,11:1,12:1},"first chest")
    return dict(library_sha256=sha(library), symbols_sha256=sha(symbols), methods=methods,
                chest_reward_type_amount=reward_keys)


def build():
    inventory = json.loads(next((VERSION/"01-Decoded/package-index").glob("*/inventory.json")).read_bytes())
    [source] = (VERSION/"00-Package").rglob("*.xapk")
    check(file_hash(source)==SOURCE_HASH, "38911 XAPK")
    def member(split, name):
        rec = inventory["splits"][split]
        with zipfile.ZipFile(source) as z:
            apk = z.read(rec["member"])
        check(sha(apk)==rec["sha256"],split)
        with zipfile.ZipFile(io.BytesIO(apk)) as z:
            data = z.read(name)
        check(sha(data)==rec["entries"][name][1], name)
        return data
    bundle = member("UnityDataAssetPack","assets/bin/Data/datapack.unity3d")
    env = UnityPy.Environment()
    env.load_file(bundle,name="datapack.unity3d")
    wanted = {131424,6951,8074,12104,13322}
    objects = {o.path_id:o for o in env.objects if o.assets_file.name=="resources.assets" and o.path_id in wanted}
    area = objects[131424].get_raw_data()
    check(sha(area)=="44bc40526187d9c2f6342e7714946267a149d07a19da2de236177e532454090b","Area01AreaConfig")
    check(area[32:48]==b"Area01AreaConfig" and struct.unpack_from("<i",area,64)[0]==6,"task count")
    tasks = []
    for index in range(6):
        offset = 68+36*index
        task,cost,parent,extra = struct.unpack_from("<4i",area,offset)
        check(task==index+1 and extra==0,"Castle task layout")
        tasks.append(dict(id=task,cost=cost,parent=parent,object_offset=offset))
    offers = {}
    for pid in sorted(wanted-{131424}):
        obj = objects[pid].read()
        payload = obj.m_Script.encode("utf8","surrogateescape")
        offers[obj.m_Name] = dict(path_id=pid,sha256=sha(payload),**ladder(json.loads(payload)))
    library = member("config.arm64_v8a","lib/arm64-v8a/libil2cpp.so")
    return dict(xapk_sha256=SOURCE_HASH,bundle_sha256=sha(bundle),castle_object_sha256=sha(area),
                tasks=tasks,native=native(library),offers=offers,sql=SQL,snapshots=archived_samples(),
                script_sha256=file_hash(Path(__file__)),tools=dict(UnityPy=UnityPy.__version__,capstone=capstone.__version__))


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",required=True,type=Path)
    dest=parser.parse_args().out
    data=json.dumps(build(),ensure_ascii=False,indent=2,sort_keys=True).encode("utf8")
    with dest.open("xb") as out:
        out.write(data)
    print(sha(data))
