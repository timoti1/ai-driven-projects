class PhoneNumber:
    def __init__(self,number):
        digits="".join(ch for ch in number if ch.isdigit())
        if len(digits)==11 and digits[0]=='1': digits=digits[1:]
        elif len(digits)!=10: raise ValueError("invalid")
        self._digits=digits
    def __str__(self):
        d=self._digits
        return f"({d[:3]}) {d[3:6]}-{d[6:]}"
