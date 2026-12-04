"""Rebuild the 2026-09-03 to 2026-12-03 Royal Match Android comparison from local originals."""
import argparse
import io
import json
import struct
import zipfile
from pathlib import Path

import UnityPy

from version_reports import ROOT, BUNDLE, REPORT_ZIP, digest, file_hash, manifests, read
from levels_38911 import decode_level

START, END = "2026-09-03", "2026-12-03"
CATALOGS = ("feature_bundle_config", "gameplay_bundle_config", "singleplayer_bundle_config")


def base_moves(raw, field_index):
    table = struct.unpack_from("<I", raw)[0]
    vtable = table - struct.unpack_from("<i", raw, table)[0]
    entry = 4 + field_index * 2
    if entry >= struct.unpack_from("<H", raw, vtable)[0]:
        return 0
    offset = struct.unpack_from("<H", raw, vtable + entry)[0]
    return struct.unpack_from("<i", raw, table + offset)[0] if offset else 0


def parse_bundle(data, schema, field_index):
    unity = UnityPy.Environment()
    unity.load_file(data, name="datapack.unity3d")
    levels, defaults = {}, {}
    for obj in unity.objects:
        if obj.type.name != "TextAsset" or obj.assets_file.name != "resources.assets":
            continue
        name = obj.peek_name() or ""
        numeric = name.isascii() and name.isdigit() and not name.startswith("0")
        if not numeric and not ("default_config" in name.lower() or name.lower().endswith("defaultconfig")):
            continue
        raw = obj.read().m_Script.encode("utf8","surrogateescape")
        if numeric:
            if name in levels:
                raise ValueError(f"duplicate level {name}")
            move = base_moves(raw,field_index)
            levels[name] = dict(id=obj.path_id, sha256=digest(raw), moves=move)
            if name in {"8","39","1110","1137","14810"}:
                full = decode_level(raw,schema)
                assert full["Move"] == move
                levels[name]["goals"] = full["Goals"]
                levels[name]["grid_hash"] = digest(json.dumps(full["Grid"],sort_keys=True).encode())
        else:
            if name in defaults:
                raise ValueError(f"duplicate config {name}")
            defaults[name] = dict(id=obj.path_id, sha256=digest(raw))
            try:
                cfg = json.loads(raw)
            except (ValueError, UnicodeError):
                continue
            if isinstance(cfg,dict):
                defaults[name]["fields"] = {k:digest(json.dumps(v,sort_keys=True).encode()) for k,v in cfg.items()}
    if not levels:
        raise ValueError("no numbered levels")
    return dict(levels=levels, defaults=defaults)


def load_sample(path, cache, schema, field_index):
    meta = read(path)
    folder = Path(meta["archive"])
    assert all(file_hash(folder/n)==h for n,h in meta["sources"].items())
    split = meta["splits"]["UnityDataAssetPack"]
    member = split["member"]
    if (folder/member).is_file():
        content = (folder/member).read_bytes()
    else:
        [outer] = meta["sources"]
        with zipfile.ZipFile(folder/outer) as z:
            content = z.read(member)
    assert digest(content) == split["sha256"]
    groups = {}
    with zipfile.ZipFile(io.BytesIO(content)) as z:
        bundle_hash = split["entries"][BUNDLE][1]
        raw = z.read(BUNDLE)
        assert digest(raw)==bundle_hash
        if bundle_hash not in cache:
            cache[bundle_hash] = parse_bundle(raw,schema,field_index)
        for catalog in CATALOGS:
            entry = "assets/android/"+catalog+".json"
            raw = z.read(entry)
            assert digest(raw)==split["entries"][entry][1]
            for group in json.loads(raw)["groups"]:
                groups[catalog+"/"+group["groupName"]] = sorted(x["n"] for x in group["singleBundleConfigs"])
    return dict(inventory=path.relative_to(ROOT).as_posix(),inventory_sha256=file_hash(path),
                name=meta["version_name"],abi=sorted(n for n in meta["splits"] if n.startswith("config.")),
                bundle=bundle_hash,groups=groups)


def compare(a,b,cache):
    left,right=cache[a["bundle"]],cache[b["bundle"]]
    l,r=left["levels"],right["levels"]
    changed={}
    for n in sorted(l.keys() & r.keys(),key=int):
        if l[n]["sha256"]!=r[n]["sha256"]:
            changed[n] = [l[n]["moves"],r[n]["moves"]]
    x,y=left["defaults"],right["defaults"]
    cfg={}
    for k in sorted(x.keys() & y.keys()):
        if x[k]["sha256"]!=y[k]["sha256"]:
            old,new=x[k].get("fields",{}),y[k].get("fields",{})
            cfg[k]=sorted(f for f in old.keys()|new.keys() if old.get(f)!=new.get(f))
    g,h=a["groups"],b["groups"]
    return dict(old=a["name"],new=b["name"],common=len(l.keys()&r.keys()),added=sorted(r.keys()-l.keys(),key=int),
                removed=sorted(l.keys()-r.keys(),key=int),changed=changed,more=sum(new>old for old,new in changed.values()),
                less=sum(new<old for old,new in changed.values()),configs_added=sorted(y.keys()-x.keys()),
                configs_removed=sorted(x.keys()-y.keys()),configs_changed=cfg,
                groups_added=sorted(h.keys()-g.keys()),groups_removed=sorted(g.keys()-h.keys()),
                groups_changed=sorted(k for k in g.keys()&h.keys() if g[k]!=h[k]))


def build():
    dates=read(ROOT/"Incoming/version-dates.json")
    with zipfile.ZipFile(REPORT_ZIP) as z:
        raw=z.read("gameplay/flatbuffer-schema.json")
    fields=json.loads(raw)
    schema={k:{int(i):(f["field"],f["value"],f["vector"]) for i,f in v.items()} for k,v in fields.items()}
    [index]=[i for i,f in schema["FTiledLevel"].items() if f==("Move","Int32",False)]
    cache,samples={},[]
    for path in sorted(manifests(ROOT),key=lambda p:int(p.parents[3].name)):
        meta=read(path)
        v=meta["version_code"]
        if meta["package"]!="com.dreamgames.royalmatch" or not START<=dates.get(v,{}).get("date","")<=END:
            continue
        sample=load_sample(path,cache,schema,index)
        sample["date"]=dates[v]["date"]
        samples.append(sample)
    assert len({s["name"] for s in samples})==len(samples)>=2
    pairs=[compare(a,b,cache) for a,b in zip(samples,samples[1:])]
    return dict(period=[START,END],script_sha256=file_hash(Path(__file__)),unitypy=UnityPy.__version__,
                schema_sha256=digest(raw),samples=samples,distinct_bundles=cache,pairs=pairs)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",required=True,type=Path)
    dest=parser.parse_args().out
    result=build()
    with dest.open("x",encoding="utf8",newline="\n") as file:
        json.dump(result,file,ensure_ascii=False,sort_keys=True,separators=(",",":"))
        file.write("\n")
