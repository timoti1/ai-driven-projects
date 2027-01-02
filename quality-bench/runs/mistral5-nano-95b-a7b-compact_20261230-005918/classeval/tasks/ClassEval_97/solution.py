class Words2Numbers:
    """Convert English number words to integer strings."""

    def __init__(self):
        self.numwords = {}
        self.units = [
            "zero", "one", "two", "three", "four", "five", "six", "seven", "eight",
            "nine", "ten", "eleven", "twelve", "thirteen", "fourteen", "fifteen",
            "sixteen", "seventeen", "eighteen", "nineteen",
        ]
        self.tens = ["", "", "twenty", "thirty", "forty", "fifty", "sixty", "seventy", "eighty", "ninety"]
        self.scales = ["hundred", "thousand", "million", "billion", "trillion"]

        self.numwords["and"] = (1, 0)
        for idx, word in enumerate(self.units):
            self.numwords[word] = (1, idx)
        for idx, word in enumerate(self.tens):
            self.numwords[word] = (1, idx * 10)
        for idx, word in enumerate(self.scales):
            self.numwords[word] = (10 ** (idx * 3 or 2), 0)

        self.ordinal_words = {
            "first": 1, "second": 2, "third": 3, "fourth": 4, "fifth": 5,
            "sixth": 6, "seventh": 7, "eighth": 8, "ninth": 9, "tenth": 10,
            "eleventh": 11, "twelfth": 12, "thirteenth": 13, "fourteenth": 14,
            "fifteenth": 15, "sixteenth": 16, "seventeenth": 17,
            "eighteenth": 18, "nineteenth": 19, "twentieth": 20,
            "thirtieth": 30, "fortieth": 40, "fiftieth": 50,
            "sixtieth": 60, "seventieth": 70, "eightieth": 80, "ninetieth": 90,
        }
        self.ordinal_endings = [("ieth", "y"), ("th", "")]

    def _convert(self, textnum, allow_hyphen=True):
        normalized = textnum.strip().lower()
        if allow_hyphen:
            normalized = normalized.replace("-", " ")
        elif "-" in normalized:
            return None
        if not normalized:
            return None
        total = 0
        current = 0
        seen = False
        for word in normalized.replace(",", " ").split():
            seen = True
            if word == "and":
                continue
            if word in self.units or word in self.tens[2:]:
                value = self.units.index(word) if word in self.units else self.tens.index(word) * 10
                current += value
            elif word in self.ordinal_words:
                current += self.ordinal_words[word]
            elif word == "hundred":
                current = max(1, current) * 100
            elif word in ("thousand", "million", "billion", "trillion"):
                scale = {"thousand": 10**3, "million": 10**6, "billion": 10**9, "trillion": 10**12}[word]
                total += max(1, current) * scale
                current = 0
            else:
                return None
        if not seen:
            return None
        return total + current

    def text2int(self, textnum):
        value = self._convert(textnum)
        if value is None:
            raise ValueError("Invalid number text")
        return str(value)

    def is_valid_input(self, textnum):
        return self._convert(textnum, allow_hyphen=False) is not None
