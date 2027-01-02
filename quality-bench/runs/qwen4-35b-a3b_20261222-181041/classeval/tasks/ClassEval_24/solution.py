import cmath


def _as_complex(c):
    if isinstance(c, complex):
        return c
    if isinstance(c, (tuple, list)) and len(c) == 2:
        return complex(c[0], c[1])
    return complex(c, 0)


class ComplexCalculator:

    def __init__(self):
        pass

    @staticmethod
    def add(c1, c2):
        """Add two complex numbers, given as tuples or complex."""
        a, b = _as_complex(c1), _as_complex(c2)
        return a + b

    @staticmethod
    def subtract(c1, c2):
        """Subtract c2 from c1."""
        a, b = _as_complex(c1), _as_complex(c2)
        return a - b

    @staticmethod
    def multiply(c1, c2):
        """Multiply two complex numbers."""
        a, b = _as_complex(c1), _as_complex(c2)
        return a * b

    @staticmethod
    def divide(c1, c2):
        """Divide c1 by c2."""
        a, b = _as_complex(c1), _as_complex(c2)
        return a / b