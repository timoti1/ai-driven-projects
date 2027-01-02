import math
from itertools import combinations


class CombinationCalculator:
    """Count and generate combinations of the supplied data."""

    def __init__(self, datas):
        self.datas = datas

    @staticmethod
    def count(n, m):
        if m < 0 or m > n:
            return 0
        return math.comb(n, m)

    @staticmethod
    def count_all(n):
        value = (1 << n) - 1 if n >= 0 else 0
        if value > (1 << 63) - 1:
            return float("inf")
        return value

    def select(self, m):
        if m < 0 or m > len(self.datas):
            return []
        result = []
        self._select(0, [None] * m, 0, result)
        return result

    def select_all(self):
        result = []
        for size in range(1, len(self.datas) + 1):
            result.extend(combinations(self.datas, size))
        return [list(item) for item in result]

    def _select(self, dataIndex, resultList, resultIndex, result):
        if resultIndex == len(resultList):
            result.append(list(resultList))
            return
        for index in range(dataIndex, len(self.datas)):
            resultList[resultIndex] = self.datas[index]
            self._select(index + 1, resultList, resultIndex + 1, result)
