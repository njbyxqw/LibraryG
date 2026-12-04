"""Rebuild the Duke's Fortune evidence from the pinned 38911 XAPK and symbol maps."""
import argparse
import hashlib
import io
import json
import platform
import re
import struct
import zipfile
from pathlib import Path

import capstone
import UnityPy
from elftools.elf.elffile import ELFFile

from baseline_38911 import SOURCE_HASH, VERSION, check, sha

METHODS = {
    "DukesFortuneManager": "GetBundleAvailableLevel GetUnlockLevel get_HasEnoughLevel get_CanJoinEvent get_HasEnoughTimeToJoinEvent TryEnterEvent EnteredLevel WonLevel FailedLevel WontRestoreLevel CheckIfQuitInGame get_StreakMultiplier GetCollectCountForStreak LoadDataAndProgress IsAllBundlesDownloaded get_ShouldProgress get_IsEventReadyToPlay UpdateInfo",
    "DukesFortuneHelper": "TrySpendToken TrySpinMachine GiveSpinRewards StepUpIfPossible ClaimStep ClaimRemainingTokenRewards ResetProgress SyncData",
    "DukesFortuneSlotMachineHelper": "SpinMachineAndGetRewards SpinMachine AlterSpinResultIfNeeded CalculateSpinRewards CreateNewFutureJackpots ResetForNewEvent",
    "DukesFortuneConfigHelper": ".ctor get_StartingTokenCount get_CoinCap GetRemainingTokenCountForReward GetRemainingTokenReward GetStepTarget GetSelectedSteps",
}


def build():
    [package] = VERSION.glob("00-Package/*/*.xapk")
    with package.open("rb") as f:
        check(hashlib.file_digest(f, "sha256").hexdigest() == SOURCE_HASH, "XAPK")
    sources = {}
    with zipfile.ZipFile(package) as outer:
        def member(apk, name):
            with zipfile.ZipFile(io.BytesIO(outer.read(apk))) as split:
                raw = split.read(name)
            sources[apk + "!" + name] = sha(raw)
            return raw

        lib = member("config.arm64_v8a.apk", "lib/arm64-v8a/libil2cpp.so")
        member("com.dreamgames.royalmatch.apk", "assets/bin/Data/Managed/Metadata/global-metadata.dat")
        bundle = member("UnityDataAssetPack.apk", "assets/bin/Data/datapack.unity3d")
    env = UnityPy.Environment()
    env.load_file(bundle, name="datapack.unity3d")
    [obj] = [o for o in env.objects if o.assets_file.name == "resources.assets" and o.path_id == 16373]
    payload = obj.read().m_Script.encode("utf8", "surrogateescape")
    check(sha(payload) == "841cc9aa50a9e0c3872d8c24a305fbc932eac85cd31228af14539cdcdd06e9d6", "default config")
    re_dir = VERSION / "04-ReverseEngineering"
    symbols = re_dir / "CommonTools-Audit/dump/dump/script.json"
    symbols_data = symbols.read_bytes()
    sources[str(symbols.relative_to(VERSION).as_posix())] = sha(symbols_data)
    symbol_map = json.loads(symbols_data)
    names = {}
    for row in symbol_map["ScriptMethod"]:
        names.setdefault(row["Address"], []).append(row["Name"])
    strings = {s["Address"]: s["Value"] for s in symbol_map["ScriptString"]}
    elf = ELFFile(io.BytesIO(lib))
    def read_va(address, size):
        for seg in elf.iter_segments(type="PT_LOAD"):
            distance = address - seg["p_vaddr"]
            if 0 <= distance and distance + size <= seg["p_filesz"]:
                start = seg["p_offset"] + distance
                return lib[start:start + size]
        raise ValueError(hex(address))

    decoder = capstone.Cs(capstone.CS_ARCH_ARM64, capstone.CS_MODE_LITTLE_ENDIAN)
    evidence = {}
    isil = re_dir / "Windows-Audit/isil/IsilDump/Assembly-CSharp"
    for cls, selection in METHODS.items():
        [path] = isil.rglob(cls + ".txt")
        source = path.read_bytes()
        sources[path.relative_to(VERSION).as_posix()] = sha(source)
        blocks = source.decode("utf-8-sig").split("Method: ")[1:]
        for method in selection.split():
            [block] = [b for b in blocks if " " + method + "(" in b.splitlines()[0]]
            rows = re.findall(r"^\s*(0x[0-9A-Fa-f]+) ([^\r\n]+)", block.split("ISIL:")[0], re.M)
            start = int(rows[0][0], 16)
            check(any(n.endswith("." + cls + "$$" + method) for n in names[start]), (cls, method, start))
            raw = read_va(start, len(rows) * 4)
            instructions = []
            for ins, (pc, reference) in zip(decoder.disasm(raw, start), rows, strict=True):
                check(ins.address == int(pc, 16), pc)
                line = f"{ins.address:#x}  {ins.mnemonic} {ins.op_str}"
                if ins.mnemonic in ("b", "bl"):
                    target = int(ins.op_str.lstrip("#"), 16)
                    expected = re.fullmatch(r"(?:B|BL) (0x[\da-fA-F]+)", reference)
                    check(expected and int(expected[1], 16) == target, pc)
                    if target in names:
                        line += "  " + " | ".join(names[target])
                instructions.append(line)
            evidence[cls + "." + method] = dict(start=hex(start), sha256=sha(raw), instructions=instructions)

    # Recover the literal referenced by the config constructor and the three streak multipliers.
    def operands(pc):
        return next(decoder.disasm(read_va(pc, 4), pc)).op_str
    def page_plus_offset(page_pc, offset_pc):
        return int(operands(page_pc).split("#")[-1], 0) + int(operands(offset_pc).split("#")[-1].rstrip("]"), 0)
    table = page_plus_offset(0x1F99E68, 0x1F99E6C)
    reward_slot = page_plus_offset(0x36082B8, 0x36082C4)
    reward_key, = struct.unpack("<Q", read_va(reward_slot, 8))
    return dict(xapk_sha256=SOURCE_HASH, sources=sources, config=json.loads(payload), config_path_id=16373,
                config_payload_sha256=sha(payload), config_object_sha256=sha(obj.get_raw_data()),
                streak_table_va=hex(table), streak_multipliers=struct.unpack("<3i", read_va(table, 12)),
                remaining_reward_string_va=hex(reward_key), remaining_reward_key=strings[reward_key],
                python=platform.python_version(), capstone=capstone.__version__, unitypy=UnityPy.__version__,
                script_sha256=sha(Path(__file__).read_bytes()), methods=evidence)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", required=True, type=Path)
    path = parser.parse_args().out
    result = build()
    data = json.dumps(result, ensure_ascii=False, indent=2).encode()
    path.parent.mkdir(parents=True, exist_ok=True)
    with path.open("xb") as f:
        f.write(data)
    print(len(result["methods"]), result["streak_multipliers"], result["remaining_reward_key"], sha(data))
