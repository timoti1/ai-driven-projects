import numpy as np


class DataStatistics2:
    """
    This is a class for performing data statistics, supporting to get the sum, minimum, maximum, variance, standard deviation, and correlation of a given dataset.
    """

    def __init__(self, data):
        """
        Initialize Data List
        :param data:list
        """
        self.data = np.array(data)

    def _num(self, value):
        """Return a python number (int when the data is integral)."""
        if np.issubdtype(self.data.dtype, np.integer):
            return int(value)
        return float(value)

    def get_sum(self):
        """
        Calculate the sum of data
        :return:float
        >>> ds2 = DataStatistics2([1, 2, 3, 4])
        >>> ds2.get_sum()
        10
        """
        if self.data.size == 0:
            return 0
        return self._num(np.sum(self.data))

    def get_min(self):
        """
        Calculate the minimum value in the data
        :return:float
        >>> ds2 = DataStatistics2([1, 2, 3, 4])
        >>> ds2.get_min()
        1
        """
        if self.data.size == 0:
            return 0
        return self._num(np.min(self.data))

    def get_max(self):
        """
        Calculate the maximum value in the data
        :return:float
        >>> ds2 = DataStatistics2([1, 2, 3, 4])
        >>> ds2.get_max()
        4
        """
        if self.data.size == 0:
            return 0
        return self._num(np.max(self.data))

    def get_variance(self):
        """
        Calculate variance, accurate to two digits after the Decimal separator
        :return:float
        >>> ds2 = DataStatistics2([1, 2, 3, 4])
        >>> ds2.get_variance()
        1.25
        """
        if self.data.size == 0:
            return 0
        return round(float(np.var(self.data)), 2)

    def get_std_deviation(self):
        """
        Calculate standard deviation, accurate to two digits after the Decimal separator
        :return:float
        >>> ds2 = DataStatistics2([1, 2, 3, 4])
        >>> ds2.get_std_deviation()
        1.12
        """
        if self.data.size == 0:
            return 0
        return round(float(np.std(self.data)), 2)

    def get_correlation(self):
        """
        Calculate correlation
        :return:float
        >>> ds2 = DataStatistics2([1, 2, 3, 4])
        >>> ds2.get_correlation()
        1.0
        """
        if self.data.size < 2:
            return 1.0
        index = np.arange(len(self.data))
        try:
            corr = np.corrcoef(self.data, index)[0][1]
        except (ValueError, TypeError):
            return 1.0
        if np.isnan(corr):
            return 1.0
        return float(corr)
