from functools import lru_cache


def total(basket):
    counts = [basket.count(title) for title in range(5)]
    discounts = (0, 0, 5, 10, 20, 25)  # price reduction for 1..5 distinct books

    @lru_cache(maxsize=None)
    def cheapest(remaining):
        if not any(remaining):
            return 0
        best = None
        # Try every possible discounted set; leftover books remain in later sets.
        for mask in range(1, 32):
            group = [i for i in range(5) if mask & (1 << i)]
            if any(remaining[i] == 0 for i in group):
                continue
            next_remaining = list(remaining)
            for i in group:
                next_remaining[i] -= 1
            price = 8 * len(group) * (100 - discounts[len(group)])
            candidate = price + cheapest(tuple(next_remaining))
            if best is None or candidate < best:
                best = candidate
        return best

    return cheapest(tuple(counts)) / 100
