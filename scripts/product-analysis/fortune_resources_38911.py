"""Trace bundle names, resource literals, and direct UI consumers in Royal Match 38911."""
import argparse
import bisect
import io
import json
import re
import sqlite3
import struct
from pathlib import Path

import capstone
from elftools.elf.elffile import ELFFile
from baseline_38911 import SOURCE_HASH, VERSION, sha, check


def build():
    base = VERSION / "01-Decoded/baseline-38911"
    receipt = json.loads((base / "receipt.json").read_bytes())
    members_data = (base / "members.json").read_bytes()
    check(receipt["xapk_sha256"] == SOURCE_HASH and sha(members_data) == receipt["members_sha256"], "baseline")
    members = json.loads(members_data)
    [lib] = [r for r in members if r[1] == "lib/arm64-v8a/libil2cpp.so"]
    data = (base / lib[4]).read_bytes()
    check(sha(data) == lib[3] == "017f7d4716f9375d86bbbe006740e8e68e65c776bad757d00d8a3c120ee8f5eb", "libil2cpp")
    elf = ELFFile(io.BytesIO(data))
    loads = [(s["p_vaddr"], s["p_filesz"], s["p_offset"]) for s in elf.iter_segments(type="PT_LOAD")]
    def read(addr, size):
        for start, length, offset in loads:
            if start <= addr and addr + size <= start + length:
                pos = offset + addr - start
                return data[pos:pos + size]
        raise ValueError(hex(addr))
    root = VERSION / "04-ReverseEngineering"
    sym = (root / "CommonTools-Audit/dump/dump/script.json").read_bytes()
    mapped = json.loads(sym)
    strings = {s["Address"]: s["Value"] for s in mapped["ScriptString"]}
    methods = {s["Address"]: s["Name"] for s in mapped["ScriptMethod"]}
    starts = sorted(set(mapped["Addresses"]) | methods.keys())
    decoder = capstone.Cs(capstone.CS_ARCH_ARM64, capstone.CS_MODE_LITTLE_ENDIAN)
    def dis(start, size):
        return list(decoder.disasm(read(start, size), start))
    def slot_value(slot):
        return strings.get(struct.unpack("<Q", read(slot, 8))[0])
    def literal(first):
        page, load = dis(first, 8)
        check(page.mnemonic == "adrp" and load.mnemonic == "ldr", hex(first))
        return slot_value(int(page.op_str.split("#")[1], 0) + int(load.op_str.split("#")[1][:-1], 0))
    isil = root / "Windows-Audit/isil/IsilDump/Assembly-CSharp/Royal/Scenes/Start/Context/Units/FeatureBundle"
    proof_file = root / "DukesFortune/38911-evidence.json"
    proof = json.loads(proof_file.read_bytes())
    check(proof["xapk_sha256"] == SOURCE_HASH, "previous receipt")
    gate = proof["methods"]["DukesFortuneManager.IsAllBundlesDownloaded"]
    code = read(int(gate["start"], 16), 4 * len(gate["instructions"]))
    check(sha(code) == gate["sha256"], "download gate")
    gates = {}
    for ins in decoder.disasm(code, int(gate["start"], 16)):
        if ins.mnemonic == "mov" and ins.op_str.startswith("w1, #"):
            index = int(ins.op_str.split("#")[-1], 0)
        if ins.mnemonic == "bl" and methods.get(int(ins.op_str[1:], 0), "").endswith("FeatureBundleManager$$IsDownloaded"):
            gates[index] = hex(ins.address)
    check(set(gates) == set(range(160, 165)), "bundle ids")
    suffixes = ["", literal(0x3bbf82c), literal(0x3bbf844)]
    check(suffixes == ["", "sd", "hd"], suffixes)
    bundles, entries, inputs = [], {}, {}
    for path in sorted(isil.glob("DukesFortune*Bundle.txt")):
        text = path.read_bytes()
        inputs[path.name] = sha(text)
        blocks = text.decode("utf-8-sig").split("Method: ")[1:]
        assets = {}
        for block in blocks:
            method = block.splitlines()[0].split("(")[0].split()[-1]
            if method == ".ctor":
                continue
            pcs = re.findall(r"^\s*(0x[\dA-F]+) \w+", block.split("ISIL:")[0], re.M)
            addr = int(pcs[0], 16)
            check(methods[addr].endswith("." + path.stem + "$$" + method), (path.name, method))
            body = dis(addr, 4 * len(pcs))
            if method == "get_BundleType":
                bundle_id = int(body[0].op_str.split("#")[-1], 0)
            pages, refs = {}, {}
            for ins in body:
                if ins.mnemonic == "adrp":
                    reg, immediate = ins.op_str.split(", #")
                    pages[reg] = int(immediate, 0)
                elif ins.mnemonic == "ldr":
                    match = re.fullmatch(r"(x\d+), \[(x\d+), #(0x[0-9a-f]+|\d+)\]", ins.op_str)
                    if match and match[2] in pages:
                        value = slot_value(pages[match[2]] + int(match[3], 0))
                        if value is not None:
                            refs.setdefault(value, []).append(hex(ins.address))
                    pages.pop(ins.op_str.split(",")[0], None)
            assets[method] = dict(va=hex(addr), raw_sha256=sha(read(addr, len(body)*4)), strings=refs, callers=[])
            entries[addr] = assets[method]
        # The switch checks type <= 183, reads a 16-bit entry at table[type], then branches relative to its base.
        case = 0x3bad414 + 4 * struct.unpack("<H", read(0x409db60 + 2*bundle_id, 2))[0]
        name = literal(case)
        check(name and name.startswith("dukesfortune"), case)
        variants = [name + s for s in suffixes] if bundle_id == 161 else [name]
        bundles.append(dict(kind=path.stem, id=bundle_id, gate_callsite=gates[bundle_id],
                            switch_case=hex(case), names=variants, accessors=assets))
    for section in elf.iter_sections():
        if not section["sh_flags"] & 4 or section["sh_type"] != "SHT_PROGBITS":
            continue
        start = section["sh_addr"]
        for i, (word,) in enumerate(struct.iter_unpack("<I", section.data())):
            if word >> 26 not in (5, 37):
                continue
            rel = word & 0x3ffffff
            pc = start + 4*i
            target = pc + 4*(rel - (1 << 26) if rel & (1 << 25) else rel)
            if target in entries:
                owner = starts[bisect.bisect_right(starts, pc)-1]
                entries[target]["callers"].append(dict(pc=hex(pc), owner_va=hex(owner), symbol=methods.get(owner)))
    names = {n for b in bundles for n in b["names"]}
    matched_members = [m[1] for m in members if Path(m[1]).name.casefold() in names]
    samples = {}
    for batch in ("20261028-device1", "20261104-device1-cards", "20261104-device1-level553"):
        local = VERSION / "05-Runtime" / batch
        files = [f for f in local.rglob("*") if f.is_file()]
        tables = []
        for f in sorted(files):
            if f.suffix != ".sqlite" or "before" not in f.name.lower() or "journal" in f.name.lower() or "u_" not in f.name.lower():
                continue
            with sqlite3.connect(f.as_uri() + "?mode=ro&immutable=1", uri=True) as db:
                exists = db.execute("select count(*) from sqlite_master where type='table' and name='DukesFortuneTableItem'").fetchone()[0]
                if exists:
                    tables.append(dict(db_sha256=sha(f.read_bytes()), rows=db.execute("select count(*) from DukesFortuneTableItem").fetchone()[0]))
        samples[batch] = dict(named_files=sorted(f.relative_to(local).as_posix() for f in files if f.name.casefold() in names), tables=tables)
    return dict(xapk_sha256=SOURCE_HASH, lib_sha256=lib[3], symbols_sha256=sha(sym), isil_sha256=inputs,
                script_sha256=sha(Path(__file__).read_bytes()), capstone=capstone.__version__,
                dispatch_bytes=read(0x3bad3f0,36).hex(), scene_quality_branch=read(0x3badc48,48).hex(),
                suffix_function_bytes=read(0x3bbf7cc,140).hex(), bundles=sorted(bundles,key=lambda b:b["id"]),
                matching_package_members=matched_members, dedicated_snapshots=samples)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    path = parser.parse_args().out
    data = json.dumps(build(), ensure_ascii=False, indent=2).encode()
    with path.open("xb") as dest:
        dest.write(data)
    print(sha(data))
