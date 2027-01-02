import math
from collections import Counter


class Statistics3:
    """Descriptive statistics, correlations, and sample Z-scores."""

    @staticmethod
    def median(data):
        values = sorted(data)
        middle = len(values) // 2
        if len(values) % 2:
            return float(values[middle])
        return (values[middle - 1] + values[middle]) / 2

    @staticmethod
    def mode(data):
        counts = Counter(data)
        maximum = max(counts.values(), default=0)
        return [value for value, count in counts.items() if count == maximum]

    @staticmethod
    def correlation(x, y):
        mean_x = sum(x) / len(x)
        mean_y = sum(y) / len(y)
        numerator = sum((a - mean_x) * (b - mean_y) for a, b in zip(x, y))
        denominator = math.sqrt(sum((a - mean_x) ** 2 for a in x)) * math.sqrt(sum((b - mean_y) ** 2 for b in y))
        return numerator / denominator

    @staticmethod
    def mean(data):
        return sum(data) / len(data)

    @staticmethod
    def correlation_matrix(data):
        return [
            [Statistics3.correlation(row, other) for other in data]
            for row in data
        ]

    @staticmethod
    def standard_deviation(data):
        mean = Statistics3.mean(data)
        return math.sqrt(sum((value - mean) ** 2 for value in data) / (len(data) - 1))

    @staticmethod
    def z_score(data):
        mean = Statistics3.mean(data)
        deviation = Statistics3.standard_deviation(data)
        return [(value - mean) / deviation for value in data]
