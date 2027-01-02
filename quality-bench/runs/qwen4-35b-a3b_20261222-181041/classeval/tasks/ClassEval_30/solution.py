import numpy as np


class DataStatistics2:
    """
    This is a class for performing data statistics, supporting to get the sum, minimum, maximum, variance, standard deviation, and correlation of a given dataset.
    """

    def __init__(self, data):
        """
        Initialize Data List.
        """
        self.data = np.array(data)

    def get_sum(self):
        """Calculate the sum of data."""
        return float(np.sum(self.data))

    def get_min(self):
        """Calculate the minimum value in the data."""
        return float(np.min(self.data))

    def get_max(self):
        """Calculate the maximum value in the data."""
        return float(np.max(self.data))

    def get_variance(self):
        """Calculate variance, accurate to two digits after the Decimal separator."""
        return round(float(np.var(self.data)), 2)

    def get_std_deviation(self):
        """Calculate standard deviation, accurate to two digits after the Decimal separator."""
        return round(float(np.std(self.data)), 2)

    def get_correlation(self):
        """Calculate correlation of the data with itself."""
        return float(np.corrcoef(self.data, self.data)[0][1])