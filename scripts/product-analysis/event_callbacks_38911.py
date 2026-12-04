"""Check the historical EventsHelper matrix against direct branches in the 38911 ELF."""
import argparse
import csv
import io
import json
import re
import struct
import zipfile
from collections import defaultdict
from pathlib import Path

from elftools.elf.elffile import ELFFile
from baseline_38911 import VERSION, REPORT_ZIP, SOURCE_HASH, sha, check


def rebuild():
    base = VERSION / "01-Decoded/baseline-38911"
    receipt = json.loads((base / "receipt.json").read_bytes())
    check(receipt["xapk_sha256"] == SOURCE_HASH, "baseline identity")
    raw_list = (base / "members.json").read_bytes()
    check(sha(raw_list) == receipt["members_sha256"], "member index")
    [row] = [r for r in json.loads(raw_list) if r[1] == "lib/arm64-v8a/libil2cpp.so"]
    image = (base / row[4]).read_bytes()
    check(sha(image) == row[3] == "017f7d4716f9375d86bbbe006740e8e68e65c776bad757d00d8a3c120ee8f5eb", "ELF")
    elf = ELFFile(io.BytesIO(image))
    with zipfile.ZipFile(REPORT_ZIP) as archive:
        table = archive.read("events/活动与关卡直接回调.tsv")
    reference = list(csv.reader(io.StringIO(table.decode("utf-8-sig")), delimiter="\t"))
    events = reference[0][2:-1]
    managers = {r[0] for r in reference[1:]}
    re_dir = VERSION / "04-ReverseEngineering"
    methods = (re_dir / "CommonTools-Audit/dump/dump/script.json").read_bytes()
    by_addr = defaultdict(list)
    for method in json.loads(methods)["ScriptMethod"]:
        by_addr[method["Address"]].append(method["Name"])
    [isil_file] = (re_dir / "Windows-Audit/isil").rglob("EventsHelper.txt")
    isil = isil_file.read_bytes()
    blocks = isil.decode("utf-8-sig").split("Method: ")[1:]
    calls = []
    method_proof = {}
    for event in events:
        [block] = [b for b in blocks if " " + event + "(" in b.splitlines()[0]]
        lines = re.findall(r"^\s*(0x[\dA-Fa-f]+) ([^\r\n]+)", block.split("ISIL:")[0], re.M)
        start = int(lines[0][0], 16)
        check(any(n.endswith(".EventsHelper$$" + event) for n in by_addr[start]), event)
        [offset] = elf.address_offsets(start, len(lines) * 4)
        raw = image[offset:offset + 4 * len(lines)]
        for index, ((word,), (pc, asm)) in enumerate(zip(struct.iter_unpack("<I", raw), lines, strict=True)):
            addr = start + index * 4
            check(int(pc, 16) == addr, pc)
            if word >> 26 not in (5, 37):
                continue
            relative = word & 0x3ffffff
            if relative >= 1 << 25:
                relative -= 1 << 26
            target = addr + 4 * relative
            expect = re.fullmatch(r"(?:BL|B) (0x[\da-fA-F]+)", asm)
            check(expect and int(expect[1], 16) == target, (event, pc))
            for name in by_addr.get(target, []):
                cls, _, called = name.rpartition("$$")
                manager = cls.rsplit(".", 1)[-1]
                if manager in managers:
                    calls.append(dict(event=event, manager=manager, called=called, pc=hex(addr), target=hex(target)))
        method_proof[event] = dict(start=hex(start), instructions=len(lines), sha256=sha(raw))
    observed = defaultdict(set)
    for c in calls:
        observed[c["manager"], c["event"]].add(c["called"])
    matrix, differences = [], []
    for row in reference[1:]:
        for event, prev in zip(events, row[2:-1], strict=True):
            found = sorted(observed[row[0], event])
            reported = sorted(filter(None, re.split(r"[,;/、，；\s]+", prev)))
            entry = dict(manager=row[0], held_by_events_helper=row[1] == "True", event=event,
                         earlier=reported, from_elf=found)
            matrix.append(entry)
            if reported != found:
                differences.append(entry)
    return dict(xapk_sha256=SOURCE_HASH, binary_member="config.arm64_v8a.apk!lib/arm64-v8a/libil2cpp.so", binary_sha256=sha(image),
                table_sha256=sha(table), symbols_sha256=sha(methods), isil_sha256=sha(isil),
                script_sha256=sha(Path(__file__).read_bytes()), methods=method_proof,
                matrix=matrix, direct_calls=calls, differences=differences)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    dest = parser.parse_args().out
    result = rebuild()
    data = json.dumps(result, ensure_ascii=False, indent=2).encode()
    with dest.open("xb") as f:
        f.write(data)
    print(len(result["matrix"]), len(result["direct_calls"]), len(result["differences"]), sha(data))
