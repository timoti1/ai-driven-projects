import numpy as np
class MetricsCalculator2:
    def __init__(self): pass
    @staticmethod
    def _single(data):
        # data: ([0/1...], total_ground_truth?) For mrr/map examples: first relevant at pos1 (1-indexed 1) => reciprocal 1.0 ; second example ([1,0,1,0],4) and ([0,1,0,1],4): mrr values? average reciprocal rank: first 1, second 1/2 => avg 0.75 matches. map: AP for first: precisions at hits: 1/1=1, 2/3=0.666 => AP = (1+0.666)/? total ground? If divide by total hits in list (2) =>0.833 not 0.416. Divide by ground truth num 4: (1+0.666)/4=0.4167 matches! Second: hits at 2,4 precisions 0.5,0.5 sum/4=0.25 matches.
        arr, total=data
        return arr,total
    @staticmethod
    def mrr(data):
        if isinstance(data, tuple): items=[data]
        else: items=data
        vals=[]
        for arr,total in items:
            rank=next((i+1 for i,v in enumerate(arr) if v==1), None)
            vals.append(1/rank if rank else 0.0)
        return (sum(vals)/len(vals) if vals else 0.0, vals)
    @staticmethod
    def map(data):
        if isinstance(data, tuple): items=[data]
        else: items=data
        vals=[]
        for arr,total in items:
            s=0.0; hits=0
            for i,v in enumerate(arr):
                if v==1: hits+=1; s+=hits/(i+1)
            vals.append(s/total if total else 0.0)
        return (sum(vals)/len(vals) if vals else 0.0, vals)
