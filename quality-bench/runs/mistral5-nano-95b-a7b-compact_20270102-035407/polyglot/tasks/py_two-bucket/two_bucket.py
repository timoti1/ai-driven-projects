from collections import deque


def measure(bucket_one, bucket_two, goal, start_bucket):
    if bucket_one <= 0 or bucket_two <= 0 or goal <= 0:
        raise ValueError("bucket sizes and goal must be positive")
    if start_bucket not in ("one", "two"):
        raise ValueError("start_bucket must be 'one' or 'two'")
    capacities = (bucket_one, bucket_two)
    start = 0 if start_bucket == "one" else 1
    initial = [0, 0]
    initial[start] = capacities[start]
    queue = deque([(tuple(initial), 1)])
    seen = {tuple(initial)}

    def forbidden(state):
        return state[start] == 0 and state[1 - start] == capacities[1 - start]

    while queue:
        state, actions = queue.popleft()
        if goal in state:
            bucket = 0 if state[0] == goal else 1
            return actions, "one" if bucket == 0 else "two", state[1 - bucket]
        a, b = state
        candidates = [
            (capacities[0], b), (a, capacities[1]), (0, b), (a, 0),
            (a - min(a, capacities[1] - b), b + min(a, capacities[1] - b)),
            (a + min(b, capacities[0] - a), b - min(b, capacities[0] - a)),
        ]
        for next_state in candidates:
            next_state = tuple(next_state)
            if next_state == state or next_state in seen or forbidden(next_state):
                continue
            seen.add(next_state)
            queue.append((next_state, actions + 1))
    raise ValueError("no solution")
