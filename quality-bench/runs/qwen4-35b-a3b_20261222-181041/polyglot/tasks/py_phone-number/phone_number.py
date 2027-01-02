import re


class PhoneNumber:
    def __init__(self, number):
        cleaned = number.strip()
        if re.search(r"[a-zA-Z]", cleaned):
            raise ValueError("letters not permitted")
        if re.search(r"[^0-9+()\-. ]", cleaned):
            raise ValueError("punctuations not permitted")
        digits = re.sub(r"[()\-. ]", "", cleaned)
        if digits.startswith("+"):
            digits = digits[1:]
        if len(digits) < 10:
            raise ValueError("must not be fewer than 10 digits")
        if len(digits) > 11:
            raise ValueError("must not be greater than 11 digits")
        if len(digits) == 11:
            if digits[0] != "1":
                raise ValueError("11 digits must start with 1")
            digits = digits[1:]
        if digits[0] in "01":
            raise ValueError("area code cannot start with one" if digits[0] == "1"
                             else "area code cannot start with zero")
        if digits[3] in "01":
            raise ValueError("exchange code cannot start with one" if digits[3] == "1"
                             else "exchange code cannot start with zero")
        self._number = digits

    @property
    def number(self):
        return self._number

    def __str__(self):
        return self._number

    @property
    def area_code(self):
        return self._number[:3]

    @property
    def exchange_code(self):
        return self._number[3:6]

    @property
    def subscriber_number(self):
        return self._number[6:]

    @property
    def local(self):
        return self._number[3:]

    def formatted(self):
        return f"({self._number[:3]}) {self._number[3:6]}-{self._number[6:]}"

    def area_code_formatted(self):
        return self._number[:3]