"""Build the offline Royal Match asset explorer from the ongoing ledger and archived packages."""
import csv
import hashlib
import io
import json
import os
import re
import struct
import tempfile
import zipfile
from pathlib import Path
from urllib.parse import quote

from difference_ledger import HEADERS, PROJECT, ROOT, TABLE
from packages import manifests, read, write_json
from resource_evidence import snapshot, delivery_changes
from package_modules import split_bytes
from product_mechanics import for_report
from experiment_branches import compare as compare_experiment_branches

PAGE=PROJECT/"可视化/Royal Match版本观察.html"
TEMPLATE=Path(__file__).with_name("version_view.html")
LG=ROOT.parents[1]
HISTORY=PROJECT/"近三个月版本差异-20260903至20261203.md"


def reviewed_notes():
    """Reuse reviewed interpretations only for the adjacent versions they describe."""
    if not HISTORY.is_file():
        return {}
    previous=""
    notes={}
    for line in HISTORY.read_text(encoding="utf8").splitlines():
        cells=[cell.strip() for cell in line.strip("|").split("|")]
        if len(cells)!=5:
            continue
        match=re.fullmatch(r"\d\d-\d\d · \*\*(\d+)\*\*",cells[0])
        if match:
            version=match[1]
            notes[previous+"/"+version]=cells[-1]
            previous=version
    return notes


def url(path):
    return quote(os.path.relpath(path,PAGE.parent).replace(os.sep,"/"),safe="/")


def changed_icons(inventory, names):
    """Keep the original PNG for both sides of each changed Android icon path."""
    if not names:
        return {}
    meta=read(inventory)
    entries=meta["splits"]["base"]["entries"]
    folder=inventory.parent/"android-icon-images"
    result={}
    missing={}
    for name in sorted(names & entries.keys()):
        if not name.startswith("res/") or not name.endswith(".png"):
            continue
        digest=entries[name][1]
        target=folder/(digest+".png")
        result[name]=url(target)
        if not target.exists() or hashlib.sha256(target.read_bytes()).hexdigest()!=digest:
            missing[name]=(target,digest)
    if missing:
        folder.mkdir(exist_ok=True)
        with zipfile.ZipFile(io.BytesIO(split_bytes(meta,"base"))) as archive:
            for name,(target,digest) in missing.items():
                raw=archive.read(name)
                if hashlib.sha256(raw).hexdigest()!=digest:
                    raise ValueError(name)
                target.write_bytes(raw)
    return result


def doc(value):
    value=value.strip()
    if value.startswith("[[") and value.endswith("]]"):
        value=value[2:-2].split("|",1)[0]
    if not value or "://" in value or value.startswith(("//","\\\\")):return None
    for base in (LG,PROJECT):
        path=(base/value).resolve()
        if not path.is_relative_to(LG):continue
        if not path.suffix:path=path.with_suffix(".md")
        if path.is_file():return url(path)
    return None


def experiment_methods(inventory, meta):
    """Index feature-query method names on the IL2CPP v31 AbTestHelper definition."""
    member="assets/bin/Data/Managed/Metadata/global-metadata.dat"
    spec=meta["splits"]["base"]["entries"].get(member)
    if not spec:return None
    output=inventory.parent/"experiment-queries-v1.json"
    if output.exists():
        cached=read(output)
        if cached["metadata_sha256"]==spec[1]:return cached
    with zipfile.ZipFile(io.BytesIO(split_bytes(meta,"base"))) as apk:
        raw=apk.read(member)
    if hashlib.sha256(raw).hexdigest()!=spec[1]:raise ValueError(member)
    if len(raw)<256 or struct.unpack_from("<II",raw)!=(0xFAB11BAF,31):return None
    header=struct.unpack_from("<64I",raw)
    strings,string_bytes=header[6:8]
    methods,method_bytes=header[12:14]
    types,type_bytes=header[40:42]
    if type_bytes%88 or method_bytes%36 or max(strings+string_bytes,methods+method_bytes,types+type_bytes)>len(raw):return None
    def name(index):
        if index>=string_bytes:return None
        end=raw.find(b"\0",strings+index,strings+string_bytes)
        return raw[strings+index:end].decode("utf8","replace") if end>=0 else None
    for index,offset in enumerate(range(types,types+type_bytes,88)):
        row=struct.unpack_from("<16i8H2I",raw,offset)
        if name(row[0])!="AbTestHelper" or name(row[1])!="Royal.Player.Context.Data.Persistent":continue
        start,count=row[9],row[16]
        if start<0 or start+count>method_bytes//36:return None
        queries={}
        for pos in range(start,start+count):
            label=name(struct.unpack_from("<I",raw,methods+36*pos)[0])
            if label and re.match(r"^(Is|Get|Should|Can|Has)[A-Z]",label):
                queries.setdefault(label,[]).append(pos)
        result=dict(metadata_sha256=spec[1],member=member,version=meta["version_name"],type_index=index,
                    type="Royal.Player.Context.Data.Persistent.AbTestHelper",queries=queries,
                    scope="按该类型中以 Is、Get、Should、Can、Has 开头的方法名统计；不代表独立实验数、线上开放或账号分配。")
        write_json(output,result)
        return result
    return None


def build():
    with TABLE.open(encoding="utf-8-sig",newline="") as f:
        reader=csv.DictReader(f)
        if reader.fieldnames!=HEADERS:raise ValueError("基础表列名变化")
        rows=list(reader)
    dates={r["新版"]:r["新版渠道日期"] for r in rows if r["新版"]}
    icons={}
    for row in rows:
        if row["模块"]=="桌面及通知图标":
            for version in (row["旧版"],row["新版"]):
                icons.setdefault(version,set()).add(row["对象"])
    samples=[]
    lookup={}
    inventories={}
    for path in sorted(manifests(ROOT),key=lambda x:(int(x.parents[3].name),x.parent.name)):
        v=path.parents[3].name
        if v not in dates:continue
        meta=read(path)
        data,evidence=snapshot(path);track=dict(v=v,date=dates[v],name=meta["version_name"],sample=path.parent.name,
            path=url(path),evidence=url(evidence),status=data["code_status"],images=[],bundles=data["bundles"])
        track["abi"]=", ".join(sorted({n.split("/")[1] for split in meta["splits"].values() for n in split["entries"] if re.fullmatch(r"lib/[^/]+/libil2cpp\.so",n)}))
        track["package"]=meta["package"]
        experiments=experiment_methods(path,meta)
        if experiments is not None:
            track["experiments"]=dict(names=sorted(experiments["queries"]),proof=url(path.parent/"experiment-queries-v1.json"))
        for item in data["images"]:
            track["images"].append(dict(**item,img=url(evidence.parent/"resource-images"/item["file"])))
        track["icons"]=changed_icons(path,icons.get(v,set()))
        previous=next((x for x in reversed(samples) if x["v"]!=v),None)
        track["previous"]=previous["v"] if previous else None
        track["previousSample"]=previous["sample"] if previous else None
        if previous and previous.get("experiments") and track.get("experiments"):
            reviewfile=path.parent/"experiment-impact-review.json"
            review=read(reviewfile) if reviewfile.exists() else {}
            if (review.get("left"),review.get("right"))!=(previous["sample"],track["sample"]):review={}
            comparison,proof=compare_experiment_branches(inventories[previous["sample"]],path,
                previous["experiments"]["names"],track["experiments"]["names"],review)
            if comparison:
                tested={}
                for side,field,change in [("previous","removed","移除"),("current","added","新增")]:
                    data_side=comparison[side]
                    for query in comparison["key"][field]:
                        info=data_side.get("methods",{}).get("AbTestHelper."+query,{})
                        tested[query]=dict(change=change,definitions=info.get("definitions",{}),
                            examples=info.get("single_slot_examples",{}),callers=sorted({c["names"][0] for c in info.get("callers",[])})[:8])
                items=[]
                for item in review.get("items",[]):
                    side=comparison["current" if item["side"]=="新增" else "previous"]
                    if all("AbTestHelper."+k in side.get("methods",{}) for k in item["names"]) and all(k in side["methods"] for k in item["refs"]):
                        items.append(item)
                track["experimentImpact"]=dict(items=items,queries=tested,proof=url(proof),shared=comparison["shared"],
                    review=url(reviewfile) if review else None)
                if review.get("pairedRows") and all(all(comparison[s].get("methods",{}).get(n,{}).get("instructions")
                        for n in review["trace"][s]) for s in ("previous","current")):
                    track["experimentImpact"]["pairedRows"]=review["pairedRows"]
                follow_path=path.parent/("experiment-followup-from-"+previous["sample"]+".json")
                if follow_path.is_file():
                    follow=read(follow_path)
                    matched=(follow["left"],follow["right"])==(previous["sample"],track["sample"]) and all(
                        follow[s]["binary"]==comparison[s].get("binary_sha256") and
                        follow[s]["metadata"]==comparison[s].get("metadata_sha256") for s in ("previous","current"))
                    if matched:
                        summary=track["experimentImpact"]
                        covered={row["name"] for row in follow["items"]}
                        if not covered.issubset(set(previous["experiments"]["names"]) & set(track["experiments"]["names"])):
                            raise ValueError("补核记录与版本方法索引不一致")
                        summary["followup"]=dict(total=follow["total"],proof=url(follow_path),
                            rows=[{k:v for k,v in row.items() if k!="runs"} for row in follow["items"]])
                        summary["shared"]={**comparison["shared"],"unresolved":[
                            n for n in comparison["shared"]["unresolved"] if n not in covered]}
        inventories[track["sample"]]=path
        groups={r["对象"].split("/")[1] for r in rows if r["旧版"]==track["previous"] and r["新版"]==v
                and r["模块"] in ("玩法与活动资源","商业化入口") and "/" in r["对象"]}
        track["mechanics"],mechanism_path=for_report(path,groups)
        track["mechanismEvidence"]=url(mechanism_path) if mechanism_path else None
        paired=path.parent/"period-business-comparison.json"
        if paired.is_file():
            checked=read(paired)
            if checked["current_sample"]==track["sample"] and checked["previous_sample"]==(previous["sample"] if previous else None):
                track["businessComparison"]=dict(summary=checked["summary"],focus=checked.get("focus",[]),
                                                 extra=checked.get("extra",{}),proof=url(paired))
            else:
                for card in track["mechanics"].values():
                    card["headline"]=""
                    card["findings"]=[]
        before=lookup[previous["sample"]] if previous else None
        track["changes"]=delivery_changes(before,data) if before else []
        track["catalogCount"]=len(data["catalogs"])
        track["packedKeys"]=sum(bool(x["packed"]) for x in data["catalogs"].values())
        track["bundleChanges"]={}
        if before:
            for k in sorted(before["bundles"].keys()|data["bundles"].keys()):
                l=before["bundles"].get(k);r=data["bundles"].get(k)
                if l!=r:track["bundleChanges"][k]="新增" if not l else "移除" if not r else "修改"
        lookup[track["sample"]]=data;samples.append(track)
    links={s:doc(s) for row in rows for k in ("专题文档","证据路径") if (s:=row[k])}
    briefs=PROJECT/"可视化/版本简报.json"
    payload=dict(samples=samples,rows=[[r[k] for k in HEADERS] for r in rows],links=links,table=url(TABLE),briefs=read(briefs) if briefs.exists() else {},
                 reviewed=reviewed_notes(),history=url(HISTORY) if HISTORY.exists() else None,
                 dateSources=read(ROOT/"Incoming/version-dates.json"))
    packed=json.dumps(payload,ensure_ascii=False,separators=(",",":")).replace("<","\\u003c").replace(">","\\u003e").replace("&","\\u0026")
    template=TEMPLATE.read_text(encoding="utf8")
    template=template.replace("@@COMPARISON@@",TEMPLATE.with_name("version_comparison.html").read_text(encoding="utf8"))
    if template.count("@@MATERIAL@@")!=1:raise ValueError(TEMPLATE)
    output=template.replace("@@MATERIAL@@",packed).encode("utf8")
    PAGE.parent.mkdir(parents=True,exist_ok=True)
    if PAGE.exists() and PAGE.read_bytes()==output:return
    with tempfile.NamedTemporaryFile(dir=PAGE.parent,delete=False) as out:out.write(output)
    try:os.replace(out.name,PAGE)
    finally:Path(out.name).unlink(missing_ok=True)


if __name__=="__main__":
    build()
