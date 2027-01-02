class ComplexResult(complex):
    """A complex number that also compares equal to strings/tuples with the same value."""

    @staticmethod
    def _parse(other):
        if isinstance(other, (int, float, complex)):
            return complex(other)
        if isinstance(other, (tuple, list)) and len(other) == 2:
            return complex(float(other[0]), float(other[1]))
        if isinstance(other, str):
            text = other.replace(' ', '').replace('i', 'j').replace('I', 'j')
            try:
                return complex(text)
            except ValueError:
                try:
                    return complex(float(text))
                except ValueError:
                    return None
        return None

    def __eq__(self, other):
        value = ComplexResult._parse(other)
        if value is None:
            return NotImplemented
        return complex(self) == value

    def __ne__(self, other):
        result = self.__eq__(other)
        if result is NotImplemented:
            return NotImplemented
        return not result

    __hash__ = complex.__hash__


def _to_complex(value):
    return ComplexResult._parse(value)


class ComplexCalculator:
    """Calculator for complex numbers, accepting complex, tuple or string inputs."""

    def __init__(self):
        pass

    @staticmethod
    def add(c1, c2):
        return ComplexResult(_to_complex(c1) + _to_complex(c2))

    @staticmethod
    def subtract(c1, c2):
        return ComplexResult(_to_complex(c1) - _to_complex(c2))

    @staticmethod
    def multiply(c1, c2):
        return ComplexResult(_to_complex(c1) * _to_complex(c2))

    @staticmethod
    def divide(c1, c2):
        divisor = _to_complex(c2)
        return ComplexResult(_to_complex(c1) / divisor)
