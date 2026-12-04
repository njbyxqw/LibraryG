"""Publish dated Royal Match comparisons when the daily inbox has indexed a new build."""
import argparse
import hashlib
import io
import json
import os
import re
import tempfile
import zipfile
from pathlib import Path

import UnityPy

from baseline_38911 import REPORT_ZIP
from levels_38911 import canonical, decode_level
from packages import ASSETS, diff, file_hash, manifests, read, write_json

ROOT = ASSETS / "RoyalMatch"
PROJECT = ASSETS.parent / "02-PROJECTS/产品分析/Royal Match"
FIRST = 40700
BUNDLE = "assets/bin/Data/datapack.unity3d"


def digest(data):
    return hashlib.sha256(data).hexdigest()


def relative(target, start):
    return os.path.relpath(target, start).replace(os.sep, "/").replace(" ", "%20")


def write_text(path, content):
    if path.is_file() and path.read_text(encoding="utf8") == content:
        return
    with tempfile.NamedTemporaryFile("w", encoding="utf8", dir=path.parent, delete=False) as out:
        out.write(content)
    os.replace(out.name, path)


def sample(index, schema):
    meta = read(index)
    folder = Path(meta["archive"])
    for name, expected in meta["sources"].items():
        if file_hash(folder/name) != expected:
            raise ValueError(f"原件指纹不符 {name}")
    split = meta["splits"]["UnityDataAssetPack"]
    member = split["member"]
    if (folder/member).is_file():
        payload = (folder/member).read_bytes()
    else:
        [outer] = meta["sources"]
        with zipfile.ZipFile(folder/outer) as z:
            payload = z.read(member)
    if digest(payload) != split["sha256"]:
        raise ValueError("资源分包指纹不符")
    with zipfile.ZipFile(io.BytesIO(payload)) as z:
        bundle = z.read(BUNDLE)
        groups = {}
        for catalog in ("feature_bundle_config","gameplay_bundle_config","singleplayer_bundle_config"):
            entry = f"assets/android/{catalog}.json"
            if entry not in z.namelist():
                continue
            raw = z.read(entry)
            if digest(raw) != split["entries"][entry][1]:
                raise ValueError(entry)
            for group in json.loads(raw)["groups"]:
                key = catalog + "/" + group["groupName"]
                if key in groups:
                    raise ValueError(key)
                groups[key] = sorted(x["n"] for x in group["singleBundleConfigs"])
    if digest(bundle) != split["entries"][BUNDLE][1]:
        raise ValueError("Unity 容器指纹不符")
    env = UnityPy.Environment()
    env.load_file(bundle, name="datapack.unity3d")
    levels, defaults = {}, {}
    for obj in env.objects:
        if obj.type.name != "TextAsset" or obj.assets_file.name != "resources.assets":
            continue
        name = obj.peek_name() or ""
        numeric = re.fullmatch(r"[1-9][0-9]*", name)
        if not numeric and not name.lower().endswith("defaultconfig") and "default_config" not in name.lower():
            continue
        raw = obj.read().m_Script.encode("utf8","surrogateescape")
        bucket = levels if numeric else defaults
        if name in bucket:
            raise ValueError(f"重复业务名 {name}")
        row = dict(id=obj.path_id, sha256=digest(raw))
        bucket[name] = row
        if numeric:
            try:
                level = decode_level(raw, schema)
                row.update(moves=level["Move"], grid=digest(canonical(level["Grid"])), goals=level["Goals"])
            except (KeyError, ValueError, IndexError, UnicodeError) as err:
                row["unread_field"] = str(err)
    if not levels:
        raise ValueError("资源容器未发现普通数字关卡")
    return dict(version=meta["version_name"], code=meta["version_code"], inventory=str(index),
                bundle_sha256=digest(bundle), levels=levels, defaults=defaults, resource_groups=groups)


def ordered(keys):
    return sorted(keys, key=int)


def date_of(code, dates):
    return dates.get(str(code), {}).get("date", "日期待核")


def publish(old, new, force):
    dates_path = ROOT/"Incoming/version-dates.json"
    dates = read(dates_path) if dates_path.is_file() else {}
    a, b = read(old), read(new)
    v, w = a["version_code"], b["version_code"]
    report = PROJECT / f"版本差异-{v}至{w}.md"
    receipt = new.parent / "comparisons" / f"{v}-{old.parent.name}" / "product.json"
    key = dict(old=old.parent.name, new=new.parent.name, script=file_hash(Path(__file__)),
               old_date=date_of(v,dates), new_date=date_of(w,dates))
    if not force and report.exists() and receipt.exists() and read(receipt).get("key")==key:
        return
    with zipfile.ZipFile(REPORT_ZIP) as z:
        schema_bytes=z.read("gameplay/flatbuffer-schema.json")
    schema={k:{int(i):(x["field"],x["value"],x["vector"]) for i,x in items.items()}
            for k,items in json.loads(schema_bytes).items()}
    member_diff=diff(old,new)
    left,right=sample(old,schema),sample(new,schema)
    l,r=left["levels"],right["levels"]
    common=l.keys() & r.keys()
    changed=ordered(n for n in common if l[n]["sha256"]!=r[n]["sha256"])
    comparable=[n for n in changed if "moves" in l[n] and "moves" in r[n]]
    moves=[n for n in comparable if l[n]["moves"]!=r[n]["moves"]]
    more=sum(r[n]["moves"]>l[n]["moves"] for n in moves)
    grid=[n for n in comparable if l[n]["grid"]!=r[n]["grid"]]
    goals=[n for n in comparable if l[n]["goals"]!=r[n]["goals"]]
    added,removed=ordered(r.keys()-l.keys()),ordered(l.keys()-r.keys())
    ld,rd=left["defaults"],right["defaults"]
    defaults=dict(added=sorted(rd.keys()-ld.keys()), removed=sorted(ld.keys()-rd.keys()),
                  changed=sorted(n for n in ld.keys()&rd.keys() if ld[n]["sha256"]!=rd[n]["sha256"]))
    totals=read(member_diff)["totals"]
    ai=set(a["splits"]) & set(b["splits"])
    abi=", ".join(sorted(n[7:] for n in ai if n.startswith("config.") and n[7:] in ("arm64_v8a","armeabi_v7a","x86","x86_64")))
    rows=[f"# Royal Match Android {right['version']}（{key['new_date']}）版本差异","",
        f"比较对象为 Royal Match Android {left['version']}（{key['old_date']}）与 {right['version']}（{key['new_date']}），构建号分别为 {v} 和 {w}。两份样本共用的架构为 {abi}。日期取自版本平台记录。[版本与日期索引]("+relative(ROOT/"Windows版本索引.md",PROJECT)+")","",
        "## 普通主线关卡","",
        f"两版包内分别有 {len(l):,} 和 {len(r):,} 个普通数字编号。新增 {len(added):,} 个，移除 {len(removed):,} 个。共有 {len(common):,} 个同号关，其中 {len(common)-len(changed):,} 个载荷逐字节相同，{len(changed):,} 个有变化。","",
        f"在 {len(comparable):,} 个两边都能解码的变化关中，{len(moves):,} 个调整基础步数（增加 {more:,} 个、减少 {len(moves)-more:,} 个），{len(grid):,} 个改变初盘，{len(goals):,} 个改变目标。三类可重叠；其余字段变化保留在载荷指纹中。"]
    if added:
        rows.extend(["",f"新增编号最小为 {added[0]}，最大为 {added[-1]}。"])
    examples=list(dict.fromkeys(moves[:3]+grid[:1]+goals[:1]))[:5]
    if examples:
        rows+=["","| 普通关 | 旧版基础步数 | 新版基础步数 | 初盘 | 目标 |","|---:|---:|---:|---|---|"]
        for n in examples:
            rows.append(f"| {n} | {l[n]['moves']} | {r[n]['moves']} | {'改变' if n in grid else '相同'} | {'改变' if n in goals else '相同'} |")
    rows+=["","## 配置与资源","",
        f"共同分包的成员中，新增 {totals['added']} 个、移除 {totals['removed']} 个、内容改变 {totals['changed']} 个、相同 {totals['unchanged']:,} 个。",
        f"resources.assets 中按默认配置名称匹配到 {len(ld)}／{len(rd)} 份 TextAsset。新增 {len(defaults['added'])}，移除 {len(defaults['removed'])}，载荷变化 {len(defaults['changed'])}。"]
    for label, names in defaults.items():
        if names:
            rows.append({"added":"新增","removed":"移除","changed":"内容变化"}[label]+"的默认配置包括 "+ "、".join(names[:6])+"。")
    lg,rg=left["resource_groups"],right["resource_groups"]
    for label,items in [("新增",sorted(rg.keys()-lg.keys())),("移除",sorted(lg.keys()-rg.keys()))]:
        for name in items:
            group = rg[name] if label=="新增" else lg[name]
            rows+=["",f"{label}资源组 `{name}`，登记 {len(group)} 项，包括 "+"、".join(f"`{x}`" for x in group[:6])+"。"]
    assets=read(member_diff)["splits"]["UnityDataAssetPack"]
    for k,title in [("added","新增"),("removed","移除")]:
        names=[n.split("/")[-1] for n in assets[k] if n.startswith("assets/android/")]
        if names:
            rows+=["",title+"的随包资源包括 "+"、".join(f"`{n}`" for n in names[:12])+"。"]
    rows+=["","## 证据与复查","",
        "普通关按 resources.assets 内的正整数名称对齐；初盘核对完整 Grid，目标核对 Goals。每行对象 ID 仅在各自包内使用。账号实际选关、运营覆盖和过关率仍需同条件实测。",
        f"[两版逐关证据]({relative(receipt,PROJECT)}) · [文件差分]({relative(member_diff,PROJECT)}) · [生成脚本]({relative(Path(__file__),PROJECT)})",""]
    generated="\n".join(rows)
    marker="<!-- 专题补充 -->"
    if report.exists() and marker in report.read_text(encoding="utf8"):
        generated+="\n"+marker+report.read_text(encoding="utf8").split(marker,1)[1]
    write_json(receipt,dict(key=key,schema_sha256=digest(schema_bytes),unitypy=UnityPy.__version__,old=left,new=right,
                            added=added,removed=removed,changed=changed,moves=moves,grid=grid,goals=goals,defaults=defaults))
    write_text(report, generated)
    print(report)


def run(force=False):
    by_version={}
    for path in manifests(ROOT):
        meta=read(path)
        if meta["package"]=="com.dreamgames.royalmatch":
            by_version.setdefault(int(meta["version_code"]),[]).append((path,meta))
    for version in sorted(v for v in by_version if v>=FIRST):
        for path,meta in by_version[version]:
            abis={n for n in meta["splits"] if n in {"config.arm64_v8a","config.armeabi_v7a","config.x86","config.x86_64"}}
            candidates=[(v,p) for v,items in by_version.items() if v<version for p,m in items if abis.intersection(m["splits"])]
            if not candidates:
                raise ValueError(f"{version} 未找到同架构前版")
            recent=max(v for v,_ in candidates)
            previous=[p for v,p in candidates if v==recent]
            if len(previous)!=1 or len(by_version[version])!=1:
                raise ValueError(f"{recent} → {version} 有多个样本，需核对变体")
            publish(previous[0],path,force)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--force",action="store_true")
    run(parser.parse_args().force)
