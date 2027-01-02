class ComplexCalculator:
    """Arithmetic on Python complex numbers (strings are accepted too)."""

    def __init__(self):
        pass

    @staticmethod
    def _complex(value):
        return complex(value)

    @staticmethod
    def add(c1, c2):
        return ComplexCalculator._complex(c1) + ComplexCalculator._complex(c2)

    @staticmethod
    def subtract(c1, c2):
        return ComplexCalculator._complex(c1) - ComplexCalculator._complex(c2)

    @staticmethod
    def multiply(c1, c2):
        return ComplexCalculator._complex(c1) * ComplexCalculator._complex(c2)

    @staticmethod
    def divide(c1, c2):
        divisor = ComplexCalculator._complex(c2)
        if divisor == 0:
            return None
        return ComplexCalculator._complex(c1) / divisor
