import numpy as np


class MetricsCalculator2:
    """
    The class provides to calculate Mean Reciprocal Rank (MRR) and Mean Average Precision (MAP) based on input data, where MRR measures the ranking quality and MAP measures the average precision.
    """

    def __init__(self):
        pass

    @staticmethod
    def _as_list(data):
        """Normalise the input into a list of (actual result, ground truth num) pairs."""
        if isinstance(data, tuple):
            return [data]
        if isinstance(data, list):
            if len(data) == 0:
                return []
            if isinstance(data[0], tuple):
                return data
            # a plain list of 0/1 values without ground truth information
            return [(data, sum(data) if sum(data) else len(data))]
        return [data]

    @staticmethod
    def mrr(data):
        """
        compute the MRR of the input data. MRR is a widely used evaluation index. It is the mean of reciprocal rank.
        :param data: the data must be a tuple, list 0,1,eg.([1,0,...],5).  In each tuple (actual result,ground truth num),ground truth num is the total ground num.
         ([1,0,...],5),
        or list of tuple eg. [([1,0,1,...],5),([1,0,...],6),([0,0,...],5)].
        1 stands for a correct answer, 0 stands for a wrong answer.
        :return: if input data is list, return the recall of this list. if the input data is list of list, return the
        average recall on all list. The second return value is a list of precision for each input.
        >>> MetricsCalculator2.mrr(([1, 0, 1, 0], 4))
        1.0, [1.0]
        >>> MetricsCalculator2.mrr([([1, 0, 1, 0], 4), ([0, 1, 0, 1], 4)])
        0.75, [1.0, 0.5]
        """
        items = MetricsCalculator2._as_list(data)
        if not items:
            return 0.0, []
        reciprocal_ranks = []
        for results, _ground_truth in items:
            rr = 0.0
            for index, value in enumerate(results):
                if value == 1:
                    rr = 1.0 / (index + 1)
                    break
            reciprocal_ranks.append(rr)
        return sum(reciprocal_ranks) / len(reciprocal_ranks), reciprocal_ranks

    @staticmethod
    def map(data):
        """
        compute the MAP of the input data. MAP is a widely used evaluation index. It is the mean of AP (average precision).
        :param data: the data must be a tuple, list 0,1,eg.([1,0,...],5).  In each tuple (actual result,ground truth num),ground truth num is the total ground num.
         ([1,0,...],5),
        or list of tuple eg. [([1,0,1,...],5),([1,0,...],6),([0,0,...],5)].
        1 stands for a correct answer, 0 stands for a wrong answer.
        :return: if input data is list, return the recall of this list. if the input data is list of list, return the
        average recall on all list. The second return value is a list of precision for each input.
        >>> MetricsCalculator2.map(([1, 0, 1, 0], 4))
        0.41666666666666663, [0.41666666666666663]
        >>> MetricsCalculator2.map([([1, 0, 1, 0], 4), ([0, 1, 0, 1], 4)])
        0.3333333333333333, [0.41666666666666663, 0.25]
        """
        items = MetricsCalculator2._as_list(data)
        if not items:
            return 0.0, []
        average_precisions = []
        for results, ground_truth in items:
            hit = 0
            total = 0.0
            for index, value in enumerate(results):
                if value == 1:
                    hit += 1
                    total += hit / (index + 1)
            if ground_truth:
                average_precisions.append(total / ground_truth)
            else:
                average_precisions.append(0.0)
        return sum(average_precisions) / len(average_precisions), average_precisions
