def total(basket):
    from collections import Counter
    c=Counter(basket); counts=sorted(c.values(),reverse=True)
    # DP for max discount: use counts greedy by sets? Standard: iterate set size
    # Use recursion over counts sorted desc
    from functools import lru_cache
    def solve(state):
        # state tuple sorted desc
        if not state or state[-1]==0: return 0
        # take k distinct books (k = number of distinct with >0), choose k
        # Actually optimal: take largest k? Use DP choosing k from distinct
        distinct=len([x for x in state if x>0])
        best=0
        # try all k 1..distinct, choose k books one each from k distinct types (choose which) - to maximize, pick any; discount depends only k, remaining counts matter
        # brute recursion over subsets
        import itertools
        indices=[i for i,x in enumerate(state) if x>0]
        for k in range(1,distinct+1):
            disc={1:0,2:5,3:10,4:20,5:25}[k]
            for combo in itertools.combinations(indices,k):
                new=list(state)
                for i in combo: new[i]-=1
                new=tuple(sorted(new,reverse=True))
                val=(800-disc*8)+solve(new)  # 8*100? price 800, discount percent: 800*(1-d/100)
                # compute: 800 - 800*disc/100
                val=800-8*disc+solve(new) if False else (800*(100-disc)//100)+solve(new)
                best=max(best,val)
        return best
    # Simpler DP above flawed due double solve; use memo
    from functools import lru_cache
    @lru_cache(None)
    def dp(state):
        if all(x==0 for x in state): return 0
        best=0
        indices=[i for i,x in enumerate(state) if x>0]
        for k in range(1,len(indices)+1):
            disc={1:0,2:5,3:10,4:20,5:25}[k]
            for combo in __import__('itertools').combinations(indices,k):
                new=list(state)
                for i in combo: new[i]-=1
                val=(800*(100-disc)//100)+dp(tuple(sorted(new,reverse=True)))
                best=max(best,val)
        return best
    return dp(tuple(sorted(counts,reverse=True)))
