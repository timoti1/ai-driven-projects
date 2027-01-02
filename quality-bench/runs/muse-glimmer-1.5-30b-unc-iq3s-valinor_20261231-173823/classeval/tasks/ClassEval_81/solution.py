import math
from collections import Counter
class Statistics3:
    @staticmethod
    def median(data): return float(sorted(data)[len(data)//2]) if len(data)%2 else (sorted(data)[len(data)//2-1]+sorted(data)[len(data)//2])/2
    @staticmethod
    def mode(data): return [k for k,v in Counter(data).items() if v==max(Counter(data).values())]
    @staticmethod
    def correlation(x, y):
        mx=sum(x)/len(x); my=sum(y)/len(y)
        num=sum((a-mx)*(b-my) for a,b in zip(x,y)); den=math.sqrt(sum((a-mx)**2 for a in x)*sum((b-my)**2 for b in y))
        return num/den if den else 0.0
    @staticmethod
    def mean(data): return sum(data)/len(data)
    @staticmethod
    def correlation_matrix(data): return [[Statistics3.correlation(r1,r2) for r2 in data] for r1 in data]
    @staticmethod
    def standard_deviation(data):
        m=Statistics3.mean(data); return math.sqrt(sum((x-m)**2 for x in data)/len(data))
    @staticmethod
    def z_score(data):
        m=Statistics3.mean(data); sd=Statistics3.standard_deviation(data)
        return [(x-m)/sd if sd else 0.0 for x in data]
