"""Build a version-scoped activity and offer evidence index from shipped IL2CPP metadata."""
import bisect
import hashlib
import io
import json
import re
import struct
import subprocess
import tempfile
import zipfile
from collections import defaultdict
from pathlib import Path

from capstone import Cs, CS_ARCH_ARM, CS_ARCH_ARM64, CS_MODE_ARM, CS_MODE_THUMB, CS_MODE_LITTLE_ENDIAN
from elftools.elf.elffile import ELFFile
from package_modules import ROOT, read, split_bytes
from packages import file_hash, write_json
from mechanism_rules import RULES, supported_findings

DUMPER = ROOT / "39781/04-ReverseEngineering/Period-Audit/dump/il2cppdumper_runtime/Il2CppDumper.exe"
DECL = re.compile(r"^.*?\b(?:class|struct|enum) ([\w.]+)[^\n]*// TypeDefIndex: (\d+)", re.M)
METHOD = re.compile(r"// RVA: (0x[0-9a-fA-F]+)[^\n]*\n\s*[^\n]*? ([\w.]+)\([^\n]*\) \{ \}")
TOPICS = {
    "入口": ("OnIconClick", "OnClick", "TryAddStartDialog", "OnAreaUnlocked", "OnLeagueEntered", "TryEnterEvent"),
    "玩法或购买": ("WonAttackLevel", "WonLevel", "TryStartOffer", "TryEnterAttackLevel", "UpdateProgress", "TryBuy", "Buy"),
    "奖励": ("ClaimStepRewards", "ClaimRewards", "GetRewards", "FinishPurchase", "ClaimPassStepRewards"),
}
EXTRA = {"AttackLevelContext", "AttackLevelProgression", "AttackEventLevelProvider"}
ALIASES = {"web_shop":{"ShopMenuWebShopPackageView","XsollaWebShopManager"},"live_activities":{"LiveActivityAssetHelper","LiveActivitiesManager"}}
META = "assets/bin/Data/Managed/Metadata/global-metadata.dat"


def symbol_index(path):
    classes, addresses = {}, defaultdict(list)
    for block in path.read_text(encoding="utf-8-sig").split("// Namespace: "):
        decl = DECL.search(block)
        if not decl:
            continue
        name = decl[1]
        methods = {}
        for address, method in METHOD.findall(block):
            addr = int(address, 16)
            if addr:
                addresses[addr].append(name + "." + method)
                methods.setdefault(method, []).append(addr)
        fields = block.partition("// Fields")[2].split("// Properties")[0].split("// Methods")[0]
        classes[name] = dict(index=int(decl[2]), methods=methods, fields=fields.strip().splitlines())
    return classes, addresses


def build_evidence(dump, native, arm64, groups, review):
    classes, symbols = symbol_index(dump)
    starts = sorted(symbols)
    elf = ELFFile(io.BytesIO(native))
    segs = [(s["p_vaddr"], s["p_vaddr"] + s["p_filesz"], s["p_offset"]) for s in elf.iter_segments() if s["p_type"] == "PT_LOAD"]
    dis = Cs(CS_ARCH_ARM64, CS_MODE_LITTLE_ENDIAN) if arm64 else None
    arm = Cs(CS_ARCH_ARM,CS_MODE_ARM)
    thumb = Cs(CS_ARCH_ARM,CS_MODE_THUMB)
    def method(owner, name):
        addrs = classes.get(owner, {}).get("methods", {}).get(name, [])
        if len(set(addrs)) != 1:
            return None
        addr = addrs[0]
        result = dict(name=owner+"."+name, rva=hex(addr), calls=[])
        index = bisect.bisect_right(starts, addr)
        if index == len(starts):
            return result
        if not arm64:
            if elf["e_machine"]!="EM_ARM":return result
            decoder=thumb if addr & 1 else arm
            address=addr & ~1
            for lo,hi,offset in segs:
                if not lo<=address<hi:continue
                end=min(starts[index]&~1,hi,address+32768)
                raw=native[offset+address-lo:offset+end-lo]
                result["bytes_sha256"]=hashlib.sha256(raw).hexdigest()
                instructions=[]
                for ins in decoder.disasm(raw,address):
                    if owner+"."+name in review:instructions.append(f"{ins.address:#x} {ins.mnemonic} {ins.op_str}")
                    if ins.mnemonic not in ("b","b.w","bl","blx") or not ins.op_str.startswith("#0x"):continue
                    target=int(ins.op_str[1:],16)
                    names=symbols.get(target,[]) + symbols.get(target|1,[])
                    if names:result["calls"].append(dict(pc=hex(ins.address),target=hex(target),names=names[:8]))
                if instructions:result["instructions"]=instructions
                break
            return result
        for lo, hi, offset in segs:
            if lo <= addr < hi:
                size = min(starts[index], hi, addr+32768)-addr
                raw = native[offset+addr-lo:offset+addr-lo+size]
                result["bytes_sha256"] = hashlib.sha256(raw).hexdigest()
                for n,(w,) in enumerate(struct.iter_unpack("<I", raw[:len(raw)//4*4])):
                    if w >> 26 not in (5, 37):
                        continue
                    off = w & 0x3ffffff
                    pc = addr + 4*n
                    target = pc + (off if off < 0x2000000 else off-0x4000000)*4
                    if target in symbols:
                        result["calls"].append(dict(pc=hex(pc), target=hex(target), names=symbols[target][:8]))
                if owner+"."+name in review:
                    result["instructions"] = [f"{i.address:#x} {i.mnemonic} {i.op_str}" for i in dis.disasm(raw,addr)]
                break
        return result
    out = {}
    for group in groups:
        slug = group.replace("_","").lower()
        related = {k:c for k,c in classes.items() if k.lower().startswith(slug) or k in ALIASES.get(group,set()) or (group=="attack_event" and k in EXTRA)}
        item = dict(types={}, methods={}, topics={})
        for k,c in related.items():
            item["types"][k] = dict(index=c["index"], fields=[x.strip() for x in c["fields"] if ";" in x])
        for topic, verbs in TOPICS.items():
            possible = [(k,v) for v in verbs for k,c in related.items() if v in c["methods"]]
            possible.sort(key=lambda p:(verbs.index(p[1]), not p[0].endswith(("Manager","GameModel","Icon")), p[0]))
            for owner,name in possible[:3]:
                info=method(owner,name)
                if info:
                    item["methods"][info["name"]]=info
                    item["topics"].setdefault(topic,[]).append(info["name"])
        for full in review:
            owner, _, name = full.rpartition(".")
            if owner in related:
                info = method(owner,name)
                if info:item["methods"][full]=info
        out[group]=item
    return out


def collect(path, groups):
    dest=path.parent/"product-mechanics.json"
    reviewfile=path.parent/"mechanism-review.json"
    review=read(reviewfile) if reviewfile.exists() else {}
    refs={ref for feature in review.get("features",{}).values() for row in feature["findings"] for ref in row["refs"]}
    refs.update(caller for group in groups for _,caller,_,_ in RULES.get(group,[]))
    meta=read(path)
    cache=dict(script=file_hash(Path(__file__)), rules=file_hash(Path(__file__).with_name("mechanism_rules.py")), sample=path.parent.name, groups=sorted(groups),review=file_hash(reviewfile) if review else "")
    if dest.exists():
        cached=read(dest)
        if cached.get("cache")==cache and cached.get("status")=="ok":return cached,dest
    result=dict(cache=cache,version=meta["version_name"],features={},status="pending")
    abis=[k for k in meta["splits"] if "arm64" in k or "armeabi" in k]
    if not abis or not DUMPER.exists():
        result["reason"]="缺少对应架构或本机 IL2CPP 解析工具"
    else:
        abi=next((k for k in abis if "arm64" in k),abis[0])
        with zipfile.ZipFile(io.BytesIO(split_bytes(meta,"base"))) as z:metadata=z.read(META)
        with zipfile.ZipFile(io.BytesIO(split_bytes(meta,abi))) as z:
            member=next(k for k in z.namelist() if k.endswith("/libil2cpp.so"))
            native=z.read(member)
        identity=dict(metadata=hashlib.sha256(metadata).hexdigest(),native=hashlib.sha256(native).hexdigest())
        result.update(identity=identity,abi=abi,metadata_member=META,native_member=member,dumper_sha256=file_hash(DUMPER))
        with tempfile.TemporaryDirectory(prefix="rm-mechanics-") as temporary:
            tmp=Path(temporary)
            dump=tmp/"dump.cs"
            existing=path.parent/"mechanism-inputs"
            if (existing/"symbols/dump.cs").exists() and file_hash(existing/"libil2cpp.so")==identity["native"] and file_hash(existing/"global-metadata.dat")==identity["metadata"]:
                dump=existing/"symbols/dump.cs"
            else:
                binary=tmp/"libil2cpp.so";binary.write_bytes(native)
                dat=tmp/"global-metadata.dat";dat.write_bytes(metadata)
                try:
                    subprocess.run([str(DUMPER),str(binary),str(dat),str(tmp)],input=b"\n",stdout=subprocess.PIPE,stderr=subprocess.STDOUT,cwd=tmp,timeout=210)
                except subprocess.TimeoutExpired:
                    result["reason"]="索引超时"
            if dump.exists() and dump.stat().st_size>10000:
                result["features"]=build_evidence(dump,native,"arm64" in abi,groups,refs)
                result["status"]="ok"
                if review and review.get("identity")==identity:
                    for g,notes in review["features"].items():
                        if g not in result["features"]:continue
                        feature=result["features"][g]
                        feature["findings"]=[row for row in notes["findings"] if all(k in feature["methods"] for k in row["refs"])]
                        if len(feature["findings"])==len(notes["findings"]):feature["headline"]=notes["headline"]
                    result["review_sources"]=review.get("sources",{})
            else:result.setdefault("reason","未生成可读的类型和方法索引")
    write_json(dest,result)
    return result,dest


def for_report(path,groups):
    if not groups:return {},None
    report,dest=collect(path,groups)
    cards={}
    for group,x in report["features"].items():
        cards[group]=dict(headline=x.get("headline",""),findings=x.get("findings") or supported_findings(group,x["methods"]),candidates={})
        for topic,names in x["topics"].items():
            for name in names:
                calls=[c["names"][0] for c in x["methods"][name]["calls"] if any(t in c["names"][0].lower() for t in ("reward","inventory","purchase","progress","pushdialog","startoffer","claim","levelentry"))]
                cards[group]["candidates"][topic]=dict(method=name,calls=list(dict.fromkeys(calls))[:3])
                if calls:break
    return cards,dest
