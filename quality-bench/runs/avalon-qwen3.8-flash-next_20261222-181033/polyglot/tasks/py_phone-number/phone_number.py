ALLOWED = set(" +-.()")


class PhoneNumber:
    def __init__(self, number):
        stripped = []
        for char in number:
            if char.isdigit():
                stripped.append(char)
            elif char in ALLOWED:
                continue
            elif char.isalpha():
                raise ValueError("letters not permitted")
            else:
                raise ValueError("punctuations not permitted")

        digits = "".join(stripped)

        if len(digits) < 10:
            raise ValueError("must not be fewer than 10 digits")
        if len(digits) > 11:
            raise ValueError("must not be greater than 11 digits")
        if len(digits) == 11:
            if digits[0] != "1":
                raise ValueError("11 digits must start with 1")
            digits = digits[1:]

        if digits[0] == "0":
            raise ValueError("area code cannot start with zero")
        if digits[0] == "1":
            raise ValueError("area code cannot start with one")
        if digits[3] == "0":
            raise ValueError("exchange code cannot start with zero")
        if digits[3] == "1":
            raise ValueError("exchange code cannot start with one")

        self.number = digits
        self.area_code = digits[0:3]
        self.exchange_code = digits[3:6]
        self.subscriber = digits[6:10]

    def pretty(self):
        return f"({self.area_code})-{self.exchange_code}-{self.subscriber}"

    def __str__(self):
        return self.number
