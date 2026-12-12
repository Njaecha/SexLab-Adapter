import re

HELPERS = {"actor": "ActorIndex", "string": "StringIndex", "int": "IntIndex", "float": "FloatIndex",
           "form": "FormIndex", "referencealias": "AliasIndex", "objectreference": "ObjectIndex"}
CALLS = {
    "threadactors": "actor", "threadvictims": "actor", "builderactors": "actor", "threadostimactors": "actor",
    "actorsunder": "actor", "actorsofsize": "actor", "activeactors": "actor", "findactors": "actor",
    "registeredhooks": "referencealias", "voicenames": "string", "expressionnames": "string", "allracekeys": "string",
    "skillnamelist": "string", "getracetypes": "string", "scenetags": "string", "scenepositiontags": "string",
    "getformkeys": "string", "expressiontagsof": "string", "voicetagsof": "string", "getallrracekeys": "string", "intertypes": "int", "threadhooks": "string", "threadtags": "string",
}
DECL = re.compile(r"\b(\w+)\[\]\s+(\w+)\b")
FUNC = re.compile(r"^(?:[\w\[\]]+\s+)?function\s+(\w+)", re.I)


def _receiver(text, dot):
    i = dot
    depth = 0
    while i > 0:
        c = text[i - 1]
        if c == ")":
            depth += 1
        elif c == "(":
            if depth == 0:
                break
            depth -= 1
        elif depth == 0 and not (c.isalnum() or c in "_."):
            break
        i -= 1
    return i


def _type_of(expr, types):
    if re.fullmatch(r"\w+", expr):
        return types.get(expr.lower())
    m = re.match(r"(?:SexLabInterface\.)?(\w+)\(", expr)
    if m and expr.endswith(")"):
        return CALLS.get(m.group(1).lower())
    return None


def transform_block(lines, prefix="SexLabInterface."):
    text = "\n".join(lines)
    types = {name.lower(): t.lower() for t, name in DECL.findall(text)}
    out = []
    pos = 0
    while True:
        dot = text.find(".Find(", pos)
        if dot < 0:
            out.append(text[pos:])
            break
        start = _receiver(text, dot)
        expr = text[start:dot]
        helper = HELPERS.get(_type_of(expr, types) or "")
        if not helper or expr.startswith("StringUtil"):
            out.append(text[pos:dot + 6])
            pos = dot + 6
            continue
        out.append(text[pos:start])
        out.append(f"{prefix}{helper}({expr}, ")
        pos = dot + 6
    return "".join(out).split("\n")


def transform_script(source, prefix="SexLabInterface."):
    lines = source.split("\n")
    result, block, inside, name = [], [], False, ""
    for line in lines:
        m = FUNC.match(line.strip())
        if m and not inside:
            inside, block, name = True, [line], m.group(1)
            if re.search(r"\bnative\b", line, re.I):
                result.append(line)
                inside = False
            continue
        if inside:
            block.append(line)
            if line.strip().lower() == "endfunction":
                result.extend(block if name.endswith("Index") else transform_block(block, prefix))
                inside = False
            continue
        result.append(line)
    return "\n".join(result)
