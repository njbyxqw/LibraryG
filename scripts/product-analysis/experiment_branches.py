"""Compare IL2CPP experiment queries and their consumers in archived Android packages."""
import bisect
import hashlib
import io
import itertools
import re
import struct
import subprocess
import tempfile
import zipfile
from pathlib import Path

from capstone import Cs, CS_ARCH_ARM, CS_ARCH_ARM64, CS_MODE_ARM, CS_MODE_LITTLE_ENDIAN
from elftools.elf.elffile import ELFFile
from packages import file_hash, read, write_json
from package_modules import split_bytes
from product_mechanics import DUMPER, META, symbol_index


def answer(code, values):
    """Evaluate only small get_Item expressions. Unknown instructions invalidate the example."""
    by_pc={pc:i for i,(pc,_,_) in enumerate(code)}
    regs={}
    same=None
    idx=0
    for _ in range(100):
        pc,op,arg=code[idx]
        atoms=arg.split(", ")
        def value(x):
            if x.startswith("#"):return int(x[1:],0)
            return 0 if x=="wzr" else regs[x]
        if op in ("stp","ldp","str","ldr"):
            if "[sp" not in arg:raise ValueError(op)
        elif op=="mov" and atoms[0].startswith("w"):regs[atoms[0]]=value(atoms[1])
        elif op=="mov" and arg in ("x19, x0","x0, x19"):pass
        elif op in ("b","bl") and arg=="AbTestHelper.get_Item":
            result=values.get(regs["w1"],0)
            if op=="b":return result
            regs["w0"]=result
        elif op=="cmp":same=value(atoms[0])==value(atoms[1])
        elif op in ("b.eq","b.ne","b"):
            if op!="b" and same is None:raise ValueError("unknown flags")
            if op=="b" or same==(op=="b.eq"):
                idx=by_pc[int(arg[1:],16)];continue
        elif op in ("cinc","cset") and atoms[-1] in ("eq","ne") and same is not None:
            regs[atoms[0]]=(value(atoms[1]) if op=="cinc" else 0)+int(same==(atoms[-1]=="eq"))
        elif op=="ret":return regs["w0"]
        else:raise ValueError(op)
        idx+=1
    raise ValueError("unresolved")


def answer_arm(code, values, lookup):
    """Evaluate ARM-mode integer predicates with a completed IL2CPP metadata initialization."""
    by_pc={pc:i for i,(pc,_,_) in enumerate(code)}
    regs={"r0":"this"}
    same=None
    idx=0
    for _ in range(250):
        _,op,arg=code[idx]
        atoms=arg.split(", ")
        def value(x):return int(x[1:],0) if x.startswith("#") else regs[x]
        if op=="push" or op=="pop" and "pc" not in arg:pass
        elif op=="pop" and "pc" in arg:return regs["r0"]
        elif op=="bx" and arg=="lr":return regs["r0"]
        elif op=="ldrb" and re.fullmatch(r"r[01], \[r[567]\]",arg) and regs.get(arg[-3:-1])=="initialized":regs[atoms[0]]=1
        elif op=="ldr" and "[pc," in arg:regs[atoms[0]]="metadata pointer"
        elif op=="ldr" and arg=="r0, [r4, #0xc]" and regs.get("r4")=="this":regs["r0"]="groups"
        elif op=="ldr" and arg.startswith("r3, [") and regs.get(arg[-3:-1])=="metadata pointer":regs["r3"]="lookup metadata"
        elif op=="add" and arg in ("r5, pc, r5","r6, pc, r6","r7, pc, r7") and regs.get(atoms[0])=="metadata pointer":regs[atoms[0]]="initialized"
        elif op in ("mov","movw","moveq","movweq"):
            if not op.endswith("eq") or same:regs[atoms[0]]=value(atoms[1])
        elif op=="cmp":same=value(atoms[0])==value(atoms[1])
        elif op in ("bl","b") and arg==lookup:
            if regs.get("r0")!="groups" or regs.get("r3")!="lookup metadata":raise ValueError("unknown lookup")
            result=values.get(regs["r1"],0)
            if op=="b":return result
            regs["r0"]=result
        elif op in ("beq","bne","b"):
            if op=="b" or same==(op=="beq"):
                idx=by_pc[int(arg[1:],16)];continue
        elif op=="sub":regs[atoms[0]]=(value(atoms[1])-value(atoms[2]))&0xffffffff
        elif op=="clz":regs[atoms[0]]=32-value(atoms[1]).bit_length()
        elif op=="lsr":regs[atoms[0]]=value(atoms[1])>>value(atoms[2])
        else:raise ValueError(op)
        idx+=1
    raise ValueError("unresolved")


def extract(dump,native,names,extra,shared):
    classes,symbols=symbol_index(dump)
    starts=sorted(symbols)
    address={}
    for full in ["AbTestHelper."+n for n in [*names,*shared]]+list(extra):
        owner,_,method=full.rpartition(".")
        loc=classes.get(owner,{}).get("methods",{}).get(method,[])
        if len(set(loc))==1:address[full]=loc[0]
    targets={address["AbTestHelper."+n] for n in names if "AbTestHelper."+n in address}
    refs={a:[] for a in targets}
    elf=ELFFile(io.BytesIO(native))
    arm=elf["e_machine"]=="EM_ARM"
    if not arm and elf["e_machine"]!="EM_AARCH64":raise ValueError("unsupported architecture")
    decoder=Cs(CS_ARCH_ARM,CS_MODE_ARM) if arm else Cs(CS_ARCH_ARM64,CS_MODE_LITTLE_ENDIAN)
    segments=[]
    for seg in elf.iter_segments():
        if seg["p_type"]!="PT_LOAD" or not seg["p_flags"]&1:continue
        base,off,size=seg["p_vaddr"],seg["p_offset"],seg["p_filesz"]
        segments.append((base,off,size))
        if not targets:continue
        for i,(w,) in enumerate(struct.iter_unpack("<I",memoryview(native)[off:off+size//4*4])):
            pc=base+i*4
            if arm:
                if w>>24 not in (0xea,0xeb):continue
                imm=w&0xffffff
                dst=pc+8+4*(imm if imm<0x800000 else imm-0x1000000)
            else:
                if w&0x7c000000!=0x14000000:continue
                imm=w&0x3ffffff
                dst=pc+4*(imm if imm<0x2000000 else imm-0x4000000)
            if dst in targets and pc>=starts[0]:
                owner=starts[bisect.bisect_right(starts,pc)-1]
                if owner!=dst:refs[dst].append(dict(pc=hex(pc),owner_rva=hex(owner),names=symbols[owner]))
    def body(a):
        if arm and a%4:return [],None
        for base,off,size in segments:
            if base<=a<base+size:
                index=bisect.bisect_right(starts,a)
                end=min(base+size,a+32768,starts[index] if index<len(starts) else a+32768)
                data=native[off+a-base:off+end-base]
                rows=[]
                for ins in decoder.disasm(data,a):
                    arg=ins.op_str
                    if ins.mnemonic in ("bl","b") and arg.startswith("#0x"):
                        dest=int(arg[1:],16)
                        if dest in symbols:arg=symbols[dest][0]
                    rows.append((ins.address,ins.mnemonic,arg))
                return rows,hashlib.sha256(data).hexdigest()
        return [],None
    fields={int(v):name for name,v in re.findall(r"const int (\w+) = (\d+);"," ".join(classes["AbTestHelper"]["fields"]))}
    result={};checks={}
    lookup=None
    if arm:
        wrapper,_=body(classes["AbTestHelper"]["methods"]["get_Item"][0])
        lookup=next((arg for _,op,arg in wrapper if op=="b" and arg.startswith("#0x")),None)
    for full,a in address.items():
        code,digest=body(a)
        item=dict(rva=hex(a),body_sha256=digest,callers=refs.get(a,[]),instructions=code)
        if full.startswith("AbTestHelper."):
            evaluate=(lambda v:answer_arm(code,v,lookup)) if arm else (lambda v:answer(code,v))
            seen=set()
            class Inputs(dict):
                def get(self,k,default):
                    seen.add(k)
                    return super().get(k,default)
            try:
                initial=evaluate(Inputs())
                if not seen and isinstance(initial,int):
                    checks[full.split(".",1)[1]]=dict(keys=[],outputs=[initial],rva=hex(a))
                while 0<len(seen)<=2:
                    ids=sorted(seen)
                    results=[evaluate(Inputs(zip(ids,p))) for p in itertools.product(range(9),repeat=len(ids))]
                    if set(ids)==seen:
                        checks[full.split(".",1)[1]]=dict(keys=ids,outputs=results,rva=hex(a))
                        item["single_slot_examples"]={str(n):[evaluate({n:v}) for v in range(6)] for n in ids}
                        break
            except (ValueError,KeyError,IndexError,TypeError):pass
            item["definitions"]={str(n):fields.get(n) for n in sorted(seen)}
        if full.startswith("AbTestHelper.") and full.split(".",1)[1] in shared and full not in extra:continue
        result[full]=item
    for name in names:
        k="AbTestHelper."+name
        if k not in result:continue
        for ref in result[k]["callers"]:
            a=int(ref["owner_rva"],16)
            code,_=body(a);pc=int(ref["pc"],16)
            ref["near_call"]=[row for row in code if pc-12<=row[0]<=pc+32]
    return result,checks


def side(path,names,extra,shared):
    if not names and not extra and not shared:return {}
    meta=read(path);arm=next((k for k in meta["splits"] if "arm64" in k or "armeabi" in k),None)
    if arm is None:return dict(status="该架构的分支尚待核对")
    spec=meta["splits"][arm];member=next((n for n in spec["entries"] if n.endswith("/libil2cpp.so")),"")
    if member not in spec["entries"]:return dict(status="原生玩法库尚待定位")
    folder=path.parent/"mechanism-inputs"
    binary_hash=spec["entries"][member][1];metadata_hash=meta["splits"]["base"]["entries"][META][1]
    with tempfile.TemporaryDirectory(prefix="rm-ab-") as tmp:
        dump=folder/"symbols/dump.cs"
        if dump.is_file() and file_hash(folder/"libil2cpp.so")==binary_hash and file_hash(folder/"global-metadata.dat")==metadata_hash:
            native=(folder/"libil2cpp.so").read_bytes()
        else:
            if not DUMPER.is_file():return dict(status="方法索引工具不可用")
            with zipfile.ZipFile(io.BytesIO(split_bytes(meta,arm))) as z:native=z.read(member)
            with zipfile.ZipFile(io.BytesIO(split_bytes(meta,"base"))) as z:raw=z.read(META)
            if hashlib.sha256(native).hexdigest()!=binary_hash or hashlib.sha256(raw).hexdigest()!=metadata_hash:raise ValueError(path)
            out=Path(tmp);(out/"libil2cpp.so").write_bytes(native);(out/"global-metadata.dat").write_bytes(raw)
            try:subprocess.run([str(DUMPER),str(out/"libil2cpp.so"),str(out/"global-metadata.dat"),tmp],input=b"\n",capture_output=True,timeout=210,cwd=tmp)
            except subprocess.TimeoutExpired:return dict(status="本次方法索引超时")
            dump=out/"dump.cs"
            if not dump.is_file():return dict(status="缺少可对齐的方法索引")
        methods,checks=extract(dump,native,names,extra,shared)
        return dict(status="ok",abi=arm,binary_sha256=binary_hash,metadata_sha256=metadata_hash,symbols_sha256=file_hash(dump),
                    methods=methods,checks=checks)


def compare(left,right,previous,current,review):
    added=sorted(set(current)-set(previous));removed=sorted(set(previous)-set(current))
    shared=sorted(set(previous)&set(current))
    extra=(review or {}).get("trace",{})
    key=dict(script=file_hash(Path(__file__)),left=left.parent.name,right=right.parent.name,added=added,removed=removed,extra=extra)
    dest=right.parent/("experiment-branches-from-"+left.parent.name+".json")
    if dest.exists():
        saved=read(dest)
        if saved.get("key")==key and all(s.get("status","ok")=="ok" for s in (saved["previous"],saved["current"])):return saved,dest
    before=side(left,removed,extra.get("previous",[]),shared)
    after=side(right,added,extra.get("current",[]),shared)
    identical=bool(before.get("binary_sha256")) and all(before.get(k)==after.get(k) for k in ("binary_sha256","metadata_sha256"))
    same=[];changed=[];unresolved=[];examples={}
    for n in shared:
        a=before.get("checks",{}).get(n);b=after.get("checks",{}).get(n)
        if identical:same.append(n)
        elif not a or not b:unresolved.append(n)
        elif (a["keys"],a["outputs"])==(b["keys"],b["outputs"]):same.append(n)
        else:
            changed.append(n)
            examples[n]=[]
            keys=sorted(set(a["keys"])|set(b["keys"]))
            def lookup(table,inputs):
                pos=0
                for k in table["keys"]:pos=pos*9+inputs.get(k,0)
                return table["outputs"][pos]
            for k in keys:
                for v in range(1,9):
                    x=lookup(a,{k:v});y=lookup(b,{k:v})
                    if x!=y:examples[n].append(dict(key=k,value=v,old=x,new=y))
    saved=dict(key=key,previous=before,current=after,shared=dict(identical=identical,same=same,changed=changed,examples=examples,unresolved=unresolved),
               scope="包内方法索引、分支与调用。checks 按 keys 顺序穷举每键的整数 0 至 8，右侧键变化最快，其他键按 0；同一组输入比较返回值。未覆盖的方法单列。单键示例另列 0 至 5。")
    write_json(dest,saved)
    return saved,dest
