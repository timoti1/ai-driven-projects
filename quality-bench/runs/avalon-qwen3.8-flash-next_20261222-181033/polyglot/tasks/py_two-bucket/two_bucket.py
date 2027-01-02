from collections import deque
from math import gcd


def measure(bucket_one, bucket_two, goal, start_bucket):
    capacities = {"one": bucket_one, "two": bucket_two}
    if goal > max(bucket_one, bucket_two) or goal < 0:
        raise ValueError("goal is larger than the capacity of each bucket")
    if goal == 0:
        return (0, start_bucket, 0)

    sizes = (bucket_one, bucket_two)
    if goal % gcd(bucket_one, bucket_two) != 0:
        raise ValueError("goal cannot be reached with these bucket sizes")

    start_index = 0 if start_bucket == "one" else 1
    forbidden = [0, 0]
    forbidden[start_index] = 0
    forbidden[1 - start_index] = sizes[1 - start_index]
    forbidden_state = tuple(forbidden)

    start_state = [0, 0]
    start_state[start_index] = sizes[start_index]

    queue = deque([(tuple(start_state), 1)])
    seen = {tuple(start_state), forbidden_state}

    while queue:
        state, moves = queue.popleft()
        if state[0] == goal or state[1] == goal:
            if state[0] == goal and state[1] == goal:
                index = 0 if start_index == 0 else 1
            else:
                index = 0 if state[0] == goal else 1
            other = state[1 - index]
            return (moves, "one" if index == 0 else "two", other)
        for nxt in _successors(state, sizes):
            if nxt in seen:
                continue
            seen.add(nxt)
            queue.append((nxt, moves + 1))

    raise ValueError("goal cannot be reached with these bucket sizes")


def _successors(state, sizes):
    a, b = state
    cap_a, cap_b = sizes
    options = []
    options.append((cap_a, b))  # fill A
    options.append((a, cap_b))  # fill B
    options.append((0, b))  # empty A
    options.append((a, 0))  # empty B
    pour = min(a, cap_b - b)  # A -> B
    options.append((a - pour, b + pour))
    pour = min(b, cap_a - a)  # B -> A
    options.append((a + pour, b - pour))
    return [state for state in set(options) if state != (a, b)]
