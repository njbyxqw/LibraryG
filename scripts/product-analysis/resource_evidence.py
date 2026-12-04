"""Join local asset delivery catalogs, IL2CPP string literals and package member evidence."""
import hashlib
import io
import json
import re
import struct
import zipfile
from collections import Counter
from pathlib import Path

import UnityPy
from PIL import Image
from package_modules import ROOT, read, split_bytes
from packages import file_hash, write_json


def literals(raw):
    magic,version,start,size,base,length=struct.unpack_from("<6I",raw)
    if magic!=0xFAB11BAF or start+size>len(raw) or base+length>len(raw) or size%8:
        raise ValueError("IL2CPP 字符串表格式待核")
    values=set()
    for count,off in struct.iter_unpack("<II",raw[start:start+size]):
        if off+count>length:raise ValueError("IL2CPP 字符串偏移超界")
        if count>160:continue
        key=raw[base+off:base+off+count].decode("utf8","replace")
        if re.fullmatch(r"[a-z][a-z0-9_{}]*",key):values.add(key)
    return values


def format_match(key, patterns):
    for template,regex in patterns:
        if regex.fullmatch(key):return template
    return None


def choose(objects, bundle):
    sprites=sorted((o for o in objects if o.type.name=="Sprite"),key=lambda o:o.peek_name() or "")
    if bundle.startswith("episodes_"):
        return [o for o in sprites if re.fullmatch(r"area_\d+_(empty|full)",o.peek_name() or "")]
    if bundle.startswith("extra"):
        return [o for o in sprites if re.search(r"_task_(1|5)_icon$",o.peek_name() or "")]
    if bundle.startswith("weekly_mission_dialog"):
        names={"wm_chest3","wm_streak_info_chest","wm_chest2_open"}
        return [o for o in sprites if o.peek_name() in names]
    if bundle.startswith("area") and bundle.endswith(".ab"):
        return []  # the episode bundle contains the full scene preview
    if not sprites:return []
    def order(o):
        name=o.peek_name() or ""
        return (not any(t in name for t in ("icon_bg","main","middle_part","chest")),len(name),name)
    return sorted(sprites,key=order)[:1]


def snapshot(path):
    meta=read(path); dest=path.parent/"resource-evidence.json"; folder=path.parent/"resource-images"
    sig=file_hash(Path(__file__))
    if dest.is_file():
        prev=read(dest)
        if prev.get("script")==sig and all((folder/i["file"]).is_file() for i in prev["images"]):return prev,dest
    with zipfile.ZipFile(io.BytesIO(split_bytes(meta,"base"))) as app:
        k="assets/bin/Data/Managed/Metadata/global-metadata.dat"
        if k in app.namelist():
            raw=app.read(k)
            try:words=literals(raw);status="已核对字符串字面量表"
            except (ValueError,struct.error):words=set();status="元数据格式待核"
            metadata=hashlib.sha256(raw).hexdigest()
        else:words=set();metadata="";status="主包未找到该元数据文件"
    patterns=[]
    for s in sorted(words):
        if "{0}" in s and re.fullmatch(r"[a-z0-9_]+\{0\}[a-z0-9_]*",s):
            patterns.append((s,re.compile(re.escape(s).replace(r"\{0\}",r"[0-9]+"))))
    entries,images,bundles={},[],{}
    allpaths={k for spec in meta["splits"].values() for k in spec["entries"]}
    with zipfile.ZipFile(io.BytesIO(split_bytes(meta,"UnityDataAssetPack"))) as z:
        for entry in sorted(z.namelist()):
            if not entry.startswith("assets/android/") or not entry.endswith("_bundle_config.json"):continue
            for group in json.loads(z.read(entry))["groups"]:
                for config in group["singleBundleConfigs"]:
                    key=config["n"]
                    fullkey="/".join([Path(entry).stem,group["groupName"],key])
                    entries[fullkey]=dict(key=key,group=group["groupName"],catalog=entry,config=config,
                          packed="assets/android/"+key in allpaths,
                          literal=key if key in words else None,pattern=None if key in words else format_match(key,patterns))
        for member in sorted(z.namelist()):
            if not member.startswith("assets/android/") or member.endswith("/") or member.endswith(".json"):continue
            key=member.removeprefix("assets/android/")
            raw=z.read(member)
            if not raw.startswith(b"UnityFS"):continue
            env=UnityPy.Environment();env.load_file(raw,name=key)
            objs=list(env.objects)
            counts=dict(Counter(o.type.name for o in objs));digest=hashlib.sha256(raw).hexdigest()
            bundles[key]=dict(sha256=digest,types=counts,member=member)
            for obj in choose(objs,key):
                try:
                    img=obj.read().image.convert("RGBA")
                except (ValueError,KeyError,RuntimeError,AttributeError,NotImplementedError):
                    continue
                size=list(img.size);img.thumbnail((820,560),Image.Resampling.LANCZOS)
                folder.mkdir(parents=True,exist_ok=True)
                filename=digest[:16]+"_"+str(obj.path_id)+".webp";imagepath=folder/filename
                img.save(imagepath,"WEBP",quality=87,method=4)
                images.append(dict(name=obj.peek_name(),bundle=key,id=str(obj.path_id),size=size,file=filename,
                                   collection=obj.assets_file.name,webp_sha256=file_hash(imagepath)))
    groups={v["group"] for v in entries.values() if "_" in v["group"]}
    code_only={}
    registered={v["key"] for v in entries.values()}
    for key in sorted(words-registered):
        if not re.search(r"_(dialog|icon|prefab|gameplay|localization)(?:_v\d+)?$",key):continue
        group=next((g for g in sorted(groups,key=len,reverse=True) if key.startswith(g+"_")),None)
        if group and "assets/android/"+key not in allpaths:
            code_only[key]=dict(key=key,group=group,catalog=None,config=None,packed=False,
                                literal=key,pattern=None)
    result=dict(script=sig,version=meta["version_name"],inventory=path.relative_to(ROOT).as_posix(),metadata=metadata,
                code_status=status,catalogs=entries,bundles=bundles,images=images,code_only=code_only)
    write_json(dest,result)
    return result,dest


def delivery_changes(left,right):
    a,b=left["catalogs"],right["catalogs"]
    result=[]
    for k in sorted(a.keys()|b.keys()):
        x,y=a.get(k),b.get(k)
        if x==y:continue
        if y is None:
            if x["packed"]:continue
            label="移除目录登记"
        elif y["packed"]:
            if not x or x["packed"]:continue
            label="改为随包携带"
        elif x and x["packed"]:label="由随包转为包外候选"
        elif x is None:label="新增包外候选"
        else:label="包外资源登记变化"
        result.append(dict(k=k,old=x,new=y,label=label))
    previous_keys={v["key"] for v in a.values()}|set(left["code_only"])
    for k,y in right["code_only"].items():
        if k not in previous_keys:
            matches=sorted({item["key"] for item in b.values() if item["pattern"]==k})
            result.append(dict(k="IL2CPP/"+y["group"]+"/"+k,old=None,new=dict(**y,matches=matches),
                               label="代码模板关联" if matches else "仅代码命名线索"))
    return result
