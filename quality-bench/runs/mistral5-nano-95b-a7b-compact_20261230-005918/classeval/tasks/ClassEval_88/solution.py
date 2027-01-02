from math import pi


class TriCalculator:
    """Trigonometric functions using Taylor series for degree inputs."""

    def __init__(self):
        pass

    def factorial(self, a):
        result = 1
        for value in range(2, a + 1):
            result *= value
        return result

    def taylor(self, x, n):
        angle = x / 180 * pi
        angle_squared = angle * angle
        term = 1.0
        result = 1.0
        for order in range(1, n + 1):
            term *= -angle_squared / ((2 * order - 1) * (2 * order))
            result += term
        return result

    def _sin_taylor(self, x, n=50):
        angle = x / 180 * pi
        angle_squared = angle * angle
        term = angle
        result = angle
        for order in range(1, n + 1):
            term *= -angle_squared / ((2 * order) * (2 * order + 1))
            result += term
        return result

    def cos(self, x):
        return round(self.taylor(x, 50), 10)

    def sin(self, x):
        return round(self._sin_taylor(x), 10)

    def tan(self, x):
        cosine = self.cos(x)
        if cosine == 0:
            return None
        return round(self.sin(x) / cosine, 10)
