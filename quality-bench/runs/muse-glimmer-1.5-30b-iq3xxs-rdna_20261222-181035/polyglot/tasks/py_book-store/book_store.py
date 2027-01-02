
from functools import lru_cache
PRICE={2:12.8,3:24.0,4:51.2,5:60.0,1:8.0}
def total(basket):
    from collections import Counter
    c=Counter(basket)
    counts=tuple(sorted(c.values(), reverse=True))
    @lru_cache(maxsize=None)
    def dp(t):
        if not t or all(v==0 for v in t): return 0.0
        # take k distinct: k = min positive count, try k from 5 down to 1? Actually try all feasible k
        maxk=min(5, sum(1 for v in t if v>0))
        best=float('inf')
        for k in range(1, maxk+1):
            # choose k books with largest counts (greedy optimal? need try combinations? Use counts sorted, decrement first k positive)
            nt=list(t)
            idx=0; cnt=0
            for i,v in enumerate(nt):
                if v>0 and cnt<k:
                    nt[i]-=1; cnt+=1
            nt=tuple(sorted(nt, reverse=True))
            val=PRICE[k]+dp(nt)
            if val<best: best=val
        return best
    return round(dp(counts),2)
