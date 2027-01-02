import os, sys, time
# usage: _time.py <test> <start_epoch>  (container) -> /work/time_<test>.txt
# Retries/relaunches keep the earliest attempt start in /work, so time is not reset.
test, t0 = sys.argv[1], float(sys.argv[2])
start = t0
try:
    saved = float(open(f"/work/.bench_start_{test}").read().strip())
    if saved < start:
        start = saved
except Exception:
    pass
elapsed = time.time() - start
open(f"/work/time_{test}.txt", "w").write(f"{elapsed:.1f}")
print(f"{test}: {elapsed:.1f}s")
