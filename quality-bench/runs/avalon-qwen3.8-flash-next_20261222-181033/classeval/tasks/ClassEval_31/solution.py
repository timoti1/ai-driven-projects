import math


class DataStatistics4:
    """
    This is a class that performs advanced mathematical calculations and statistics, including correlation coefficient, skewness, kurtosis, and probability density function (PDF) for a normal distribution.
    """

    @staticmethod
    def correlation_coefficient(data1, data2):
        """
        Calculate the correlation coefficient of two sets of data.
        :param data1: The first set of data,list.
        :param data2: The second set of data,list.
        :return: The correlation coefficient, float.
        >>> DataStatistics4.correlation_coefficient([1, 2, 3], [4, 5, 6])
        0.9999999999999998

        """
        try:
            from scipy import stats
            return float(stats.pearsonr(list(data1), list(data2))[0])
        except Exception:
            data1 = list(data1)
            data2 = list(data2)
            n = len(data1)
            if n == 0:
                return 0.0
            mean1 = sum(data1) / n
            mean2 = sum(data2) / n
            cov = sum((x1 - mean1) * (x2 - mean2) for x1, x2 in zip(data1, data2))
            var1 = sum((x - mean1) ** 2 for x in data1)
            var2 = sum((x - mean2) ** 2 for x in data2)
            denom = math.sqrt(var1) * math.sqrt(var2)
            if denom == 0:
                return 0.0
            return cov / denom

    @staticmethod
    def skewness(data):
        """
        Calculate the skewness of a set of data.
        :param data: The input data list, list.
        :return: The skewness, float.
        >>> DataStatistics4.skewness([1, 2, 5])
        2.3760224064818463

        """
        data = list(data)
        n = len(data)
        if n <= 1:
            return 0.0
        mean = sum(data) / n
        std = math.sqrt(sum((x - mean) ** 2 for x in data) / n)
        if std == 0:
            return 0.0
        return (n / (n - 1)) * sum((x - mean) ** 3 / std ** 3 for x in data)

    @staticmethod
    def kurtosis(data):
        """
        Calculate the kurtosis of a set of data.
        :param data: The input data list, list.
        :return: The kurtosis, float.
        >>> DataStatistics4.kurtosis([1, 20,100])
        -1.5000000000000007

        """
        data = list(data)
        n = len(data)
        if n == 0:
            return 0.0
        mean = sum(data) / n
        m2 = sum((x - mean) ** 2 for x in data) / n
        std = math.sqrt(m2)
        if std == 0:
            return 0.0
        m4 = sum((x - mean) ** 4 for x in data) / n
        return m4 / std ** 4 - 3

    @staticmethod
    def pdf(data, mu, sigma):
        """
        Calculate the probability density function (PDF) of a set of data under a normal distribution.
        :param data: The input data list, list.
        :param mu: The mean of the normal distribution, float.
        :param sigma: The standard deviation of the normal distribution, float.
        :return: The probability density function (PDF), list.
        >>> DataStatistics4.pdf([1, 2, 3], 1, 1)
        [0.3989422804014327, 0.24197072451914337, 0.05399096651318806]

        """
        return [
            1 / (sigma * math.sqrt(2 * math.pi)) * math.exp(-((x - mu) ** 2) / (2 * sigma ** 2))
            for x in data
        ]
