import numpy as np


class MetricsCalculator2:
    """
    The class provides to calculate Mean Reciprocal Rank (MRR) and Mean Average Precision (MAP) based on input data, where MRR measures the ranking quality and MAP measures the average precision.
    """

    def __init__(self):
        pass

    @staticmethod
    def _reciprocal_rank(result):
        for i, r in enumerate(result):
            if r == 1:
                return 1.0 / (i + 1)
        return 0.0

    @staticmethod
    def _average_precision(result, ground_truth_num):
        score = 0.0
        hits = 0
        for i, r in enumerate(result):
            if r == 1:
                hits += 1
                score += hits / (i + 1)
        if ground_truth_num == 0:
            return 0.0
        return score / ground_truth_num

    @staticmethod
    def mrr(data):
        """
        Compute the MRR of the input data.
        """
        if isinstance(data, tuple):
            value = MetricsCalculator2._reciprocal_rank(data[0])
            return value, [value]
        values = [MetricsCalculator2._reciprocal_rank(result) for result, _ in data]
        if not values:
            return 0.0, []
        return sum(values) / len(values), values

    @staticmethod
    def map(data):
        """
        Compute the MAP of the input data.
        """
        if isinstance(data, tuple):
            value = MetricsCalculator2._average_precision(data[0], data[1])
            return value, [value]
        values = [
            MetricsCalculator2._average_precision(result, n) for result, n in data
        ]
        if not values:
            return 0.0, []
        return sum(values) / len(values), values