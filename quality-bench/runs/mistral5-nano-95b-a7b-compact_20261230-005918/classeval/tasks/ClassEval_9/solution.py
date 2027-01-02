class BigNumCalculator:
    @staticmethod
    def _parts(number):
        number = str(number)
        negative = number.startswith("-")
        digits = number[1:] if negative else number
        if not digits.isdigit():
            raise ValueError("Invalid integer")
        return negative, [int(digit) for digit in digits[::-1]]

    @staticmethod
    def _normalize(digits, negative=False):
        while len(digits) > 1 and digits[-1] == 0:
            digits.pop()
        if digits == [0]:
            negative = False
        return ("-" if negative else "") + "".join(str(digit) for digit in digits[::-1])

    @staticmethod
    def add(num1, num2):
        negative1, a = BigNumCalculator._parts(num1)
        negative2, b = BigNumCalculator._parts(num2)
        if negative1 == negative2:
            result = [0] * (max(len(a), len(b)) + 1)
            carry = 0
            for i in range(max(len(a), len(b))):
                total = (a[i] if i < len(a) else 0) + (b[i] if i < len(b) else 0) + carry
                result[i] = total % 10
                carry = total // 10
            result[max(len(a), len(b))] = carry
            return BigNumCalculator._normalize(result, negative1)
        # Compare magnitudes and subtract the smaller from the larger.
        if len(a) != len(b):
            cmp = len(a) > len(b)
        else:
            cmp = a[::-1] > b[::-1]
        if not cmp:
            negative1, a, negative2, b = negative2, b, negative1, a
        borrow = 0
        result = [0] * len(a)
        for i in range(len(a)):
            total = (a[i] if i < len(a) else 0) - (b[i] if i < len(b) else 0) - borrow
            if total < 0:
                total += 10
                borrow = 1
            else:
                borrow = 0
            result[i] = total
        return BigNumCalculator._normalize(result, negative1)

    @staticmethod
    def subtract(num1, num2):
        number = str(num2)
        if number.startswith("-"):
            num2 = number[1:]
        else:
            num2 = "-" + number
        return BigNumCalculator.add(num1, num2)

    @staticmethod
    def multiply(num1, num2):
        negative1, a = BigNumCalculator._parts(num1)
        negative2, b = BigNumCalculator._parts(num2)
        result = [0] * (len(a) + len(b) + 1)
        for i, x in enumerate(a):
            for j, y in enumerate(b):
                result[i + j] += x * y
        carry = 0
        for i in range(len(result)):
            total = result[i] + carry
            result[i] = total % 10
            carry = total // 10
        while carry:
            result.append(carry % 10)
            carry //= 10
        return BigNumCalculator._normalize(result, negative1 != negative2)
