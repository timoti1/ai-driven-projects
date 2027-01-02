import math
from collections import Counter


class Statistics3:
    @staticmethod
    def median(data):
        ordered = sorted(data)
        n = len(ordered)
        if n == 0:
            return None
        middle = n // 2
        return float(ordered[middle]) if n % 2 else (ordered[middle - 1] + ordered[middle]) / 2

    @staticmethod
    def mode(data):
        if not data:
            return []
        counts = Counter(data)
        maximum = max(counts.values())
        return list(dict.fromkeys(value for value in data if counts[value] == maximum))

    @staticmethod
    def correlation(x, y):
        n = len(x)
        mean_x = sum(x) / n
        mean_y = sum(y) / n
        numerator = sum((a - mean_x) * (b - mean_y) for a, b in zip(x, y))
        denominator = math.sqrt(sum((a - mean_x) ** 2 for a in x) * sum((b - mean_y) ** 2 for b in y))
        return numerator / denominator if denominator else 0.0

    @staticmethod
    def mean(data):
        return sum(data) / len(data) if data else None

    @staticmethod
    def correlation_matrix(data):
        return [[Statistics3.correlation(row1, row2) for row2 in data] for row1 in data]

    @staticmethod
    def standard_deviation(data):
        n = len(data)
        if n < 2:
            return 0.0
        mean = sum(data) / n
        return math.sqrt(sum((value - mean) ** 2 for value in data) / (n - 1))

    @staticmethod
    def z_score(data):
        mean = Statistics3.mean(data)
        std = Statistics3.standard_deviation(data)
        return [(value - mean) / std if std else 0.0 for value in data]
