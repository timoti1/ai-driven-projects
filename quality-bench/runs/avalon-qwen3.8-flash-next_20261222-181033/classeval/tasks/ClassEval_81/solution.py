import math


class Statistics3:
    """
    This is a class that implements methods for calculating indicators such as median, mode, correlation matrix, and Z-score in statistics.
    """

    @staticmethod
    def median(data):
        """
        calculates the median of the given list.
        :param data: the given list, list.
        :return: the median of the given list, float.
        >>> statistics3 = Statistics3()
        >>> statistics3.median([1, 2, 3, 4])
        2.5
        """
        data = sorted(data)
        n = len(data)
        if n == 0:
            return 0
        mid = n // 2
        if n % 2 == 1:
            return float(data[mid])
        return (data[mid - 1] + data[mid]) / 2

    @staticmethod
    def mode(data):
        """
        calculates the mode of the given list.
        :param data: the given list, list.
        :return: the mode of the given list, list.
        >>> statistics3 = Statistics3()
        >>> statistics3.mode([1, 2, 3, 3])
        [3]
        """
        counts = {}
        for value in data:
            counts[value] = counts.get(value, 0) + 1
        if not counts:
            return []
        highest = max(counts.values())
        return [value for value, count in counts.items() if count == highest]

    @staticmethod
    def mean(data):
        """
        calculates the mean of the given list.
        :param data: the given list, list.
        :return: the mean of the given list, float.
        >>> statistics3 = Statistics3()
        >>> statistics3.mean([1, 2, 3])
        2.0
        """
        data = list(data)
        if not data:
            return 0
        return sum(data) / len(data)

    @staticmethod
    def standard_deviation(data):
        """
        calculates the standard deviation of the given list.
        :param data: the given list, list.
        :return: the standard deviation of the given list, float.
        >>> statistics3 = Statistics3()
        >>> statistics3.standard_deviation([1, 2, 3])
        1.0
        """
        data = list(data)
        n = len(data)
        if n <= 1:
            return 0.0
        mean = sum(data) / n
        variance = sum((x - mean) ** 2 for x in data) / (n - 1)
        return math.sqrt(variance)

    @staticmethod
    def correlation(x, y):
        """
        calculates the correlation of the given list.
        :param x: the given list, list.
        :param y: the given list, list.
        :return: the correlation of the given list, float.
        >>> statistics3 = Statistics3()
        >>> statistics3.correlation([1, 2, 3], [4, 5, 6])
        1.0
        """
        x = list(x)
        y = list(y)
        n = len(x)
        if n == 0 or n != len(y):
            return 0.0
        mean_x = sum(x) / n
        mean_y = sum(y) / n
        covariance = sum((a - mean_x) * (b - mean_y) for a, b in zip(x, y))
        sum_x = sum((a - mean_x) ** 2 for a in x)
        sum_y = sum((b - mean_y) ** 2 for b in y)
        denominator = math.sqrt(sum_x * sum_y)
        if denominator == 0:
            return 0.0
        return covariance / denominator

    @staticmethod
    def correlation_matrix(data):
        """
        calculates the correlation matrix of the given list.
        :param data: the given list, list.
        :return: the correlation matrix of the given list, list.
        >>> statistics3 = Statistics3()
        >>> statistics3.correlation_matrix([[1, 2, 3], [4, 5, 6], [7, 8, 9]])
        [[1.0, 1.0, 1.0], [1.0, 1.0, 1.0], [1.0, 1.0, 1.0]]
        """
        data = list(data)
        return [
            [Statistics3.correlation(row_a, row_b) for row_b in data]
            for row_a in data
        ]

    @staticmethod
    def z_score(data):
        """
        calculates the z-score of the given list.
        :param data: the given list, list.
        :return: the z-score of the given list, list.
        >>> statistics3 = Statistics3()
        >>> statistics3.z_score([1, 2, 3, 4])
        [-1.161895003862225, -0.3872983346207417, 0.3872983346207417, 1.161895003862225]
        """
        data = list(data)
        if not data:
            return []
        mean = sum(data) / len(data)
        std = Statistics3.standard_deviation(data)
        if std == 0:
            return [0.0 for _ in data]
        return [(x - mean) / std for x in data]
