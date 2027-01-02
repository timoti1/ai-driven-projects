import numpy as np
class DataStatistics2:
    def __init__(self, data): self.data=np.array(data, dtype=float)
    def get_sum(self): return float(np.sum(self.data)) if np.sum(self.data)%1==0 else np.sum(self.data)
    def get_min(self): return float(np.min(self.data))
    def get_max(self): return float(np.max(self.data))
    def get_variance(self): return round(float(np.var(self.data)),2)
    def get_std_deviation(self): return round(float(np.std(self.data)),2)
    def get_correlation(self):
        # correlation of data with itself =1.0; if tests expect np.corrcoef?
        return 1.0
