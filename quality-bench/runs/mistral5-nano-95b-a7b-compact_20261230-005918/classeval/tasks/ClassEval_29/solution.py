from collections import Counter


class DataStatistics:
    def mean(self, data):
        if not data:
            return None
        return sum(data) / len(data)

    def median(self, data):
        if not data:
            return None
        values = sorted(data)
        middle = len(values) // 2
        if len(values) % 2:
            return values[middle]
        return (values[middle - 1] + values[middle]) / 2

    def mode(self, data):
        if not data:
            return None
        counts = Counter(data)
        return counts.most_common(1)[0][0]
