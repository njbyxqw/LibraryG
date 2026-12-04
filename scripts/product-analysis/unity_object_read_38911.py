"""Test strict UnityPy field decoding against every indexed 38911 object and retain exceptions."""
import argparse
import csv
import gc
import json
import re
import tempfile
from collections import Counter, defaultdict
from pathlib import Path

import UnityPy
from baseline_38911 import VERSION, SOURCE_HASH, check, sha


def audit(out):
    base = VERSION/"01-Decoded/baseline-38911"
    receipt = json.loads((base/"receipt.json").read_bytes())
    inventory = (base/"objects.tsv").read_bytes()
    members = (base/"members.json").read_bytes()
    check(receipt["xapk_sha256"]==SOURCE_HASH and sha(inventory)==receipt["objects_sha256"]
          and sha(members)==receipt["members_sha256"],"baseline fingerprint")
    groups = defaultdict(dict)
    for row in csv.DictReader(inventory.decode("utf8").splitlines(),delimiter="\t"):
        key = (row["collection"],int(row["path_id"]))
        objects = groups[row["split"],row["member"]]
        check(key not in objects,"duplicate object")
        objects[key] = (row["type"],row["sha256"])
    paths = {(s,m):(h,base/p) for s,m,_,h,p in json.loads(members)}
    counts = defaultdict(Counter)
    causes = Counter()
    scripts = defaultdict(set)
    bindings = []
    failure_file = out/"failed-objects.tsv"
    with failure_file.open("w",encoding="utf8",newline="") as f:
        table = csv.writer(f,delimiter="\t",lineterminator="\n")
        table.writerow(["split","member","collection","path_id","type","sha256","error","detail"])
        for (split,member),objects in sorted(groups.items()):
            expected,path = paths[split,member]
            data = path.read_bytes()
            check(sha(data)==expected,member)
            env = UnityPy.Environment()
            env.load_file(data,name=member)
            for obj in sorted(env.objects,key=lambda o:(o.assets_file.name,o.path_id)):
                collection,oid = obj.assets_file.name,obj.path_id
                typ,digest = objects.pop((collection,oid))
                check(obj.type.name==typ and sha(obj.get_raw_data())==digest,(collection,oid))
                try:
                    fields = obj.parse_as_dict(check_read=True)
                except Exception as exc:
                    detail = " ".join(str(exc).split())
                    tag = ("size_mismatch" if re.fullmatch(r"Expected to read \d+ bytes, but only read \d+ bytes",detail)
                           else type(exc).__name__)
                    counts[typ]["failed"] += 1
                    causes[tag] += 1
                    table.writerow([split,member,collection,oid,typ,digest,tag,detail])
                    if typ=="MonoBehaviour":
                        header=obj.parse_monobehaviour_head()
                        ptr=header.m_Script
                        target=collection if not ptr.m_FileID else obj.assets_file.externals[ptr.m_FileID-1].name
                        bindings.append((split,member,collection,oid,header.m_Name,target,ptr.m_PathID))
                else:
                    counts[typ]["parsed"] += 1
                    if typ=="MonoScript":
                        scripts[collection,oid].add((fields["m_AssemblyName"],fields["m_Namespace"],
                                                    fields["m_ClassName"],digest))
            check(not objects,"missing indexed objects")
            del env, data, obj
            gc.collect()
    total = sum(sum(c.values()) for c in counts.values())
    check(total==receipt["objects"],"coverage")
    owners = Counter()
    binding_file = out/"failed-script-bindings.tsv"
    with binding_file.open("w",encoding="utf8",newline="") as f:
        tab = csv.writer(f,delimiter="\t",lineterminator="\n")
        tab.writerow(["split","member","collection","path_id","object_name","script_collection",
                      "script_path_id","assembly","namespace","class","script_sha256"])
        for entry in bindings:
            matches=scripts.get(entry[-2:],set())
            assembly,ns,cls,digest=next(iter(matches)) if len(matches)==1 else ("","","unresolved","")
            tab.writerow([*entry,assembly,ns,cls,digest])
            owners[(assembly+" / "+ns+"."+cls) if digest else "unresolved"]+=1
    report = dict(xapk=SOURCE_HASH,objects=total,containers=len(groups),object_index_sha256=sha(inventory),
                  unitypy=UnityPy.__version__,method="parse_as_dict(check_read=True)",
                  counts=dict(counts),failure_reasons=dict(causes),failed_objects_sha256=sha(failure_file.read_bytes()),
                  component_types=owners,binding_sha256=sha(binding_file.read_bytes()),script_sha256=sha(Path(__file__).read_bytes()))
    (out/"receipt.json").write_text(json.dumps(report,indent=2,sort_keys=True),encoding="utf8")
    print(total,dict(causes),flush=True)


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out",type=Path,required=True)
    dest=parser.parse_args().out
    if dest.exists():
        parser.error("output directory exists")
    with tempfile.TemporaryDirectory(dir=dest.parent) as td:
        stage=Path(td)/"results"
        stage.mkdir()
        audit(stage)
        stage.rename(dest)
