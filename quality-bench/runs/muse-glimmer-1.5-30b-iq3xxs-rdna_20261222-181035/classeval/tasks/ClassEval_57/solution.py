
import numpy as np
class MetricsCalculator2:
    def __init__(self): pass
    @staticmethod
    def _ap(item):
        seq,total=item; hits=0; prec_sum=0.0
        for idx,v in enumerate(seq,1):
            if v==1: hits+=1; prec_sum+=hits/idx
        return prec_sum/total if total else 0.0
    @staticmethod
    def mrr(data):
        if isinstance(data,tuple):
            seq,total=data
            first=next((i for i,v in enumerate(seq,1) if v==1),None)
            val=1.0/first if first else 0.0
            return val,[val]
        vals=[]
        for seq,total in data:
            first=next((i for i,v in enumerate(seq,1) if v==1),None)
            vals.append(1.0/first if first else 0.0)
        return sum(vals)/len(vals) if vals else 0.0, vals
    @staticmethod
    def map(data):
        if isinstance(data,tuple):
            v=MetricsCalculator2._ap(data); return v,[v]
        vals=[MetricsCalculator2._ap(item) for item in data]
        return sum(vals)/len(vals) if vals else 0.0, vals
