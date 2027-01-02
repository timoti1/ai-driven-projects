from functools import lru_cache
from itertools import combinations


def total(basket):
    counts = tuple(basket)
    if len(counts) != 5:
        raise ValueError("a basket must contain five book titles")

    @lru_cache(maxsize=None)
    def cheapest(state):
        first = next((i for i, count in enumerate(state) if count), None)
        if first is None:
            return 0.0
        available = [i for i, count in enumerate(state) if count]
        best = 8.0 + cheapest(_remove(state, (first,)))
        for size in range(2, len(available) + 1):
            for others in combinations(available[1:], size - 1):
                group = (first,) + others
                discount = {2: 0.05, 3: 0.10, 4: 0.20, 5: 0.25}[size]
                price = size * 8.0 * (1.0 - discount)
                best = min(best, price + cheapest(_remove(state, group)))
        return best

    def _remove(state, group):
        mutable = list(state)
        for index in group:
            mutable[index] -= 1
        return tuple(mutable)

    return cheapest(counts)
