import numpy as np


class DataStatistics2:
    def __init__(self, data):
        self.data = np.array(data)

    def get_sum(self):
        return self.data.sum()

    def get_min(self):
        return self.data.min()

    def get_max(self):
        return self.data.max()

    def get_variance(self):
        return round(float(self.data.var()), 2)

    def get_std_deviation(self):
        return round(float(self.data.std()), 2)

    def get_correlation(self):
        if self.data.ndim == 1:
            return 1.0
        correlation = np.corrcoef(self.data)
        return float(correlation[0, 1])
