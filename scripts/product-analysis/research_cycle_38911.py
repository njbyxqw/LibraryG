"""Windows Task Scheduler entry point for one Royal Match research batch."""
import argparse
import hashlib
import json
import os
import sqlite3
import subprocess
import sys
import tempfile
from datetime import datetime
from pathlib import Path
from uuid import UUID

LG = Path(__file__).resolve().parents[2]
WORKSPACE = Path("D:/Documents/ChatGPT/RM调研")
PROJECT = LG / "02-PROJECTS/产品分析/Royal Match"
MASTER = PROJECT / "任务-38911产品拆解与续研.md"
FINAL = PROJECT / "38911基线验收与同架构版本试比.md"
RUNS = LG / "06-PRODUCT-ASSETS/RoyalMatch/38911/research-runs"
STATE = RUNS / "state.json"
TASK = "LG-ProductAnalysis-RoyalMatch-Research"
WINDOWS = getattr(subprocess, "CREATE_NO_WINDOW", 0)
PROMPT = """这是用户授权的 Royal Match 38911 每半小时专题续研。先读取 D:/LibraryG/AGENTS.md、产品 MOC 及 D:/LibraryG/02-PROJECTS/产品分析/Royal Match/任务-38911产品拆解与续研.md 的「分阶段验收计划」「下一轮可直接开始」和最新轮次记录，检查前轮产物后执行一个可验证的新批次。最终目标为可复原的 38911 产品基线及一份同架构新版试比。优先解决会改变产品判断的问题。保存原件来源、证据指纹、复跑方法、结果和边界，更新专题、主档队列和 Windows Daily。仅在「产品分析」或明确核实的研究专机上采样，排除 Player 和主实例0。若某样本缺失，将缺口与最小补证动作记入主档，继续可做的离线事项。遵循现有的包体产品分析范围，保留研究数据；不改变调度或另起后台任务。聊天只写阶段、关键新增、证据入口和下一项。每次只做一批。所有阶段真实验收且同架构试比完成时，把结案依据和报告写到 D:/LibraryG/02-PROJECTS/产品分析/Royal Match/38911基线验收与同架构版本试比.md 并在结构化结果中选 complete；尚有可执行事项选 active；仅在确实无可推进工作且需要用户动作时选 needs_input 并说明。"""
SCHEMA = {"type":"object", "properties":{
    "status":{"type":"string","enum":["active","complete","needs_input"]},
    "progress":{"type":"string"}, "evidence":{"type":"string"}, "next":{"type":"string"}},
    "required":["status","progress","evidence","next"],"additionalProperties":False}


def save(path, value):
    tmp = path.with_suffix(".new")
    tmp.write_text(json.dumps(value, ensure_ascii=False, indent=2), encoding="utf8")
    os.replace(tmp, path)


def now():
    return datetime.now().astimezone().isoformat(timespec="seconds")


def stamp(state, kind, **details):
    state["last"] = dict(at=now(), event=kind, **details)
    save(STATE,state)
    print(json.dumps(state["last"], ensure_ascii=True))


def rollout(thread):
    home = Path(os.environ.get("CODEX_HOME", Path.home()/".codex"))
    for db in sorted(home.glob("state_*.sqlite"), key=lambda p:p.stat().st_mtime,reverse=True):
        with sqlite3.connect(db.resolve().as_uri()+"?mode=ro",uri=True) as con:
            row = con.execute("select rollout_path from threads where id=?", (thread,)).fetchone()
        if row and Path(row[0]).is_file():
            return Path(row[0])
    raise RuntimeError("无法核实目标对话状态，保留原对话")


def read_turns(path, state):
    offset = state.get("offset",0)
    same = state.get("rollout") == str(path) and offset <= path.stat().st_size
    with path.open("rb") as f:
        if same:
            f.seek(offset)
        busy = state.get("busy",False) if same else False
        while True:
            pos = f.tell()
            line = f.readline()
            if not line.endswith(b"\n"):
                break
            if not any(tag in line for tag in (b'task_started',b'task_complete',b'turn_aborted',b'"compacted"')):
                continue
            event = json.loads(line)
            if event["type"] == "compacted" and event["timestamp"] > state["armed_utc"]:
                state["rotate"] = True
            if event["type"] == "event_msg":
                typ = event["payload"].get("type")
                if typ in ("task_started","task_complete","turn_aborted"):
                    busy = typ == "task_started"
    state.update(rollout=str(path),offset=pos,busy=busy)
    return busy


def executable():
    # Resolve the installed package for the scheduled user, including after app updates.
    ps = Path(os.environ["SystemRoot"]) / "System32/WindowsPowerShell/v1.0/powershell.exe"
    result = subprocess.run([str(ps), "-NoProfile", "-NonInteractive", "-Command",
                             "(Get-AppxPackage -Name OpenAI.Codex).InstallLocation"],
                            check=True, capture_output=True, text=True, creationflags=WINDOWS)
    root = result.stdout.strip()
    cli = Path(root) / "app/resources/codex.exe"
    if not root or not cli.is_file():
        raise FileNotFoundError("当前 Windows 用户的 Codex 应用路径无效")
    return str(cli)


def check_worker():
    """Exercise a real ephemeral worker under the scheduled user's environment."""
    with tempfile.TemporaryDirectory(dir=RUNS) as tmp:
        answer=Path(tmp)/"last.json"
        schema=Path(tmp)/"schema.json"
        save(schema,SCHEMA)
        challenge=os.urandom(12).hex()
        marker=RUNS/("worker-test-"+challenge+".txt")
        question=("Verify the research worker. Use a shell command to read the first price of the high group at "
                  "multiplier 3 from D:/LibraryG/06-PRODUCT-ASSETS/RoyalMatch/38911/04-ReverseEngineering/extra-moves-groups-38911.json. "
                  "Write just that integer to this exact file as UTF-8: "+str(marker)+
                  ". Do not change anything else. Set progress to that same number, status to active, and evidence and next to check. "
                  "If the command fails, put the error in progress and stop.")
        commands=[executable(),"exec","--ephemeral","-s","workspace-write","--add-dir",str(LG),
                  "--json","--output-schema",str(schema),"-o",str(answer),"-"]
        try:
            p=subprocess.run(commands,input=question,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,
                             cwd=WORKSPACE,encoding="utf8",timeout=150,creationflags=WINDOWS)
            result=json.loads(answer.read_bytes()) if answer.is_file() else {}
            ok=(p.returncode==0 and result.get("progress")=="2900" and marker.is_file()
                and marker.read_text("utf-8-sig").strip()=="2900")
            save(RUNS/"worker-check.json",dict(at=now(),verified=ok,cli=commands[0],
                 note="read price and wrote a fresh temporary file" if ok else str(result.get("progress","no result"))[:300]))
            if not ok:
                raise RuntimeError("后台工作进程读写验证失败")
        finally:
            marker.unlink(missing_ok=True)


def tick(state):
    if state["status"] != "active":
        stamp(state,"idle",status=state["status"])
        return
    if read_turns(rollout(state["thread"]), state):
        stamp(state,"busy_skip")
        return
    fresh = state.get("rotate",False)
    schema = RUNS / "result-schema.json"
    save(schema,SCHEMA)
    with tempfile.TemporaryDirectory(dir=RUNS) as td:
        answer = Path(td)/"last.json"
        args = [executable(),"exec","-s","workspace-write","--add-dir",str(LG)]
        if not fresh:
            args.extend(["resume",state["thread"]])
        args.extend(["--json","--output-schema",str(schema),"-o",str(answer),"-"])
        prior = state["thread"]
        previous_master = hashlib.sha256(MASTER.read_bytes()).digest()
        stamp(state,"starting",mode="new_after_context_full" if fresh else "resume")
        complete, exhausted, tools_unavailable = False, False, False
        with subprocess.Popen(args,cwd=WORKSPACE,stdin=subprocess.PIPE,stdout=subprocess.PIPE,
                 stderr=subprocess.DEVNULL,encoding="utf8",errors="replace",creationflags=WINDOWS) as proc:
            proc.stdin.write(PROMPT+"\n"); proc.stdin.close()
            for line in proc.stdout:
                try:
                    event=json.loads(line)
                except ValueError:
                    continue
                typ=event.get("type")
                item=event.get("item",{})
                if typ=="item.completed" and item.get("type")=="command_execution":
                    tools_unavailable |= "runtime provisioning service is unavailable" in item.get("aggregated_output","")
                if typ=="thread.started":
                    thread=str(UUID(event["thread_id"]))
                    if not fresh and thread!=prior:
                        raise RuntimeError("恢复的对话编号不符")
                    if fresh:
                        state.update(thread=thread,previous_thread=prior,rotate=False,offset=0,rollout="",busy=False)
                        stamp(state,"handoff",previous_thread=prior)
                if typ in ("error","turn.failed"):
                    message=json.dumps(event,ensure_ascii=False).lower()
                    exhausted |= any(s in message for s in ("context_length_exceeded","context_window_exceeded","exceeds the context window","ran out of room in the model's context window"))
                complete |= typ=="turn.completed"
            code=proc.wait()
        if code or not complete or not answer.is_file():
            state["rotate"]=exhausted or state.get("rotate",False)
            stamp(state,"failed",exit_code=code,context_full=exhausted)
            raise RuntimeError("该轮未完成，请查目标对话；下个周期恢复")
        result=json.loads(answer.read_bytes())
        if previous_master==hashlib.sha256(MASTER.read_bytes()).digest() and (tools_unavailable or result["status"]=="active"):
            raise RuntimeError("工具未成功写回研究主档，本轮不计进度")
        if result["status"]=="complete" and not (FINAL.is_file() and FINAL.stat().st_size):
            raise ValueError("缺结案与试比报告")
        state["status"]=result["status"]
        record=dict(at=now(),thread=state["thread"],**result)
        save(RUNS/(datetime.now().strftime("%Y%m%d-%H%M%S")+"-result.json"),record)
        stamp(state,"batch_finished",**result)
        if result["status"]=="complete":
            subprocess.run(["schtasks.exe","/Change","/TN",TASK,"/Disable"],check=True,creationflags=WINDOWS)


if __name__ == "__main__":
    import msvcrt
    from datetime import timezone
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--init",metavar="THREAD_ID")
    parser.add_argument("--check-worker",action="store_true")
    args=parser.parse_args()
    RUNS.mkdir(parents=True,exist_ok=True)
    if args.check_worker:
        check_worker()
        sys.exit(0)
    with (RUNS/"cycle.lock").open("a+b") as lock:
        lock.seek(0)
        try:
            msvcrt.locking(lock.fileno(),msvcrt.LK_NBLCK,1)
        except OSError:
            sys.exit(0)
        if args.init:
            if STATE.exists():
                sys.exit("已有调度状态，保留原件")
            thread=str(UUID(args.init))
            state=dict(thread=thread,status="active",armed_utc=datetime.now(timezone.utc).isoformat().replace("+00:00","Z"))
            read_turns(rollout(thread),state)
            stamp(state,"armed")
        else:
            state=json.loads(STATE.read_bytes())
            try:
                tick(state)
            except Exception as error:
                stamp(state,"cycle_error",reason=str(error)[:400])
                raise
