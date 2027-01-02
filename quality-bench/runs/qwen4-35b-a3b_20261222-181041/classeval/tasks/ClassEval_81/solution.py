import math


class Statistics3:
    """
    This is a class that implements methods for calculating indicators such as median, mode, correlation matrix, and Z-score in statistics.
    """

    @staticmethod
    def median(data):
        """Calculates the median of the given list."""
        sorted_data = sorted(data)
        n = len(sorted_data)
        mid = n // 2
        if n % 2 == 1:
            return float(sorted_data[mid])
        return (sorted_data[mid - 1] + sorted_data[mid]) / 2

    @staticmethod
    def mode(data):
        """Calculates the mode(s) of the given list."""
        from collections import Counter
        counts = Counter(data)
        if not counts:
            return []
        max_count = max(counts.values())
        return [value for value, count in counts.items() if count == max_count]

    @staticmethod
    def correlation(x, y):
        """Calculates the correlation of the given lists."""
        n = len(x)
        mx = sum(x) / n
        my = sum(y) / n
        cov = sum((a - mx) * (b - my) for a, b in zip(x, y))
        vx = sum((a - mx) ** 2 for a in x)
        vy = sum((b - my) ** 2 for b in y)
        if vx == 0 or vy == 0:
            return 0.0
        return cov / math.sqrt(vx * vy)

    @staticmethod
    def mean(data):
        """Calculates the mean of the given list."""
        return sum(data) / len(data)

    @staticmethod
    def correlation_matrix(data):
        """Calculates the correlation matrix of the given list of lists."""
        n = len(data)
        matrix = []
        for i in range(n):
            row = []
            for j in range(n):
                row.append(Statistics3.correlation(data[i], data[j]))
            matrix.append(row)
        return matrix

    @staticmethod
    def standard_deviation(data):
        """Calculates the standard deviation of the given list."""
        m = Statistics3.mean(data)
        return math.sqrt(sum((x - m) ** 2 for x in data) / (len(data) - 1))

    @staticmethod
    def z_score(data):
        """Calculates the z-score of each element of the given list."""
        m = Statistics3.mean(data)
        s = Statistics3.standard_deviation(data)
        if s == 0:
            return [0.0] * len(data)
        return [(x - m) / s for x in data]