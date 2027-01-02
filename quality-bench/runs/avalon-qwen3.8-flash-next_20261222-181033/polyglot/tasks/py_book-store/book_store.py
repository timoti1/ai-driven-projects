from collections import Counter
from functools import lru_cache

COST = {0: 0, 1: 800, 2: 1520, 3: 2160, 4: 2560, 5: 3000}


def total(basket):
    counts = tuple(sorted((c for c in Counter(basket).values()), reverse=True))

    @lru_cache(maxsize=None)
    def best(state):
        state = tuple(sorted((c for c in state if c > 0), reverse=True))
        if not state:
            return 0
        result = float("inf")
        for size in range(1, len(state) + 1):
            new = list(state)
            for i in range(size):
                new[i] -= 1
            result = min(result, COST[size] + best(tuple(new)))
        return result

    return best(counts)
