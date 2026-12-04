"""Verify the five default extra-move offers and the consumer in the original 38911 native library."""
import argparse
import csv
import io
import json
import re
import zipfile
from pathlib import Path

import capstone
from elftools.elf.elffile import ELFFile
from baseline_38911 import REPORT_ZIP, SOURCE_HASH, VERSION, sha, check


def audit():
    base = VERSION / "01-Decoded/baseline-38911"
    index = (base / "members.json").read_bytes()
    receipt = json.loads((base / "receipt.json").read_bytes())
    check(sha(index) == receipt["members_sha256"] and receipt["xapk_sha256"] == SOURCE_HASH, "input")
    [lib] = [r for r in json.loads(index) if r[1].endswith("/libil2cpp.so")]
    data = (base / lib[4]).read_bytes()
    with zipfile.ZipFile(REPORT_ZIP) as z:
        proof = json.loads(z.read("economy/经济原生证据.json"))
        table = z.read("economy/默认续步.csv")
    check(sha(data) == lib[3] == proof["libil2cpp_sha256"] and proof["package_sha256"] == SOURCE_HASH, "native binary")
    elf = ELFFile(io.BytesIO(data))
    decoder = capstone.Cs(capstone.CS_ARCH_ARM64,capstone.CS_MODE_LITTLE_ENDIAN)
    def region(start, size):
        offset = next(elf.address_offsets(start, size))
        return data[offset:offset+size]
    audit_root = VERSION / "04-ReverseEngineering"
    symbols = (audit_root / "CommonTools-Audit/dump/dump/script.json").read_bytes()
    methods = {r["Address"]:r for r in json.loads(symbols)["ScriptMethod"]}
    offers, total = [], 0
    for row in csv.DictReader(io.StringIO(table.decode("utf-8-sig")), skipinitialspace=True):
        call = int(row["constructor_callsite_va"], 16)
        block = region(call - 36, 40)
        values = {}
        for ins in decoder.disasm(block, call-36):
            if ins.mnemonic == "mov":
                m = re.fullmatch(r"w([1-5]), (wzr|#(?:0x[\da-f]+|\d+))",ins.op_str)
                if m:
                    values[int(m[1])] = 0 if m[2] == "wzr" else int(m[2][1:],0)
        check(ins.address == call and ins.mnemonic == "bl", hex(call))
        ctor = methods[int(ins.op_str[1:],0)]
        check(ctor["Name"].endswith("EgoPackage$$.ctor"), ctor["Name"])
        fields = ["price_coins","default_moves","rocket","tnt","lightball"]
        checked = {field:values[i] for i,field in enumerate(fields,1)}
        check(all(checked[k] == int(row[k]) for k in fields), row)
        total += checked["price_coins"]
        check(total == int(row["cumulative_coins_to_this_step"]),row)
        offers.append(dict(purchase=int(row["purchase_number"]),va=hex(call),bytes=block.hex(),
                           cumulative_price=total, **checked))
    check([x["purchase"] for x in offers] == list(range(1,6)), "tier coverage")
    [source] = (audit_root / "Windows-Audit/isil").rglob("EgoManager.txt")
    contents = source.read_bytes()
    blocks = contents.decode("utf-8-sig").split("Method: ")[1:]
    consumers = {}
    for name in ("GetEgoPackageIndex", "GetEgoPackage"):
        [text] = [x for x in blocks if " "+name+"(" in x.splitlines()[0]]
        pcs = re.findall(r"^\s*(0x[\dA-F]+) \w+",text.split("ISIL:")[0],re.M)
        start = int(pcs[0],16)
        raw = region(start,4*len(pcs))
        check(methods[start]["Name"].endswith("EgoManager$$"+name),name)
        instructions = []
        for ins in decoder.disasm(raw,start):
            line = f"{ins.address:#x} {ins.mnemonic} {ins.op_str}"
            if ins.mnemonic in ("b","bl"):
                line += " " + methods.get(int(ins.op_str[1:],0),{}).get("Name","")
            instructions.append(line)
        consumers[name] = dict(sha256=sha(raw),instructions=instructions)
    return dict(xapk_sha256=SOURCE_HASH, lib_sha256=lib[3], reference_csv_sha256=sha(table),
                symbols_sha256=sha(symbols), isil_sha256=sha(contents), ctor_signature=ctor["Signature"],
                offers=offers, consumers=consumers, capstone=capstone.__version__, script_sha256=sha(Path(__file__).read_bytes()))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,required=True)
    dest = parser.parse_args().out
    data = json.dumps(audit(),ensure_ascii=False,indent=2).encode()
    with dest.open("xb") as f:
        f.write(data)
    print(sha(data))
