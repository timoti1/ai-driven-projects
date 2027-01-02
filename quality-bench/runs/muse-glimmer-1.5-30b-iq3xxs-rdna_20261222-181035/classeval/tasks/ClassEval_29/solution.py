
from collections import Counter
class DataStatistics:
    def mean(self, data): return sum(data)/len(data) if data else 0
    def median(self, data):
        s=sorted(data); n=len(s)
        if n==0: return 0
        return s[n//2] if n%2 else (s[n//2-1]+s[n//2])/2
    def mode(self, data):
        if not data: return None
        return Counter(data).most_common(1)[0][0]
