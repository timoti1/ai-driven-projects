import math


class DataStatistics4:
    @staticmethod
    def correlation_coefficient(data1, data2):
        n = len(data1)
        mean1 = sum(data1) / n
        mean2 = sum(data2) / n
        numerator = sum((x - mean1) * (y - mean2) for x, y in zip(data1, data2))
        denominator = math.sqrt(
            sum((x - mean1) ** 2 for x in data1)
            * sum((y - mean2) ** 2 for y in data2)
        )
        return numerator / denominator if denominator else 0.0

    @staticmethod
    def skewness(data):
        n = len(data)
        mean = sum(data) / n
        std_dev = math.sqrt(sum((x - mean) ** 2 for x in data) / n)
        if std_dev == 0 or n < 2:
            return 0.0
        return sum((x - mean) ** 3 for x in data) / (std_dev ** 3) * n / (n - 1)

    @staticmethod
    def kurtosis(data):
        n = len(data)
        mean = sum(data) / n
        variance = sum((x - mean) ** 2 for x in data) / n
        if variance == 0:
            return 0.0
        return sum((x - mean) ** 4 for x in data) / (n * variance ** 2) - 3

    @staticmethod
    def pdf(data, mu, sigma):
        return [
            math.exp(-0.5 * ((x - mu) / sigma) ** 2) / (sigma * math.sqrt(2 * math.pi))
            for x in data
        ]
