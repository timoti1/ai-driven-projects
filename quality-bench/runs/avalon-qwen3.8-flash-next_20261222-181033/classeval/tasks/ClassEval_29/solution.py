from collections import Counter
import statistics


class DataStatistics:
    """Basic statistics helpers: mean, median and mode."""

    def mean(self, data):
        """Return the arithmetic mean of the given data."""
        values = list(data)
        if not values:
            return 0
        return sum(values) / len(values)

    def median(self, data):
        """Return the median of the given data."""
        values = list(data)
        if not values:
            return 0
        return statistics.median(values)

    def mode(self, data):
        """Return the most common value of the given data."""
        values = list(data)
        if not values:
            return None
        counter = Counter(values)
        most = counter.most_common(1)
        if not most:
            return None
        return most[0][0]
