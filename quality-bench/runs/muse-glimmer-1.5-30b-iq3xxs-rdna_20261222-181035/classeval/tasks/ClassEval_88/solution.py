
from math import pi, fabs
class TriCalculator:
    def __init__(self): pass
    def cos(self,x): return self.taylor(x,50)
    def factorial(self,a):
        r=1
        for i in range(2,a+1): r*=i
        return r
    def taylor(self,x,n):
        rad=x*pi/180; total=0.0
        for k in range(n+1):
            total+=((-1)**k)*(rad**(2*k))/self.factorial(2*k)
        return total
    def sin(self,x): return self._sin_taylor(x,50)
    def _sin_taylor(self,x,n):
        rad=x*pi/180; total=0.0
        for k in range(n+1): total+=((-1)**k)*(rad**(2*k+1))/self.factorial(2*k+1)
        return total
    def tan(self,x): return self.sin(x)/self.cos(x)
