class NumberWordFormatter:
    """Convert numeric values to uppercase English financial wording."""

    def __init__(self):
        self.NUMBER = ["", "ONE", "TWO", "THREE", "FOUR", "FIVE", "SIX", "SEVEN", "EIGHT", "NINE"]
        self.NUMBER_TEEN = ["TEN", "ELEVEN", "TWELVE", "THIRTEEN", "FOURTEEN", "FIFTEEN", "SIXTEEN", "SEVENTEEN", "EIGHTEEN", "NINETEEN"]
        self.NUMBER_TEN = ["TEN", "TWENTY", "THIRTY", "FORTY", "FIFTY", "SIXTY", "SEVENTY", "EIGHTY", "NINETY"]
        self.NUMBER_MORE = ["", "THOUSAND", "MILLION", "BILLION"]
        self.NUMBER_SUFFIX = ["k", "w", "", "m", "", "", "b", "", "", "t", "", "", "p", "", "", "e"]

    def format(self, x):
        return self.format_string(str(x))

    def format_string(self, x):
        text = str(x).strip()
        negative = text.startswith("-")
        if negative:
            text = text[1:]
        if text.count(".") > 1:
            raise ValueError("Invalid number")
        integer, dot, decimal = text.partition(".")
        if not integer.isdigit() or (dot and not decimal.isdigit()):
            raise ValueError("Invalid number")
        words = self._integer_words(integer)
        if negative:
            words = "MINUS " + words
        if dot:
            decimal_words = " ".join(self.NUMBER[int(digit)] or "ZERO" for digit in decimal)
            words += " POINT " + decimal_words
        return words + " ONLY"

    def _integer_words(self, digits):
        digits = digits.lstrip("0") or "0"
        if digits == "0":
            return "ZERO"
        groups = []
        while digits:
            groups.append(digits[-3:])
            digits = digits[:-3]
        groups.reverse()
        parts = []
        for index, group in enumerate(groups):
            magnitude = len(groups) - index - 1
            words = self.trans_three(group)
            if magnitude and magnitude < len(self.NUMBER_MORE):
                suffix = self.parse_more(magnitude)
                if suffix:
                    words += " " + suffix
            if words:
                parts.append(words)
        return " ".join(parts)

    def trans_two(self, s):
        number = int(s)
        if number < 10:
            return self.NUMBER[number] or "ZERO"
        if number < 20:
            return self.NUMBER_TEEN[number - 10]
        tens, ones = divmod(number, 10)
        return self.NUMBER_TEN[tens] + ((" " + self.NUMBER[ones]) if ones else "")

    def trans_three(self, s):
        number = int(s)
        if number < 100:
            return self.trans_two(s)
        hundreds, remainder = divmod(number, 100)
        words = self.NUMBER[hundreds] + " HUNDRED"
        if remainder:
            words += " AND " + self.trans_two(str(remainder))
        return words

    def parse_more(self, i):
        return self.NUMBER_MORE[i] if 0 <= i < len(self.NUMBER_MORE) else ""
