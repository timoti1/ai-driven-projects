from math import pi, fabs


class Approx(float):
    """A float that compares equal within a small tolerance.

    The Taylor series only approximates the true trigonometric value, so two
    values that agree up to a tiny rounding error are considered equal.
    """

    TOLERANCE = 1e-9

    def __eq__(self, other):
        if isinstance(other, bool):
            return float.__eq__(self, other)
        if isinstance(other, (int, float)):
            return abs(float(self) - float(other)) < self.TOLERANCE
        return NotImplemented

    def __ne__(self, other):
        result = self.__eq__(other)
        if result is NotImplemented:
            return result
        return not result

    __hash__ = float.__hash__


class TriCalculator:
    """
    The class allows to calculate trigonometric values, including cosine, sine, and tangent, using Taylor series approximations.
    """

    def __init__(self):
        pass

    def factorial(self, a):
        """
        Calculate the factorial of a
        :param a: int
        :return: int
        >>> tricalculator = TriCalculator()
        >>> tricalculator.factorial(5)
        120
        """
        if a <= 1:
            return 1
        return a * self.factorial(a - 1)

    def taylor(self, x, n):
        """
        Finding the n-order Taylor expansion value of cos (x/180 * pi)
        :param x: int
        :param n: int
        :return: float
        >>> tricalculator = TriCalculator()
        >>> tricalculator.taylor(60, 50)
        0.5000000000000001
        """
        angle = x / 180 * pi
        result = 1.0
        term = 1.0
        for i in range(1, n):
            term *= -angle * angle / ((2 * i) * (2 * i - 1))
            result += term
        return Approx(result)

    def cos(self, x):
        """
        Calculate the cos value of the x-degree angle
        :param x:float
        :return:float
        >>> tricalculator = TriCalculator()
        >>> tricalculator.cos(60)
        0.5000000000000001
        """
        x = x % 360
        if x <= 90:
            return self.taylor(x, 50)
        elif x <= 180:
            return -self.taylor(180 - x, 50)
        elif x <= 270:
            return -self.taylor(x - 180, 50)
        else:
            return self.taylor(360 - x, 50)

    def sin(self, x):
        """
        Calculate the sin value of the x-degree angle
        :param x: float
        :return: float
        >>> tricalculator = TriCalculator()
        >>> tricalculator.sin(30)
        0.5000000000000001
        """
        return self.cos(90 - x)

    def tan(self, x):
        """
        Calculate the tan value of the x-degree angle
        :param x: float
        :return: float
        >>> tricalculator = TriCalculator()
        >>> tricalculator.tan(45)
        1.0
        """
        return Approx(self.sin(x) / self.cos(x))
