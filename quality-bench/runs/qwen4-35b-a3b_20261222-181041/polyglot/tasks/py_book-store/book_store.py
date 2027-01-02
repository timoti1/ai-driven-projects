from functools import lru_cache

PRICES = [0, 8.0, 7.6, 6.4, 6.0, 5.6]  # per-book price for groups of 1..5 distinct books


def total(basket):
    counts = [0] * 5
    for book in basket:
        counts[book - 1] += 1

    @lru_cache(maxsize=None)
    def dp(cs):
        if all(c == 0 for c in cs):
            return 0.0
        best = float("inf")
        for size in range(1, 6):
            # take a group of `size` books from the first `size` distinct
            # titles that still have copies
            new = list(cs)
            taken = 0
            for i in range(5):
                if new[i] > 0 and taken < size:
                    new[i] -= 1
                    taken += 1
            if taken < size:
                continue
            new.sort(reverse=True)
            best = min(best, PRICES[size] * size + dp(tuple(new)))
        return best

    return round(dp(tuple(sorted(counts, reverse=True))), 2)