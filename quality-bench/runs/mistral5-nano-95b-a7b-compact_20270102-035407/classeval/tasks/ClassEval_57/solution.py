import numpy as np


class MetricsCalculator2:
    @staticmethod
    def _items(data):
        if isinstance(data, tuple):
            return [data]
        return data

    @staticmethod
    def mrr(data):
        reciprocal_ranks = []
        for labels, _ in MetricsCalculator2._items(data):
            rank = next((i + 1 for i, label in enumerate(labels) if label == 1), None)
            reciprocal_ranks.append(1 / rank if rank is not None else 0.0)
        average = sum(reciprocal_ranks) / len(reciprocal_ranks) if reciprocal_ranks else 0.0
        return average, reciprocal_ranks

    @staticmethod
    def map(data):
        average_precisions = []
        for labels, ground_truth in MetricsCalculator2._items(data):
            precision_sum = 0.0
            hits = 0
            for i, label in enumerate(labels):
                if label == 1:
                    hits += 1
                    precision_sum += hits / (i + 1)
            average_precisions.append(precision_sum / ground_truth if ground_truth else 0.0)
        average = sum(average_precisions) / len(average_precisions) if average_precisions else 0.0
        return average, average_precisions
