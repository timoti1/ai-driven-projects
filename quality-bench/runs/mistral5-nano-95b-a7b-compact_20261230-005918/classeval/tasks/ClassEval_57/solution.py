import numpy as np


class MetricsCalculator2:
    """Mean reciprocal rank and mean average precision."""

    @staticmethod
    def _is_single(item):
        return isinstance(item, tuple) and len(item) == 2 and isinstance(item[0], (list, tuple, np.ndarray))

    @staticmethod
    def _ranks(item, first_only):
        labels, total = item
        labels = list(labels)
        if first_only:
            rank = next((i + 1 for i, value in enumerate(labels) if value == 1), None)
            return 1.0 / rank if rank is not None else 0.0
        precision_sum = 0.0
        hits = 0
        for index, value in enumerate(labels):
            if value == 1:
                hits += 1
                precision_sum += hits / (index + 1)
        return precision_sum / total if total else 0.0

    @staticmethod
    def _calculate(data, first_only):
        single = MetricsCalculator2._is_single(data)
        items = [data] if single else data
        values = [MetricsCalculator2._ranks(item, first_only) for item in items]
        mean = sum(values) / len(values) if values else 0.0
        return mean, values

    @staticmethod
    def mrr(data):
        return MetricsCalculator2._calculate(data, True)

    @staticmethod
    def map(data):
        return MetricsCalculator2._calculate(data, False)
