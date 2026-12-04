"""Maintain one editable UTF-8 Excel-compatible difference ledger; add evidence on new package imports."""
import csv
import hashlib
import json
import msvcrt
import os
import tempfile
from pathlib import Path

import package_modules as modules
from resource_evidence import delivery_changes, snapshot
from packages import file_hash, manifests, read, write_json

ROOT=modules.ROOT
PROJECT=ROOT.parents[1]/"02-PROJECTS/产品分析/Royal Match"
TABLE=PROJECT/"Royal Match版本差异基础表.csv"
SEED=ROOT/"40700/01-Decoded/modules-20260903-20261203.json"
HEADERS="层级 模块 对象 变化 旧版 旧版渠道日期 新版 新版渠道日期 旧值 新值 产品解释 验证状态 证据路径 人工研究备注 专题文档 记录键".split()
ACTION={"added":"新增","removed":"移除","changed":"修改"}
FOLLOW={
 "Android 声明":"安装声明发生变化，具体组件或权限须对照两版 Manifest。",
 "Android 程序":"DEX 文件内容改变，可据类清单定位；相同类名内的方法变化仍待验证。",
 "原生程序及元数据":"原生库或 IL2CPP 元数据字节变化，具体触发条件和行为待方法级对照。",
 "签名及构建标识":"构建或签名相关文件发生变化，业务规则影响尚无证据。",
 "Android 启动优化":"启动优化配置变化，耗时影响待同设备启动计时。",
 "Android 资源索引":"Android 资源表字节变化，具体条目与调用页面待核。",
 "Android 界面资源":"Android 视觉资源文件变化，同表图标行核对解码像素。",
 "Google Play 支付组件":"支付客户端组件变化，交易成功率和商品实价待商店样本。",
 "Unity 内容容器或侧车":"Unity 容器或媒体侧车字节变化，已提取的对象类型、文本与业务配置另列。",
 "资源目录":"客户端资源登记表变化，具体资源条目及是否随包另列。",
 "游戏资源文件":"随包游戏资源文件变化，账号实际加载场景仍待实拍。",
}
def show(value):
    if value is None:return "无此项"
    if isinstance(value,str):return value
    return json.dumps(value,ensure_ascii=False,sort_keys=True,separators=(",",":"))


def records(a,b,pair,contents,evidence,dates,delivery=None):
    rows=[]
    left,right=contents[a["bundle"]],contents[b["bundle"]]
    inventories=[a["inventory"],b["inventory"]]
    rel=evidence.relative_to(ROOT.parents[1]).as_posix()
    def add(layer,mod,key,action,old,new,meaning,status="包内已核",identity=None):
        unique=json.dumps([inventories,mod,identity or key,layer],ensure_ascii=False)
        rid=hashlib.sha256(unique.encode()).hexdigest()
        row=[layer,mod,key,action,a["version"],dates.get(a["version"],{}).get("date","渠道日期待核"),
             b["version"],dates.get(b["version"],{}).get("date","渠道日期待核"),show(old),show(new),
             meaning,status,rel,"","",rid]
        rows.append(dict(zip(HEADERS,row)))
    def mapped(mod,delta,l,r,meaning):
        for act,keys in delta.items():
            for k in keys:
                add("业务差异",mod,k,ACTION[act],l.get(k),r.get(k),meaning)
    al,ar=left["areas"],right["areas"]
    for act,ids in pair["areas"].items():
        for i in ids:
            x,y=al.get(i),ar.get(i)
            def details(v):
                if v:return f"{v['title']}，{len(v['tasks'])} 项，共 {v['stars']} 星"
            add("业务差异","区域装修",f"区域 {i}",ACTION[act],details(x),details(y),"任务顺序、前置和星数见区域记录；玩家解锁时间另取账号证据。")
    t1,t2=left["text_assets"],right["text_assets"]
    for k in sorted(t1.keys()|t2.keys()):
        x,y=t1.get(k),t2.get(k)
        def hashes(v):return sorted(r[1] for r in v["objects"]) if v else []
        if hashes(x)==hashes(y):continue
        act="新增" if x is None else "移除" if y is None else "修改"
        if "moves" in (x or y):
            lv=lambda v:None if not v else str(v["moves"])+" 步"
            if x and y:
                delta=y["moves"]-x["moves"]
                msg=f"同号普通关基础步数{'增加' if delta>0 else '减少'} {abs(delta)} 步。" if delta else "普通关载荷改变，基础步数相同。"
            else:msg="普通关编号在两版的随包可用性发生变化。"
            add("关卡明细","普通主线关",k,act,lv(x),lv(y),msg)
        elif k not in left["configs"] and k not in right["configs"]:
            add("资源明细","其他文本或玩法资源",k or "无名称文本对象",act,hashes(x),hashes(y),"同名文本对象按载荷指纹多重集合核对；具体使用位置待查。","内容已变，影响待核")
    cl,cr=left["configs"],right["configs"]
    for act,keys in pair["json_configs"].items():
        for k in keys:
            x,y=cl.get(k,{}),cr.get(k,{})
            fields=modules.changes(x.get("fields",{}),y.get("fields",{}))
            if k=="weekly_mission_default_config" and any("scr" in f for f in fields.values()):
                add("业务差异","每周任务",k+" / scr",ACTION[act],x.get("scr"),y.get("scr"),"默认奖励字段变化；待同版领取前后核对实际到账。")
            else:
                add("业务差异","JSON 默认配置",k,ACTION[act],x.get("sha256"),y.get("sha256"),"顶层字段差异 "+show(fields))
    for act,keys in pair["catalog_delta"].items():
        for k in keys:
            old,new=a["catalogs"].get(k),b["catalogs"].get(k)
            group=k.split("/")[1]
            mod=("商业化入口" if any(t in group for t in ("offer","shop","purchase","pass")) else
                 "字体与本地化" if "font" in group else "玩法与活动资源")
            def content(v):
                if v:return ("有同名随包文件" if v["packed"] else "未检出同名随包文件")+" "+show(v["values"])
            add("业务差异",mod,k,ACTION[act],content(old),content(new),"资源登记、目录字段或打包位置变化；各账号的实际下载和曝光需运行样本。")
    if a["billing"]!=b["billing"]:
        add("业务差异","支付组件","Google Play Billing","修改",a["billing"],b["billing"],"游戏依赖的支付客户端版本变化；无法据此推算实际成交价格。")
    mapped("桌面及通知图标",pair["icons"],a["images"],b["images"],"已对比图片尺寸及解码后的 RGBA 像素指纹。")
    lo,ro=left["object_types"],right["object_types"]
    for act,keys in modules.changes(lo,ro).items():
        for k in keys:
            add("资源明细","Unity 对象类型",k,ACTION[act],lo.get(k),ro.get(k),"该类型的原始对象数量或内容指纹集合发生变化，含序列化引用变动。","类型已定位，场景影响待核")
    for split,items in pair["members"].items():
        for item in items:
            mod=item["category"]
            add("包成员明细",mod,split+"/"+item["path"],ACTION[item["action"]],item["old"],item["new"],FOLLOW.get(mod,"按原始成员定位，具体功能待查。"),"文件指纹已核")
    for split,item in pair["unmatched_abi"].items():
        add("比较范围","架构分包",split,"仅一侧有此架构",len(item["members"]) if item["sample"]==a["version"] else None,
            len(item["members"]) if item["sample"]==b["version"] else None,"数量单位为分包成员；跨架构无法直接判定原生实现是否有同功能变化。")
    if delivery:
        previous,current,proof=delivery
        for item in delivery_changes(previous,current):
            def detail(entry):
                if entry is None:return "无此目录键"
                place="同名资源随包" if entry["packed"] else "各分包未见同名独立文件"
                ref=entry["literal"] or entry["pattern"] or "未命中被检查的字面量"
                return f"{place}；IL2CPP 字面量 {ref}"
            meaning=("新增与已知资源组命名相符的元数据字符串，未检出对应目录键及同名独立文件。是否远端资源待验证。"
                     if item["label"]=="仅代码命名线索" else "目录、包内成员和 IL2CPP 字符串联查。包外候选可能按需下载；实际 CDN 文件、下载和曝光待同版样本。")
            if item["label"]=="代码模板关联":
                meaning="该命名模板匹配本版已登记键："+"、".join(item["new"]["matches"])+"。这是已登记资源的代码线索，不另计新资源。"
            add("业务差异","资源交付线索",item["k"],item["label"],detail(item["old"]),detail(item["new"]),meaning,
                "包内来源已核，实际交付待证")
            rows[-1]["证据路径"]=proof.relative_to(ROOT.parents[1]).as_posix()
    for act,names in [("新增",pair["classes_added"]),("移除",pair["classes_removed"])]:
        for name in names:
            add("程序明细","Android 类定义",name,act,"存在" if act=="移除" else None,"存在" if act=="新增" else None,
                "已按各 DEX 合并后的类描述符核对；混淆改名或依赖变更也会导致增删。","类名已核，行为待核")
    for mod,key,old,new,msg in [
        ("区域装修","包内任务总星数",sum(v["stars"] for v in al.values()),sum(v["stars"] for v in ar.values()),"不含运行时活动发奖。"),
        ("礼包付费","四份阶梯礼包首付费档及总档数",left["offers"],right["offers"],"p 是默认配置档值，账号货币价格与实际曝光待商店样本。"),
        ("普通主线关","包内普通编号数量",sum("moves" in v for v in t1.values()),sum("moves" in v for v in t2.values()),"统计随包普通数字编号，实际开放量另取同版账号记录。"),
        ("活动与配置","随包可解析 JSON 文本数量",len(cl),len(cr),"两版 JSON 总数见旧值和新值，本段新增、移除或载荷改变共 "+str(sum(map(len,pair["json_configs"].values())))+" 项。")]:
        if key.startswith("四份"):
            def offer_view(v):return {n:[x["steps"],x["paid"][:1]] for n,x in v.items()}
            old,new=offer_view(old),offer_view(new)
        add("模块核对",mod,key,"两版值相同" if old==new else "两版值不同",old,new,msg)
    img_count=sum(len(ids) for ids in pair["icons"].values())
    add("模块核对","图标与通知","桌面和通知图标像素","比较结果",len(a["images"]),len(b["images"]),
        f"两侧分别统计图标变体数量。新增、移除或解码后像素／尺寸变化的路径共 {img_count} 项。")
    add("模块核对","Android 程序","DEX 类描述符集合","比较结果",a["class_count"],b["class_count"],
        f"合并所有 DEX 后，增加 {len(pair['classes_added'])} 个类名、移除 {len(pair['classes_removed'])} 个。方法内行为待核。")
    return rows


def sync(table=TABLE):
    dates=read(ROOT/"Incoming/version-dates.json")
    paths=sorted([p for p in manifests(ROOT) if int(p.parents[3].name)>=38911],
                 key=lambda p:(int(p.parents[3].name),p.parent.name))
    versions={}
    for p in paths:versions.setdefault(p.parents[3].name,[]).append(p)
    rows=[]
    seed=read(SEED) if SEED.exists() else None
    sig=file_hash(Path(modules.__file__))
    ready={}
    if seed and seed["script_sha256"]==sig:
        ready={(a["inventory"],b["inventory"]):(a,b,r) for a,b,r in zip(seed["samples"],seed["samples"][1:],seed["pairs"])}
    numbered=sorted(versions,key=int)
    resources={}
    for v,w in zip(numbered,numbered[1:]):
        for p in versions[v]:
            for q in versions[w]:
                key=tuple(x.relative_to(ROOT).as_posix() for x in (p,q))
                if key in ready:
                    a,b,pair=ready[key];c=seed["contents"];evidence=SEED
                else:
                    evidence=q.parent/"comparisons"/(v+"-"+p.parent.name)/"module-ledger.json"
                    data=read(evidence) if evidence.exists() else {}
                    if data.get("script_sha256")!=sig or [s["inventory"] for s in data["samples"]]!=list(key):
                        data=modules.compare([p,q]);write_json(evidence,data)
                    a,b=data["samples"];pair=data["pairs"][0];c=data["contents"]
                for path in (p,q):
                    if path not in resources:resources[path]=snapshot(path)
                rows.extend(records(a,b,pair,c,evidence,dates,(resources[p][0],*resources[q])))
    first=paths[0];meta=read(first);v=meta["version_code"]
    baserow=["比较范围","版本基线","本表首个本机样本","首次登记","","",v,dates.get(v,{}).get("date","渠道日期待核"),"未比较","已归档",
             "本表从此版本开始，没有更早的纳入样本；新增与修改数量未计算。","包内已核",first.relative_to(ROOT.parents[1]).as_posix(),"","","baseline-"+first.parent.name]
    rows.insert(0,dict(zip(HEADERS,baserow)))
    order=["比较范围","模块核对","业务差异","包成员明细","资源明细","关卡明细","程序明细"]
    rows.sort(key=lambda row:(order.index(row["层级"]),int(row["新版"]),row["模块"],row["对象"]))
    return merge(table,rows)


def merge(table,rows):
    old=[]
    fingerprint=file_hash(table) if table.is_file() else None
    if table.exists():
        with table.open(encoding="utf-8-sig",newline="") as f:
            reader=csv.DictReader(f)
            if reader.fieldnames!=HEADERS:raise ValueError("基础表列名已变化，原文件保留")
            old=list(reader)
    seen={}
    for row in old:
        key=row["记录键"]
        if key:
            if key in seen:raise ValueError("已有记录键重复，原表保留")
            seen[key]=row
    incoming=set()
    count=updates=0
    for row in rows:
        key=row["记录键"]
        if key in incoming:raise ValueError("本批重复记录键 "+key)
        incoming.add(key)
        row={k:("'"+v if isinstance(v,str) and v.startswith(("=","+","-","@","\t","\r")) else v) for k,v in row.items()}
        if key not in seen:
            old.append(row);count+=1
        else:
            existing=seen[key]
            for k in HEADERS[:13]:
                if row[k]!=existing[k]:
                    existing[k]=row[k];updates+=1
    if count or updates:
        with tempfile.NamedTemporaryFile("w",suffix=".csv",encoding="utf-8-sig",newline="",dir=table.parent,delete=False) as out:
            writer=csv.DictWriter(out,fieldnames=HEADERS);writer.writeheader();writer.writerows(old)
        try:
            latest=file_hash(table) if table.is_file() else None
            if latest!=fingerprint:
                raise RuntimeError("基础表在更新期间被修改，保留编辑，下一轮重试")
            os.replace(out.name,table)
        finally:Path(out.name).unlink(missing_ok=True)
    return dict(added=count,updated_cells=updates,total=len(old))


if __name__=="__main__":
    with (ROOT/"Incoming/.module-ledger.lock").open("a+b") as lock:
        lock.seek(0);msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
        print(json.dumps(sync()))
