import json, re, sys

def solve(text):
    text = text.replace("Question: ", "").strip()
    parts = [p.strip().rstrip("?.") for p in text.split(".") if p.strip()]
    known = {}
    rels = []
    qname = None
    for p in parts:
        m = re.match(r"^(\w+) says (.+)$", p)
        if m:
            a, rest = m.group(1), m.group(2)
            m2 = re.match(r"^(\w+) tells the truth$", rest)
            m3 = re.match(r"^(\w+) lies$", rest)
            if m2:
                rels.append((a, m2.group(1), True))
            elif m3:
                rels.append((a, m3.group(1), False))
            else:
                m4 = re.match(r"^Does (\w+) tell the truth$", rest)
                if m4:
                    qname = m4.group(1)
            continue
        m = re.match(r"^Does (\w+) tell the truth$", p)
        if m:
            qname = m.group(1)
            continue
        m = re.match(r"^(\w+) tells the truth$", p)
        if m:
            known[m.group(1)] = True
            continue
        m = re.match(r"^(\w+) lies$", p)
        if m:
            known[m.group(1)] = False
            continue
        raise ValueError("unparsed clause: %r" % p)
    changed = True
    while changed:
        changed = False
        for a, b, same in rels:
            if a in known and b not in known:
                known[b] = known[a] if same else (not known[a])
                changed = True
            elif b in known and a not in known:
                known[a] = known[b] if same else (not known[b])
                changed = True
    if qname is None:
        raise ValueError("no question name")
    if qname not in known:
        raise ValueError("unknown: %s (known=%s)" % (qname, known))
    return "Yes" if known[qname] else "No"

qs = []
for line in sys.stdin:
    line = line.strip()
    if not line.startswith("{"):
        continue
    qs.append(json.loads(line))
out = {}
for q in qs:
    out[str(q["id"])] = solve(q["input"])
print(json.dumps(out))
