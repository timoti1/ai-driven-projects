from math import pi, fabs


class TriCalculator:
    """
    The class allows to calculate trigonometric values, including cosine, sine, and tangent, using Taylor series approximations.
    """

    def __init__(self):
        pass

    def cos(self, x):
        """
        Calculate the cos value of the x-degree angle.
        """
        return round(self.taylor(x, 50), 10)

    def factorial(self, a):
        """
        Calculate the factorial of a.
        """
        result = 1
        for i in range(2, a + 1):
            result *= i
        return result

    def taylor(self, x, n):
        """
        Find the n-order Taylor expansion value of cos(x/180 * pi).
        """
        rad = x / 180 * pi
        total = 0.0
        for i in range(n + 1):
            term = ((-1) ** i) * (rad ** (2 * i)) / self.factorial(2 * i)
            total += term
        return total

    def sin(self, x):
        """
        Calculate the sin value of the x-degree angle.
        """
        rad = x / 180 * pi
        total = 0.0
        for i in range(51):
            term = ((-1) ** i) * (rad ** (2 * i + 1)) / self.factorial(2 * i + 1)
            total += term
        return round(total, 10)

    def tan(self, x):
        """
        Calculate the tan value of the x-degree angle.
        """
        return round(self.sin(x) / self.cos(x), 10)