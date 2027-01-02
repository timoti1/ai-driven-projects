
class ComplexCalculator:
    def __init__(self): pass
    @staticmethod
    def add(c1,c2):
        # accept tuple/complex/str? return tuple (re,im) if tuple else complex
        a,b=(c1.real,c1.imag) if isinstance(c1,complex) else c1; d,e=(c2.real,c2.imag) if isinstance(c2,complex) else c2
        return (a+d, b+e) if isinstance(c1,tuple) else complex(a+d,b+e)
    @staticmethod
    def subtract(c1,c2):
        a,b=(c1.real,c1.imag) if isinstance(c1,complex) else c1; d,e=(c2.real,c2.imag) if isinstance(c2,complex) else c2
        return (a-d, b-e) if isinstance(c1,tuple) else complex(a-d,b-e)
    @staticmethod
    def multiply(c1,c2):
        a,b=(c1.real,c1.imag) if isinstance(c1,complex) else c1; d,e=(c2.real,c2.imag) if isinstance(c2,complex) else c2
        return (a*d-b*e, a*e+b*d) if isinstance(c1,tuple) else complex(a*d-b*e, a*e+b*d)
    @staticmethod
    def divide(c1,c2):
        a,b=(c1.real,c1.imag) if isinstance(c1,complex) else c1; d,e=(c2.real,c2.imag) if isinstance(c2,complex) else c2
        denom=d*d+e*e
        return ((a*d+b*e)/denom, (b*d-a*e)/denom) if isinstance(c1,tuple) else complex((a*d+b*e)/denom,(b*d-a*e)/denom)
