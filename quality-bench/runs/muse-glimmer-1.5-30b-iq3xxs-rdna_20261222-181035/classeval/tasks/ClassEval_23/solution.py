
import math
from typing import List
from itertools import combinations
class CombinationCalculator:
    def __init__(self, datas): self.datas=datas
    @staticmethod
    def count(n,m): return math.comb(n,m) if 0<=m<=n else 0
    @staticmethod
    def count_all(n):
        total=sum(math.comb(n,k) for k in range(1,n+1))
        return float('inf') if total>2**63-1 else total
    def select(self,m): return [list(c) for c in combinations(self.datas,m)]
    def select_all(self):
        res=[]
        for m in range(1,len(self.datas)+1): res.extend(self.select(m))
        return res
    def _select(self, dataIndex, resultList, resultIndex, result):
        if resultIndex==len(resultList):
            result.append(list(resultList)); return
        for i in range(dataIndex, len(self.datas)-(len(resultList)-resultIndex)+1):
            resultList[resultIndex]=self.datas[i]
            self._select(i+1, resultList, resultIndex+1, result)
