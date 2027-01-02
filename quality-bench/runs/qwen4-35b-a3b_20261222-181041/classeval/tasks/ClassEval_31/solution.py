import math

try:
    from scipy import stats
except ImportError:
    stats = None


class DataStatistics4:
    """
    This is a class that performs advanced mathematical calculations and statistics, including correlation coefficient, skewness, kurtosis, and probability density function (PDF) for a normal distribution.
    """

    @staticmethod
    def correlation_coefficient(data1, data2):
        """
        Calculate the correlation coefficient of two sets of data.
        """
        if stats is not None:
            return float(stats.pearsonr(data1, data2)[0])
        n = len(data1)
        m1 = sum(data1) / n
        m2 = sum(data2) / n
        cov = sum((a - m1) * (b - m2) for a, b in zip(data1, data2)) / n
        v1 = sum((a - m1) ** 2 for a in data1) / n
        v2 = sum((b - m2) ** 2 for b in data2) / n
        return cov / math.sqrt(v1 * v2)

    @staticmethod
    def skewness(data):
        """
        Calculate the skewness of a set of data.
        """
        n = len(data)
        m = sum(data) / n
        m2 = sum((x - m) ** 2 for x in data) / n
        m3 = sum((x - m) ** 3 for x in data) / n
        s = math.sqrt(m2)
        return m3 / s ** 3 * n * n / (n - 1)

    @staticmethod
    def kurtosis(data):
        """
        Calculate the kurtosis of a set of data.
        """
        n = len(data)
        m = sum(data) / n
        m2 = sum((x - m) ** 2 for x in data) / n
        m4 = sum((x - m) ** 4 for x in data) / n
        s = math.sqrt(m2)
        return m4 / s ** 4 - 3

    @staticmethod
    def pdf(data, mu, sigma):
        """
        Calculate the probability density function (PDF) of a set of data
        under a normal distribution.
        """
        return [
            math.exp(-((x - mu) ** 2) / (2 * sigma * sigma))
            / (sigma * math.sqrt(2 * math.pi))
            for x in data
        ]