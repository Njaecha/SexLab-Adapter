import argparse
import json
import re
from pathlib import Path

from safe_find import transform_block
from facade_overrides import EXTENDS, FUNCTIONS, PROPERTIES, SETTERS, EXTRA, INERT

CLASSIC_SCRIPTS = [
    "SexLabFramework", "SexLabUtil", "sslActorAlias", "sslActorLibrary", "sslActorStats",
    "sslAnimationFactory", "sslAnimationSlots", "sslBaseAnimation", "sslBaseExpression", "sslBaseObject",
    "sslBaseVoice", "sslCreatureAnimationSlots", "sslExpressionFactory", "sslExpressionSlots",
    "sslObjectFactory", "sslSystemAlias", "sslSystemConfig", "sslSystemLibrary", "sslThreadController",
    "sslThreadHook", "sslThreadLibrary", "sslThreadModel", "sslThreadSlots", "sslUtility",
    "sslVoiceFactory", "sslVoiceSlots",
]
CLASSIC_SHELLS = [
    "sslActorCumEffect", "sslAnimationDefaults", "sslCreatureAnimationDefaults",
    "sslExpressionDefaults", "sslVoiceDefaults",
]
SLPP_SCRIPTS = ["SexlabRegistry", "SexLabStatistics", "SexLabThread", "SexLabThreadHook"]
SLSO_SCRIPTS = ["sslActorAlias", "sslThreadController"]

NEUTRAL = {"int": "Return 0", "float": "Return 0.0", "bool": "Return False", "string": 'Return ""'}

RE_SCRIPT = re.compile(r"^scriptname\s+(\w+)(?:\s+extends\s+(\w+))?(.*)$", re.I)
RE_PROPERTY = re.compile(r"^([\w\[\]]+)\s+property\s+(\w+)(.*)$", re.I)
RE_FUNCTION = re.compile(r"^(?:([\w\[\]]+)\s+)?function\s+(\w+)\s*\((.*)\)(.*)$", re.I)
RE_EVENT = re.compile(r"^event\s+", re.I)
RE_STATE = re.compile(r"^(?:auto\s+)?state\s+\w+", re.I)


def strip_comments(text):
    text = re.sub(r";/.*?/;", "", text, flags=re.S)
    text = re.sub(r"\{[^{}]*\}", "", text, flags=re.S)
    lines = []
    for raw in text.splitlines():
        out, in_str = [], False
        for ch in raw:
            if ch == '"':
                in_str = not in_str
            if ch == ";" and not in_str:
                break
            out.append(ch)
        lines.append("".join(out).rstrip())
    joined, buf = [], ""
    for line in lines:
        if line.endswith("\\"):
            buf += line[:-1] + " "
            continue
        joined.append((buf + line).strip())
        buf = ""
    return [l for l in joined if l]


def parse(path):
    lines = strip_comments(path.read_text(encoding="utf-8", errors="replace"))
    script = {"name": None, "extends": None, "flags": "", "properties": [], "functions": []}
    i = 0
    while i < len(lines):
        line = lines[i]
        low = line.lower()
        m = RE_SCRIPT.match(line)
        if m and script["name"] is None:
            script["name"], script["extends"], script["flags"] = m.group(1), m.group(2), m.group(3).strip()
            i += 1
            continue
        if RE_STATE.match(line):
            while i < len(lines) and lines[i].lower() != "endstate":
                i += 1
            i += 1
            continue
        if RE_EVENT.match(line):
            if not re.search(r"\bnative\b", low):
                while i < len(lines) and lines[i].lower() != "endevent":
                    i += 1
            i += 1
            continue
        m = RE_FUNCTION.match(line)
        if m:
            flags = m.group(4).lower()
            native = "native" in flags.split()
            script["functions"].append({
                "return": m.group(1),
                "name": m.group(2),
                "params": m.group(3).strip(),
                "global": "global" in flags.split(),
            })
            if not native:
                while i < len(lines) and lines[i].lower() != "endfunction":
                    i += 1
            i += 1
            continue
        m = RE_PROPERTY.match(line)
        if m:
            rest = m.group(3)
            words = rest.lower().split()
            if "auto" in words or "autoreadonly" in words:
                script["properties"].append({"type": m.group(1), "name": m.group(2), "auto": True, "rest": rest.strip()})
                i += 1
                continue
            has_set = False
            i += 1
            while i < len(lines) and lines[i].lower() != "endproperty":
                if re.match(r"^function\s+set\b", lines[i], re.I):
                    has_set = True
                i += 1
            hidden = "hidden" in words
            script["properties"].append({"type": m.group(1), "name": m.group(2), "auto": False, "hidden": hidden, "set": has_set})
            i += 1
            continue
        i += 1
    return script


def merge(classic, slpp):
    names = {f["name"].lower() for f in classic["functions"]}
    classic["functions"] += [f for f in slpp["functions"] if f["name"].lower() not in names]
    props = {p["name"].lower() for p in classic["properties"]}
    classic["properties"] += [p for p in slpp["properties"] if p["name"].lower() not in props]
    return classic


def neutral(ret):
    if not ret:
        return None
    return NEUTRAL.get(ret.lower(), "Return None")


def typed_none(lines):
    """Returning None as an array logs a cast error, so return an unassigned array instead."""
    out, header, kind = [], 0, None
    for line in lines:
        found = re.match(r"(\s*)(\w+\[\]) Function ", line)
        if found:
            header, kind = len(out) + 1, found
        elif line.strip() == "EndFunction":
            kind = None
        elif kind and line.strip() == "Return None":
            declared = f"{kind[1]}\t{kind[2]} nothing"
            if out[header:header + 1] != [declared]:
                out.insert(header, declared)
            line = line.replace("None", "nothing")
        out.append(line)
    return out


def emit(script):
    name = script["name"]
    extends = EXTENDS.get(name, script["extends"])
    head = f"Scriptname {name}" + (f" extends {extends}" if extends else "")
    if script["flags"]:
        head += " " + script["flags"]
    out = [head, ""]
    for p in script["properties"]:
        key = f"{name}.{p['name']}"
        if key in PROPERTIES:
            out += [f"{p['type']} Property {p['name']} Hidden", f"\t{p['type']} Function Get()"]
            out += ["\t\t" + l for l in PROPERTIES[key]]
            out.append("\tEndFunction")
            if key in SETTERS:
                out += [f"\tFunction Set({p['type']} aValue)"] + ["\t\t" + l for l in SETTERS[key]] + ["\tEndFunction"]
            out += ["EndProperty", ""]
        elif p["auto"]:
            out += [f"{p['type']} Property {p['name']} {p['rest']}", ""]
        else:
            out += [f"{p['type']} Property {p['name']}" + (" Hidden" if p["hidden"] else ""), f"\t{p['type']} Function Get()"]
            body = neutral(p["type"])
            if body:
                out.append("\t\t" + body)
            out.append("\tEndFunction")
            if p["set"]:
                out += [f"\tFunction Set({p['type']} aValue)", "\tEndFunction"]
            out += ["EndProperty", ""]
    for f in script["functions"]:
        key = f"{name}.{f['name']}"
        header = (f"{f['return']} " if f["return"] else "") + f"Function {f['name']}({f['params']})"
        if f["global"]:
            header += " Global"
        out.append(header)
        if key in FUNCTIONS:
            out += ["\t" + l for l in transform_block([header] + FUNCTIONS[key])[1:]]
        else:
            body = neutral(f["return"])
            if body:
                out.append("\t" + body)
        out += ["EndFunction", ""]
    if name in EXTRA:
        out += EXTRA[name]
    return "\r\n".join(typed_none(out)) + "\r\n"


def write_coverage(contract, path):
    known = {k.lower() for k in FUNCTIONS} | {k.lower() for k in INERT}
    rows, missing, total, done = [], [], 0, 0
    for name in sorted(contract):
        fns = contract[name]["functions"]
        if not fns:
            continue
        open_ = [f["name"] for f in fns if f"{name}.{f['name']}".lower() not in known]
        total += len(fns)
        done += len(fns) - len(open_)
        rows.append(f"| {name} | {len(fns) - len(open_)} / {len(fns)} |")
        if open_:
            missing.append(f"- {name}: " + ", ".join(open_))
    stale = sorted(k for k in list(FUNCTIONS) + list(INERT)
                   if k.split(".")[0] in contract and k.split(".")[1].lower() not in {f["name"].lower() for f in contract[k.split(".")[0]]["functions"]}
                   and k.split(".")[1].lower() not in {p["name"].lower() for p in contract[k.split(".")[0]]["properties"]})
    text = [f"# API coverage: {done} / {total}", "", "| Script | Covered |", "|---|---|", *rows, "", "## Open", "", *missing]
    if stale:
        text += ["", "## Overrides with no matching function", "", *[f"- {k}" for k in stale]]
    path.write_text("\n".join(text) + "\n", encoding="utf-8")
    print(f"coverage {done} / {total}" + (f"; {len(stale)} stale override(s)" if stale else ""))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--classic")
    ap.add_argument("--slpp")
    ap.add_argument("--slso")
    ap.add_argument("--out", required=True)
    ap.add_argument("--contract", required=True)
    ap.add_argument("--from-contract", action="store_true",
                    help="regenerate from the committed contract instead of parsing the SexLab sources")
    a = ap.parse_args()
    out_dir = Path(a.out)
    out_dir.mkdir(parents=True, exist_ok=True)
    if a.from_contract:
        contract = json.loads(Path(a.contract).read_text(encoding="utf-8"))
        for name, s in contract.items():
            (out_dir / f"{name}.psc").write_text(emit(s), encoding="ascii", errors="replace", newline="")
        write_coverage(contract, Path(a.contract).with_name("coverage.md"))
        print(f"{len(contract)} scripts (from contract)")
        return
    if not (a.classic and a.slpp and a.slso):
        ap.error("--classic, --slpp and --slso are required unless --from-contract is given")
    classic_dir, slpp_dir, slso_dir = Path(a.classic), Path(a.slpp), Path(a.slso)
    contract = {}
    for name in CLASSIC_SCRIPTS:
        s = parse(classic_dir / f"{name}.psc")
        if name in SLSO_SCRIPTS:
            s = merge(s, parse(slso_dir / f"{name}.psc"))
        slpp_path = slpp_dir / f"{name}.psc"
        if slpp_path.exists():
            s = merge(s, parse(slpp_path))
        contract[name] = s
    for name in SLPP_SCRIPTS:
        contract[name] = parse(slpp_dir / f"{name}.psc")
    for name in CLASSIC_SHELLS:
        s = parse(classic_dir / f"{name}.psc")
        s["properties"], s["functions"] = [], []
        contract[name] = s
    for name, s in contract.items():
        (out_dir / f"{name}.psc").write_text(emit(s), encoding="ascii", errors="replace", newline="")
    Path(a.contract).write_text(json.dumps(contract, indent=1), encoding="utf-8")
    write_coverage(contract, Path(a.contract).with_name("coverage.md"))
    print(f"{len(contract)} scripts, {sum(len(s['functions']) for s in contract.values())} functions")


if __name__ == "__main__":
    main()
