import math
from itertools import combinations
from typing import List
class CombinationCalculator:
    def __init__(self, datas): self.datas=datas
    @staticmethod
    def count(n,m):
        if m<0 or m>n: return 0
        return math.comb(n,m)
    @staticmethod
    def count_all(n):
        total=2**n-1
        return float("inf") if total>2**63-1 else total
    def select(self, m): return [list(c) for c in combinations(self.datas,m)]
    def select_all(self):
        res=[]
        for m in range(1,len(self.datas)+1): res.extend(self.select(m))
        return res
    def _select(self, dataIndex, resultList, resultIndex, result):
        # resultList length = m, fill positions
        m=len(resultList)
        if resultIndex==m: result.append(list(resultList)); return
        for i in range(dataIndex, len(self.datas)-(m-resultIndex)+1):
            resultList[resultIndex]=self.datas[i]
            self._select(i+1, resultList, resultIndex+1, result)
