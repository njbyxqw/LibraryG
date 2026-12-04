"""Verify multiplier experiment selectors and query the archived device-1 user snapshots."""
import argparse
import io
import json
import sqlite3
from pathlib import Path

import capstone
from elftools.elf.elffile import ELFFile
from baseline_38911 import SOURCE_HASH, VERSION, check, sha


def build():
    base = VERSION / "01-Decoded/baseline-38911"
    index = (base / "members.json").read_bytes()
    receipt = json.loads((base / "receipt.json").read_bytes())
    check(receipt["xapk_sha256"] == SOURCE_HASH and receipt["members_sha256"] == sha(index), "baseline")
    [row] = [r for r in json.loads(index) if r[1].endswith("/libil2cpp.so")]
    library = (base / row[4]).read_bytes()
    check(sha(library) == row[3], "ARM64 library")
    elf = ELFFile(io.BytesIO(library))
    decoder = capstone.Cs(capstone.CS_ARCH_ARM64, capstone.CS_MODE_LITTLE_ENDIAN)
    selectors = {}
    for name, start, first in (("GetMultiplierSelectionAb", 0x32bffe8, 213),
                               ("GetMultiplierLevelTypeV2Ab", 0x32be780, 239)):
        offset = next(elf.address_offsets(start, 48))
        code = library[offset:offset + 48]
        instructions = list(decoder.disasm(code, start))
        check(len(instructions) == 12, name)
        decoded = [(i.mnemonic, i.op_str) for i in instructions]
        for i, expected in [(2, ("mov", f"w1, #{first:#x}")), (4, ("mov", f"w20, #{first:#x}")),
                            (5, ("bl", "#0x32bb7e0")), (6, ("cmp", "w0, #0")),
                            (9, ("cinc", "w1, w20, eq")), (11, ("b", "#0x32bb7e0"))]:
            check(decoded[i] == expected, (name, i, decoded[i]))
        selectors[name] = dict(address=hex(start), sha256=sha(code), first=first,
                               fallback_if_zero=first + 1, disassembly=decoded)
    sql = "SELECT Id, Value FROM AbTestTableItem WHERE Id IN (213, 214, 239, 240) ORDER BY Id"
    samples = []
    for folder in ("20261028-device1/level79", "20261028-device1/schedule-probe-matrix",
                   "20261104-device1-cards", "20261104-device1-level553"):
        [path] = [p for p in (VERSION / "05-Runtime" / folder).glob("*U_*.sqlite")
                  if "journal" not in p.name]
        with sqlite3.connect(path.resolve().as_uri() + "?mode=ro&immutable=1", uri=True) as conn:
            count = conn.execute("SELECT count(*) FROM AbTestTableItem").fetchone()[0]
            samples.append(dict(file=path.relative_to(VERSION).as_posix(), sha256=sha(path.read_bytes()),
                                total_ab_rows=count, matching_rows=conn.execute(sql).fetchall()))
    return dict(xapk_sha256=SOURCE_HASH, library_sha256=row[3], selectors=selectors,
                sql=sql, samples=samples, scope="Archived main user databases of one research account; no live or transaction data.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path, required=True)
    data = json.dumps(build(), indent=2).encode()
    with parser.parse_args().out.open("xb") as output:
        output.write(data)
    print(sha(data))
