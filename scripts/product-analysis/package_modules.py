"""Compare Android package members and product modules, keeping static and observed evidence separate."""
import argparse
import collections
import hashlib
import io
import json
import re
import struct
import zipfile
from pathlib import Path

import UnityPy
from PIL import Image
from packages import ASSETS, file_hash, read, write_json

ROOT = ASSETS / "RoyalMatch"


def sha(data):
    return hashlib.sha256(data).hexdigest()


def split_bytes(meta, split):
    spec = meta["splits"][split]
    folder = Path(meta["archive"])
    p = folder / spec["member"]
    if p.is_file():
        raw = p.read_bytes()
    else:
        [outer] = meta["sources"]
        with zipfile.ZipFile(folder / outer) as z:
            raw = z.read(spec["member"])
    if sha(raw)!=spec["sha256"]:
        raise ValueError(p)
    return raw


def area(raw):
    name_len = struct.unpack_from("<I",raw,28)[0]
    name = raw[32:32+name_len]
    if not re.fullmatch(rb"Area[0-9]+AreaConfig",name):
        return
    pos = (32+name_len+3)&~3
    number,size = struct.unpack_from("<ii",raw,pos)
    title = raw[pos+8:pos+8+size].decode()
    pos = (pos+8+size+3)&~3
    count = struct.unpack_from("<i",raw,pos)[0]
    pos+=4
    tasks=[]
    for i in range(count):
        task,cost,parent,extra=struct.unpack_from("<4i",raw,pos)
        if task!=i+1 or extra<0 or extra>count or cost<0:
            raise ValueError((name,i,pos))
        deps=list(struct.unpack_from(f"<{extra}i",raw,pos+16))
        tasks.append([task,cost,parent,deps])
        pos+=36+4*extra
    return number,dict(title=title,tasks=tasks,stars=sum(row[1] for row in tasks))


def main_data(raw):
    from quarter_versions_20261203 import base_moves
    env=UnityPy.Environment()
    env.load_file(raw,name="datapack.unity3d")
    areas,configs,offers={}, {}, {}
    text_assets, objects={}, collections.defaultdict(list)
    for obj in env.objects:
        block=obj.get_raw_data()
        objects[obj.type.name].append(sha(block))
        if obj.assets_file.name!="resources.assets":
            continue
        if obj.type.name=="MonoBehaviour":
            if len(block)<40 or block[32:36]!=b"Area":
                continue
            item=area(block)
            if item:
                num,value=item
                if str(num) in areas:raise ValueError(num)
                areas[str(num)]=dict(**value,object_id=obj.path_id)
        elif obj.type.name=="TextAsset":
            name=obj.peek_name() or ""
            payload=obj.read().m_Script.encode("utf8","surrogateescape")
            record=text_assets.setdefault(name,dict(objects=[]))
            record["objects"].append([obj.path_id,sha(payload)])
            if name.isascii() and name.isdecimal() and not name.startswith("0"):
                if len(record["objects"])!=1:raise ValueError(f"duplicate numbered level {name}")
                record["moves"]=base_moves(payload,1)
                continue
            if not payload.lstrip().startswith((b"{",b"[")):continue
            try: data=json.loads(payload)
            except (ValueError,UnicodeError):continue
            if name in configs:raise ValueError("duplicate JSON: "+name)
            configs[name]=dict(id=obj.path_id,sha256=sha(payload))
            if isinstance(data,dict):
                configs[name]["fields"]={k:sha(json.dumps(v,sort_keys=True).encode()) for k,v in data.items()}
                if name=="weekly_mission_default_config":configs[name]["scr"]=data.get("scr")
                if name.startswith("segmentedladder_offer"):
                    steps=data["steps"]
                    offers[name]=dict(steps=len(steps),paid=[[x["s"],x["p"]] for x in steps if x["p"]])
    types={name:dict(count=len(hashes),sha256=sha("".join(sorted(hashes)).encode()))
           for name,hashes in objects.items()}
    return dict(areas=areas,configs=configs,offers=offers,text_assets=text_assets,object_types=types)


def dex_classes(raw):
    strings,types,classes=(struct.unpack_from("<II",raw,pos) for pos in (56,64,96))
    names=set()
    for i in range(classes[0]):
        typ=struct.unpack_from("<I",raw,classes[1]+32*i)[0]
        string=struct.unpack_from("<I",raw,types[1]+4*typ)[0]
        pos=struct.unpack_from("<I",raw,strings[1]+4*string)[0]
        while raw[pos]&128:pos+=1
        pos+=1
        names.add(raw[pos:raw.index(b"\0",pos)].decode("utf8","backslashreplace"))
    return names


def sample(path,cache):
    meta=read(path)
    catalogs,images,classes={}, {}, set()
    billing=None
    for split in ("base","UnityDataAssetPack"):
        spec=meta["splits"][split]
        with zipfile.ZipFile(io.BytesIO(split_bytes(meta,split))) as z:
            names=set(z.namelist())
            if split=="base":
                for name in names:
                    if re.fullmatch(r"classes\d*\.dex",name):
                        classes.update(dex_classes(z.read(name)))
                    elif re.search(r"/(app_icon|app_icon_round|ic_launcher_foreground|large_notification_icon)\.png$",name):
                        with Image.open(io.BytesIO(z.read(name))) as image:
                            rgba=image.convert("RGBA")
                            images[name]=dict(size=rgba.size,pixels=sha(rgba.tobytes()))
                if "billing.properties" in names:
                    billing=z.read("billing.properties").decode().strip()
            else:
                for entry in sorted(n for n in names if n.startswith("assets/android/") and n.endswith("_bundle_config.json")):
                    for group in json.loads(z.read(entry))["groups"]:
                        for item in group["singleBundleConfigs"]:
                            key="/".join((Path(entry).stem,group["groupName"],item["n"]))
                            if key in catalogs:raise ValueError(key)
                            catalogs[key]=dict(packed="assets/android/"+item["n"] in names,values=item)
                entry="assets/bin/Data/datapack.unity3d"
                key=spec["entries"][entry][1]
                if key not in cache:
                    raw=z.read(entry)
                    if sha(raw)!=key:raise ValueError(entry)
                    cache[key]=main_data(raw)
    return dict(version=meta["version_name"],inventory=path.relative_to(ROOT).as_posix(),bundle=key,
                billing=billing,catalogs=catalogs,images=images,classes=classes)


def tag(path):
    if path=="AndroidManifest.xml":return "Android 声明"
    if path=="billing.properties" or "billingclient" in path:return "Google Play 支付组件"
    if path.endswith(".dex"):return "Android 程序"
    if path.endswith(".so") or path.endswith("global-metadata.dat"):return "原生程序及元数据"
    if path.startswith("META-INF/") or path.endswith("unity_app_guid"):return "签名及构建标识"
    if path.startswith("assets/dexopt/"):return "Android 启动优化"
    if path=="resources.arsc":return "Android 资源索引"
    if path.startswith("res/"):return "Android 界面资源"
    if path.endswith("_bundle_config.json"):return "资源目录"
    if path.endswith(".unity3d") or path.endswith(".resource"):return "Unity 内容容器或侧车"
    if path.startswith("assets/android/"):return "游戏资源文件"
    return "其他包内文件"


def changes(a,b):
    return dict(added=sorted(b.keys()-a.keys()),removed=sorted(a.keys()-b.keys()),
                changed=sorted(k for k in a.keys()&b.keys() if a[k]!=b[k]))


def compare(paths):
    cache,samples={},[]
    for p in paths:samples.append(sample(p,cache))
    pairs=[]
    for a,b,p,q in zip(samples,samples[1:],paths,paths[1:]):
        old,new=read(p),read(q)
        splits,other={},{}
        for name in sorted(old["splits"].keys()|new["splits"].keys()):
            if name not in old["splits"] or name not in new["splits"]:
                side=old if name in old["splits"] else new
                other[name]=dict(sample=side["version_name"],members=sorted(side["splits"][name]["entries"]))
                continue
            l,r=old["splits"][name]["entries"],new["splits"][name]["entries"]
            delta=changes(l,r)
            splits[name]=[dict(path=k,category=tag(k),action=act,old=l.get(k),new=r.get(k))
                          for act,keys in delta.items() for k in keys]
        left,right=cache[a["bundle"]],cache[b["bundle"]]
        z={k:v["sha256"] for k,v in left["configs"].items()}
        zz={k:v["sha256"] for k,v in right["configs"].items()}
        ac={k:(v["title"],v["tasks"]) for k,v in left["areas"].items()}
        bc={k:(v["title"],v["tasks"]) for k,v in right["areas"].items()}
        pairs.append(dict(old=a["version"],new=b["version"],members=splits,unmatched_abi=other,areas=changes(ac,bc),
                          json_configs=changes(z,zz),catalog_delta=changes(a["catalogs"],b["catalogs"]),
                          icons=changes(a["images"],b["images"]),classes_added=sorted(b["classes"]-a["classes"]),
                          classes_removed=sorted(a["classes"]-b["classes"])))
    for s in samples:s["class_count"]=len(s.pop("classes"))
    return dict(script_sha256=file_hash(Path(__file__)),unitypy=UnityPy.__version__,samples=samples,contents=cache,pairs=pairs)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--versions",type=int,nargs="+",required=True)
    parser.add_argument("--out",type=Path,required=True)
    args=parser.parse_args()
    paths=[]
    for v in args.versions:
        [p]=(ROOT/str(v)/"01-Decoded/package-index").glob("*/inventory.json");paths.append(p)
    write_json(args.out,compare(paths))
