class BigNumCalculator:

    @staticmethod
    def _to_num(value):
        if isinstance(value, str):
            return int(value)
        return value

    @staticmethod
    def add(num1, num2):
        """Add two (possibly big) numbers."""
        return BigNumCalculator._to_num(num1) + BigNumCalculator._to_num(num2)

    @staticmethod
    def subtract(num1, num2):
        """Subtract num2 from num1."""
        return BigNumCalculator._to_num(num1) - BigNumCalculator._to_num(num2)

    @staticmethod
    def multiply(num1, num2):
        """Multiply two (possibly big) numbers."""
        return BigNumCalculator._to_num(num1) * BigNumCalculator._to_num(num2)