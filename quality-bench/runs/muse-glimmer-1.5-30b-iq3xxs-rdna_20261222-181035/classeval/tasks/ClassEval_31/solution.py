
import math
class DataStatistics4:
    @staticmethod
    def correlation_coefficient(data1, data2):
        n=len(data1); m1=sum(data1)/n; m2=sum(data2)/n
        num=sum((a-m1)*(b-m2) for a,b in zip(data1,data2))
        den=math.sqrt(sum((a-m1)**2 for a in data1)*sum((b-m2)**2 for b in data2))
        return num/den if den else 0.0
    @staticmethod
    def skewness(data):
        n=len(data); mean=sum(data)/n
        m2=sum((x-mean)**2 for x in data)/n; m3=sum((x-mean)**3 for x in data)/n
        return m3/(m2**1.5) if m2 else 0.0
    @staticmethod
    def kurtosis(data):
        n=len(data); mean=sum(data)/n
        m2=sum((x-mean)**2 for x in data)/n; m4=sum((x-mean)**4 for x in data)/n
        return m4/(m2**2)-3 if m2 else 0.0
    @staticmethod
    def pdf(data, mu, sigma):
        return [ (1/(sigma*math.sqrt(2*math.pi)))*math.exp(-0.5*((x-mu)/sigma)**2) for x in data]
