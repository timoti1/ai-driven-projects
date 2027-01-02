from collections import Counter


class DataStatistics:
    def mean(self, data):
        return sum(data) / len(data) if data else None

    def median(self, data):
        if not data:
            return None
        ordered = sorted(data)
        n = len(ordered)
        middle = n // 2
        if n % 2:
            return ordered[middle]
        return (ordered[middle - 1] + ordered[middle]) / 2

    def mode(self, data):
        if not data:
            return None
        counts = Counter(data)
        highest = max(counts.values())
        modes = [value for value, count in counts.items() if count == highest]
        return modes[0] if len(modes) == 1 else modes
