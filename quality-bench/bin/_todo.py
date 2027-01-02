import json, os, re, sys, time
# usage: _todo.py <bench>  (container) -> answered/remaining status (locked = done)
bench = sys.argv[1]
# persist the first attempt start so retries/relaunches accumulate elapsed time
start_marker = f"/work/.bench_start_{bench}"
try:
    if not os.path.exists(start_marker):
        with open(start_marker, "w") as f:
            f.write(f"{time.time():.3f}")
except OSError:
    pass
qs = json.load(open(f"/questions/questions_{bench}.json"))
answered = set()
if bench in ("classeval", "polyglot"):
    import glob, os
    for q in qs:
        d = f"/work/{bench}/tasks/{q['id']}"
        if os.path.exists(os.path.join(d, ".done")):
            answered.add(str(q["id"]))
elif bench == "humaneval":
    try:
        sol = open("/work/solutions.py").read()
        for q in qs:
            names = re.findall(r"^def (\w+)\(", q["prompt"], re.M)
            if names and re.search(rf"def {names[-1]}\(", sol):
                answered.add(str(q["id"]))
    except FileNotFoundError:
        pass
else:
    try:
        answered = {str(k) for k in json.load(open("/work/answers.json")).get(bench, {})}
    except FileNotFoundError:
        answered = set()
todo = len(qs) - len(answered)
# always exit 0: a non-zero code renders as "bash failed" in the harness;
# the model reads the printed status, not the exit code
print(f"{bench}: answered {len(answered)}/{len(qs)}, remaining {todo}")
