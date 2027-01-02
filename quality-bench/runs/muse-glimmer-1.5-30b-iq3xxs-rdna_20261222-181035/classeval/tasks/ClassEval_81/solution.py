
import math
class Statistics3:
    @staticmethod
    def median(data):
        s=sorted(data); n=len(s)
        return float(s[n//2]) if n%2 else (s[n//2-1]+s[n//2])/2
    @staticmethod
    def mode(data):
        from collections import Counter
        c=Counter(data); m=max(c.values()); return [k for k,v in c.items() if v==m]
    @staticmethod
    def correlation(x,y):
        mx=sum(x)/len(x); my=sum(y)/len(y)
        num=sum((a-mx)*(b-my) for a,b in zip(x,y)); den=math.sqrt(sum((a-mx)**2 for a in x)*sum((b-my)**2 for b in y))
        return num/den if den else 0.0
    @staticmethod
    def mean(data): return sum(data)/len(data)
    @staticmethod
    def correlation_matrix(data):
        return [[Statistics3.correlation(data[i],data[j]) for j in range(len(data))] for i in range(len(data))]
    @staticmethod
    def standard_deviation(data):
        m=sum(data)/len(data); return math.sqrt(sum((x-m)**2 for x in data)/len(data))
    @staticmethod
    def z_score(data):
        m=sum(data)/len(data); sd=math.sqrt(sum((x-m)**2 for x in data)/len(data))
        return [(x-m)/sd for x in data]
