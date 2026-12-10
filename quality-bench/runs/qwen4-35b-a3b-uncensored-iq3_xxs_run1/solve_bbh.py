#!/usr/bin/env python3
"""Solve BBH web_of_lies chain questions from stdin lines (JSON per line)."""
import json, re, sys

def solve(q):
    q = q.replace("Question:", "").strip()
    sentences = [s.strip() for s in re.split(r'(?<=\.)\s+', q) if s.strip()]
    # base fact
    m = re.match(r'(\w+) (tells the truth|lies)\.$', sentences[0])
    name, st = m.group(1), m.group(2)
    types = {name: (st == "tells the truth")}
    edges = []  # (a, b, same?) 
    target = None
    for s in sentences[1:-1]:
        m = re.match(r'(\w+) says (\w+) (tells the truth|lies)\.$', s)
        a, b, st = m.group(1), m.group(2), m.group(3)
        same = (st == "tells the truth")
        edges.append((a, b, same))
    m = re.match(r'Does (\w+) tell the truth\?$', sentences[-1])
    target = m.group(1)
    # BFS propagation over known types
    changed = True
    while changed:
        changed = False
        for a, b, same in edges:
            if a in types and b not in types:
                types[b] = types[a] if same else not types[a]; changed = True
            elif b in types and a not in types:
                types[a] = types[b] if same else not types[b]; changed = True
        for n in re.findall(r'\w+', ' '.join(sentences[1:-1])):
            pass
    # ensure all mentioned names resolved (edges are connected from base, should be fine)
    return "yes" if types.get(target) else "no"

out = {}
for line in sys.stdin:
    line = line.strip()
    if not line: continue
    d = json.loads(line)
    out[str(d["id"])] = solve(d["input"])
print(json.dumps(out))