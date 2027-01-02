from math import pi, fabs
class TriCalculator:
    def __init__(self): pass
    def cos(self, x): return self.taylor(x, 50)
    def factorial(self, a):
        r=1
        for i in range(2,int(a)+1): r*=i
        return r
    def taylor(self, x, n):
        rad=x/180*pi; return sum(((-1)**k)*rad**(2*k)/self.factorial(2*k) for k in range(n+1))
    def sin(self, x):
        rad=x/180*pi; return sum(((-1)**k)*rad**(2*k+1)/self.factorial(2*k+1) for k in range(51))
    def tan(self, x): return self.sin(x)/self.cos(x)
