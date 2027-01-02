class BigNumCalculator:

    @staticmethod
    def add(num1, num2):
        if isinstance(num1, str) or isinstance(num2, str):
            return str(int(num1) + int(num2))
        return num1 + num2

    @staticmethod
    def subtract(num1, num2):
        if isinstance(num1, str) or isinstance(num2, str):
            return str(int(num1) - int(num2))
        return num1 - num2

    @staticmethod
    def multiply(num1, num2):
        if isinstance(num1, str) or isinstance(num2, str):
            return str(int(num1) * int(num2))
        return num1 * num2
