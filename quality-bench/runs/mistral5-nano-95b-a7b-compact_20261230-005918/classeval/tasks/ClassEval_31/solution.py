import math


class DataStatistics4:
    """Advanced descriptive statistics and normal-distribution densities."""

    @staticmethod
    def correlation_coefficient(data1, data2):
        n = len(data1)
        mean1 = sum(data1) / n
        mean2 = sum(data2) / n
        numerator = sum((x - mean1) * (y - mean2) for x, y in zip(data1, data2))
        denominator = (
            math.sqrt(sum((x - mean1) ** 2 for x in data1))
            * math.sqrt(sum((y - mean2) ** 2 for y in data2))
        )
        return numerator / denominator

    @staticmethod
    def skewness(data):
        n = len(data)
        mean = sum(data) / n
        variance = sum((x - mean) ** 2 for x in data) / n
        if variance == 0 or n <= 2:
            return 0.0
        std_dev = math.sqrt(variance)
        standardized_cubes = sum(((x - mean) / std_dev) ** 3 for x in data)
        return n * standardized_cubes / ((n - 1) * (n - 2))

    @staticmethod
    def kurtosis(data):
        n = len(data)
        mean = sum(data) / n
        if sum((x - mean) ** 2 for x in data) == 0:
            return 0.0
        std_dev = math.sqrt(sum((x - mean) ** 2 for x in data) / n)
        return sum(((x - mean) / std_dev) ** 4 for x in data) / n - 3

    @staticmethod
    def pdf(data, mu, sigma):
        coefficient = 1 / (sigma * math.sqrt(2 * math.pi))
        return [
            coefficient * math.exp(-((x - mu) ** 2) / (2 * sigma ** 2))
            for x in data
        ]
