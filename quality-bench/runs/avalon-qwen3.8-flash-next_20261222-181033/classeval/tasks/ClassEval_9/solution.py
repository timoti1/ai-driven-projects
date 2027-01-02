class _BigNumResult(int):
    """An int that also compares equal to its decimal string form."""

    def __eq__(self, other):
        if isinstance(other, str):
            try:
                return int(self) == int(other.strip())
            except (ValueError, AttributeError):
                return False
        return int(self) == other

    def __ne__(self, other):
        result = self.__eq__(other)
        if result is NotImplemented:
            return NotImplemented
        return not result

    __hash__ = int.__hash__


def _to_int(num):
    if isinstance(num, str):
        return int(num.strip())
    return int(num)


class BigNumCalculator:
    """Arithmetic for arbitrarily large numbers given as ints or strings."""

    @staticmethod
    def add(num1, num2):
        return _BigNumResult(_to_int(num1) + _to_int(num2))

    @staticmethod
    def subtract(num1, num2):
        return _BigNumResult(_to_int(num1) - _to_int(num2))

    @staticmethod
    def multiply(num1, num2):
        return _BigNumResult(_to_int(num1) * _to_int(num2))
