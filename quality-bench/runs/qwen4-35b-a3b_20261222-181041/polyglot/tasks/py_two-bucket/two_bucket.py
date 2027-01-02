from collections import deque


def measure(bucket_one, bucket_two, goal, start_bucket):
    if goal > max(bucket_one, bucket_two):
        raise ValueError("goal is higher than the biggest bucket")

    start = (bucket_one, 0) if start_bucket == "one" else (0, bucket_two)

    def neighbors(a, b):
        yield (bucket_one, b)          # fill one
        yield (a, bucket_two)          # fill two
        yield (0, b)                   # empty one
        yield (a, 0)                   # empty two
        pour = a + b
        nb = min(pour, bucket_two)
        yield (pour - nb, nb)          # one into two
        na = min(pour, bucket_one)
        yield (na, pour - na)          # two into one

    seen = {start}
    queue = deque([(start, 1)])
    while queue:
        (a, b), steps = queue.popleft()
        if a == goal:
            return {"bucket": "one", "liters": a, "other_bucket": b, "steps": steps}
        if b == goal:
            return {"bucket": "two", "liters": b, "other_bucket": a, "steps": steps}
        for na, nb in neighbors(a, b):
            state = (na, nb)
            if state in seen:
                continue
            # forbidden: starting bucket empty and the other full
            if start_bucket == "one" and na == 0 and nb == bucket_two:
                continue
            if start_bucket == "two" and nb == 0 and na == bucket_one:
                continue
            seen.add(state)
            queue.append((state, steps + 1))

    raise ValueError("goal is not measurable")