
class PhoneNumber:
    def __init__(self, number):
        # check letters
        if any(c.isalpha() for c in number): raise ValueError("letters not permitted")
        digits=''.join(c for c in number if c.isdigit())
        # punctuation check: allowed chars digits, space, - . ( ) + ; if other punctuation present?
        for c in number:
            if not (c.isdigit() or c in ' -().+'): raise ValueError("punctuations not permitted")
        if len(digits)<10: raise ValueError("must not be fewer than 10 digits")
        if len(digits)>11: raise ValueError("must not be greater than 11 digits")
        if len(digits)==11 and digits[0]!='1': raise ValueError("11 digits must start with 1")
        if len(digits)==11: digits=digits[1:]
        if digits[0]=='0': raise ValueError("area code cannot start with zero")
        if digits[0]=='1': raise ValueError("area code cannot start with one")
        if digits[3]=='0': raise ValueError("exchange code cannot start with zero")
        if digits[3]=='1': raise ValueError("exchange code cannot start with one")
        self.number=digits
        self.area_code=digits[:3]; self.exchange_code=digits[3:6]; self.subscriber_number=digits[6:]
    def __str__(self): return f"({self.area_code}) {self.exchange_code}-{self.subscriber_number}"
    def pretty(self): return str(self)
