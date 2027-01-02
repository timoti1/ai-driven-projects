from collections import deque


def measure(bucket_one, bucket_two, goal, start_bucket):
    if bucket_one <= 0 or bucket_two <= 0 or goal < 0:
        raise ValueError("invalid bucket sizes or goal")
    if start_bucket not in ("bucket_one", "bucket_two"):
        raise ValueError("invalid starting bucket")

    def forbidden(state):
        a, b = state
        if start_bucket == "bucket_one":
            return a == 0 and b == bucket_two
        return b == 0 and a == bucket_one

    def actions(state):
        a, b = state
        candidates = [
            (bucket_one, b),
            (a, bucket_two),
            (0, b),
            (a, 0),
        ]
        poured = min(a, bucket_two - b)
        candidates.append((a - poured, b + poured))
        poured = min(b, bucket_one - a)
        candidates.append((a + poured, b - poured))
        for candidate in candidates:
            if candidate != state and not forbidden(candidate):
                yield candidate

    first = (bucket_one, 0) if start_bucket == "bucket_one" else (0, bucket_two)
    queue = deque([(first, 1)])
    seen = {first}
    while queue:
        state, count = queue.popleft()
        a, b = state
        if a == goal:
            return count, "bucket_one", b
        if b == goal:
            return count, "bucket_two", a
        for candidate in actions(state):
            if candidate not in seen:
                seen.add(candidate)
                queue.append((candidate, count + 1))
    raise ValueError("goal cannot be measured")
