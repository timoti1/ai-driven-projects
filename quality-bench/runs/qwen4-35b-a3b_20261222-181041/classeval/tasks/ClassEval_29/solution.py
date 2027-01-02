from collections import Counter


class DataStatistics:

    def mean(self, data):
        """Return the mean of the data."""
        if not data:
            return None
        return sum(data) / len(data)

    def median(self, data):
        """Return the median of the data."""
        if not data:
            return None
        sorted_data = sorted(data)
        n = len(sorted_data)
        mid = n // 2
        if n % 2 == 1:
            return sorted_data[mid]
        return (sorted_data[mid - 1] + sorted_data[mid]) / 2

    def mode(self, data):
        """Return the most common value of the data."""
        if not data:
            return None
        return Counter(data).most_common(1)[0][0]