from collections import Counter
import statistics
class DataStatistics:
    def mean(self, data): return sum(data)/len(data) if data else 0
    def median(self, data): return statistics.median(data)
    def mode(self, data): return Counter(data).most_common(1)[0][0] if data else None
