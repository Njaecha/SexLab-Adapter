import os
import re
import sys

sys.path.insert(0, os.path.dirname(__file__))
from ostim_bodies import BODIES, EXTRA, INERT, rule

SOURCE = r"D:\Development\OStimNG\data\Scripts\Source"
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT = os.path.join(ROOT, "build", "ostim-facade")
CPP = os.path.join(ROOT, "src", "ostim")
COVERAGE = os.path.join(ROOT, "contract", "ostim-coverage.md")

SCRIPTS = ["OThread", "OThreadBuilder", "OActor", "OActorUtil", "OPlayerThread", "OLibrary", "OMetadata", "OSequence", "OSexIntegrationMain", "OStimSubthread", "OBarsScript", "OSexBar",
           "OAIUtils", "OActionData", "OCSV", "OData", "OEvent", "OFurniture", "OIntUtil", "OJSON", "OSKSE", "OSettings", "OUndress",
           "OUtility", "OStimAddon", "OStimPlayerAliasScript", "OUtils", "OSANative", "OSexIntegrationMCM"]

SIG = re.compile(r"^\s*(?:(\w+(?:\[\])?)\s+)?Function\s+(\w+)\s*\((.*)\)\s*(.*)$", re.IGNORECASE)
HEADER = re.compile(r"^\s*ScriptName\s+(\w+)(.*)$", re.IGNORECASE)
PROPERTY = re.compile(r"^\s*([\w\[\]]+)\s+Property\s+(\w+)(.*)$", re.IGNORECASE)


def strip_comment(line):
    out, quoted = [], False
    for c in line:
        if c == '"':
            quoted = not quoted
        if c == ";" and not quoted:
            break
        out.append(c)
    return "".join(out)


def functions(path):
    header, items, block, props, inprop = None, [], False, [], False
    for raw in open(path, encoding="utf-8", errors="replace"):
        line = raw.rstrip("\n")
        if block:
            if "/;" in line:
                block = False
            continue
        if line.lstrip().startswith(";/"):
            block = "/;" not in line
            continue
        line = strip_comment(line)
        if header is None and (m := HEADER.match(line)):
            header = f"ScriptName {m.group(1)}{m.group(2).rstrip()}"
            continue
        if inprop:
            if line.strip().lower().startswith("endproperty"):
                inprop = False
            continue
        if m := PROPERTY.match(line):
            rest = m.group(3).strip()
            if "auto" in rest.lower():
                props.append(f"{m.group(1)} Property {m.group(2)} {rest}".rstrip())
            else:
                props.append(f"{m.group(1)} Property {m.group(2)} Auto")
                inprop = True
            continue
        if m := SIG.match(line):
            flags = m.group(4).lower().split()
            items.append({"ret": m.group(1) or "", "name": m.group(2), "params": m.group(3).strip(),
                          "global": "global" in flags, "native": "native" in flags})
    return header, items, props


def default_return(ret):
    r = ret.lower()
    if not r:
        return ""
    if r.endswith("[]"):
        return "\tReturn None"
    return {"bool": "\tReturn False", "int": "\tReturn 0", "float": "\tReturn 0.0", "string": '\tReturn ""'}.get(r, "\tReturn None")


def registered():
    names = set()
    for name in os.listdir(CPP):
        if name.endswith(".cpp"):
            text = open(os.path.join(CPP, name), encoding="utf-8").read()
            for script, fn in re.findall(r'BIND\(\s*"(\w+)"\s*,\s*"(\w+)"', text):
                names.add(f"{script}.{fn}".lower())
    return names


def main():
    os.makedirs(OUT, exist_ok=True)
    bound = registered()
    rows, missing, used = [], [], set()
    for script in SCRIPTS:
        header, items, props = functions(os.path.join(SOURCE, script + ".psc"))
        lines = [header, ""] + props + ([""] if props else []) + EXTRA.get(script, []) + ([""] if script in EXTRA else [])
        for f in items:
            key = f"{script}.{f['name']}"
            sig = f"{f['ret'] + ' ' if f['ret'] else ''}Function {f['name']}({f['params']})"
            glob = " Global" if f["global"] else ""
            if key in BODIES:
                used.add(key)
                kind = "inert" if key in INERT else "papyrus"
                body = BODIES[key]
                lines += [sig + glob] + ([body] if body else []) + ["EndFunction", ""]
            elif not (key.lower() in bound) and (generated := rule(script, f)) is not None:
                body, inert = generated
                kind = "inert" if inert else "papyrus"
                if inert and not body:
                    body = default_return(f["ret"])
                lines += [sig + glob] + ([body] if body else []) + ["EndFunction", ""]
            elif key in INERT:
                used.add(key)
                kind = "inert"
                body = default_return(f["ret"])
                lines += [sig + glob] + ([body] if body else []) + ["EndFunction", ""]
            elif f["native"]:
                kind = "native" if key.lower() in bound else "MISSING"
                lines += [sig + glob + " Native", ""]
            else:
                kind = "MISSING"
                lines += [sig + glob, default_return(f["ret"]), "EndFunction", ""]
            if kind == "MISSING":
                missing.append(key)
            rows.append((key, kind))
        with open(os.path.join(OUT, script + ".psc"), "w", encoding="utf-8", newline="\r\n") as out:
            out.write("\n".join(lines).rstrip() + "\n")

    stale = sorted((set(BODIES) | INERT) - used)
    with open(COVERAGE, "w", encoding="utf-8") as out:
        out.write(f"# OStim facade coverage\n\n{len(rows) - len(missing)}/{len(rows)} covered\n\n")
        if missing:
            out.write("## Missing\n\n" + "\n".join(f"- {k}" for k in missing) + "\n\n")
        if stale:
            out.write("## Bodies for unknown functions\n\n" + "\n".join(f"- {k}" for k in stale) + "\n\n")
        out.write("## All\n\n" + "\n".join(f"- {k}: {kind}" for k, kind in rows) + "\n")
    print(f"{len(rows) - len(missing)}/{len(rows)} covered; missing {len(missing)}; stale {len(stale)}")
    for k in missing:
        print("  missing", k)


if __name__ == "__main__":
    main()
