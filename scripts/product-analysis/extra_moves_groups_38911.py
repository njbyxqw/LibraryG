"""Recover the 38911 multiplier-specific extra-move price tables from the native library and metadata."""
import argparse
import io
import json
import re
import struct
from pathlib import Path

import capstone
from elftools.elf.elffile import ELFFile
from baseline_38911 import SOURCE_HASH, VERSION, sha, check


def build():
    base = VERSION/"01-Decoded/baseline-38911"
    index = (base/"members.json").read_bytes()
    receipt = json.loads((base/"receipt.json").read_bytes())
    check(receipt["xapk_sha256"]==SOURCE_HASH and receipt["members_sha256"]==sha(index),"38911 index")
    def member(name):
        [row]=[r for r in json.loads(index) if r[1].endswith("/"+name)]
        data=(base/row[4]).read_bytes()
        check(sha(data)==row[3],name)
        return data
    lib, metadata = member("libil2cpp.so"), member("global-metadata.dat")
    audit=VERSION/"04-ReverseEngineering"
    symbols=(audit/"CommonTools-Audit/dump/dump/script.json").read_bytes()
    mapping=json.loads(symbols)
    fields={v["Address"]:v["Name"] for v in mapping["ScriptMetadata"]}
    methods={v["Address"]:v["Name"] for v in mapping["ScriptMethod"]}
    elf=ELFFile(io.BytesIO(lib))
    def raw(address,size):
        offset=next(elf.address_offsets(address,size))
        return lib[offset:offset+size]
    decoder=capstone.Cs(capstone.CS_ARCH_ARM64,capstone.CS_MODE_LITTLE_ENDIAN)
    registers,initializers={},[]
    reference=None
    # Resolve ADRP/LDR slots feeding x1 in each RuntimeHelpers.InitializeArray call.
    region=raw(0x1ca613c,0x2a8)
    for ins in decoder.disasm(region,0x1ca613c):
        if ins.mnemonic=="adrp":
            dest,imm=ins.op_str.split(", #")
            registers[dest]=int(imm,0)
        elif ins.mnemonic=="ldr":
            match=re.fullmatch(r"(x\d+), \[(x\d+)(?:, #(0x[\da-f]+|\d+))?\]",ins.op_str)
            if match:
                dest,src,off=match.groups()
                address=registers.get(src)
                registers.pop(dest,None)
                if address is not None:
                    if dest=="x1" and fields.get(address,"").startswith("Field$"):
                        reference=fields[address].split(".")[-1]
                    try:
                        registers[dest]=struct.unpack("<Q",raw(address+int(off or "0",0),8))[0]
                    except StopIteration:
                        pass
        elif ins.mnemonic=="bl" and methods.get(int(ins.op_str[1:],0),"").endswith("RuntimeHelpers$$InitializeArray"):
            check(reference and re.fullmatch("[A-F0-9]{64}",reference),hex(ins.address))
            initializers.append(dict(callsite=hex(ins.address),field_sha256=reference.lower()))
            reference=None
    check(len(initializers)==6,"two tables of three five-price arrays")
    wanted={r["field_sha256"] for r in initializers}
    values={}
    for match in re.finditer(rb"(?=((?:[\s\S]{2}\x00\x00){5}))",metadata):
        prices=struct.unpack("<5I",match[1])
        if min(prices)==0 or prices[0]>prices[-1]:
            continue
        digest=sha(match[1])
        if digest in wanted:
            values[digest]=dict(metadata_offset=match.start(),prices=prices)
    check(wanted==values.keys(),"field payload digest")
    for i,row in enumerate(initializers):
        row.update(group="low" if i<3 else "high",multiplier=i%3+1,**values[row["field_sha256"]])
    proof={}
    needed={"EgoManager":[".cctor","GetEgoPackage","SetInviteFriendsEgoPrice","SetMultiplierSelectionAbEgoPriceValues"],
            "MultiplierSelectionManager":["IsLowEgoGroup","IsHighEgoGroup","IsSelectionActiveForCurrentLevel"],
            "InviteFriendsLevelData":["SetEgoPrice"]}
    for cls,names in needed.items():
        [path]=(audit/"Windows-Audit/isil").rglob(cls+".txt")
        blocks=path.read_text("utf-8-sig").split("Method: ")[1:]
        for name in names:
            [block]=[b for b in blocks if " "+name+"(" in b.splitlines()[0]]
            pcs=re.findall(r"^\s*(0x[\dA-F]+) \w+",block.split("ISIL:")[0],re.M)
            start=int(pcs[0],16)
            check(methods[start].endswith("."+cls+"$$"+name),name)
            body=raw(start,len(pcs)*4)
            lines=[]
            for ins in decoder.disasm(body,start):
                label=methods.get(int(ins.op_str[1:],0),"") if ins.mnemonic in ("b","bl") else ""
                lines.append(f"{ins.address:#x} {ins.mnemonic} {ins.op_str} {label}".rstrip())
            proof[cls+"."+name]=dict(sha256=sha(body),instructions=lines)
    return dict(xapk_sha256=SOURCE_HASH,lib_sha256=sha(lib),metadata_sha256=sha(metadata),symbols_sha256=sha(symbols),
                script_sha256=sha(Path(__file__).read_bytes()),capstone=capstone.__version__,tables=initializers,methods=proof)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",required=True,type=Path)
    dest=parser.parse_args().out
    data=json.dumps(build(),ensure_ascii=False,indent=2).encode()
    with dest.open("xb") as f:
        f.write(data)
    print(sha(data))
