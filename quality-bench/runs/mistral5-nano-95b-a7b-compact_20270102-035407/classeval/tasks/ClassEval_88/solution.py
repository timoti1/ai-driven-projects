from math import pi, fabs


class TriCalculator:
    def __init__(self):
        pass

    def cos(self, x):
        return round(self.taylor(x, 50), 10)

    def factorial(self, a):
        result = 1
        for value in range(2, a + 1):
            result *= value
        return result

    def taylor(self, x, n):
        radians = x / 180 * pi
        term = 1.0
        result = term
        for k in range(1, n + 1):
            term *= -radians * radians / ((2 * k - 1) * (2 * k))
            result += term
        return result

    def sin(self, x):
        radians = x / 180 * pi
        term = radians
        result = term
        for k in range(1, 51):
            term *= -radians * radians / ((2 * k) * (2 * k + 1))
            result += term
        return round(result, 10)

    def tan(self, x):
        return self.sin(x) / self.cos(x)
