class NumberWordFormatter:
    """
    This is a class that provides to convert numbers into their corresponding English word representation, including handling the conversion of both the integer and decimal parts, and incorporating appropriate connectors and units.
    """

    def __init__(self):
        """
        Initialize NumberWordFormatter object.
        """
        self.NUMBER = ["", "ONE", "TWO", "THREE", "FOUR", "FIVE", "SIX", "SEVEN", "EIGHT", "NINE"]
        self.NUMBER_TEEN = ["TEN", "ELEVEN", "TWELVE", "THIRTEEN", "FOURTEEN", "FIFTEEN", "SIXTEEN", "SEVENTEEN",
                            "EIGHTEEN",
                            "NINETEEN"]
        self.NUMBER_TEN = ["TEN", "TWENTY", "THIRTY", "FORTY", "FIFTY", "SIXTY", "SEVENTY", "EIGHTY", "NINETY"]
        self.NUMBER_MORE = ["", "THOUSAND", "MILLION", "BILLION"]
        self.NUMBER_SUFFIX = ["k", "w", "", "m", "", "", "b", "", "", "t", "", "", "p", "", "", "e"]

    def parse_more(self, i):
        """
        Parses the thousand/million/billion suffix based on the index
        :param i: int, the index representing the magnitude (thousand, million, billion)
        :return: str, the corresponding suffix for the magnitude
        >>> formatter = NumberWordFormatter()
        >>> formatter.parse_more(1)
        "THOUSAND"
        """
        try:
            index = int(i)
        except (TypeError, ValueError):
            return ''
        if index < 0 or index >= len(self.NUMBER_MORE):
            return ''
        return self.NUMBER_MORE[index]

    def trans_two(self, s):
        """
        Converts a two-digit number into words format
        :param s: str, the two-digit number
        :return: str, the number in words format
        >>> formatter = NumberWordFormatter()
        >>> formatter.trans_two("23")
        "TWENTY THREE"
        """
        s = str(s)
        if not s:
            return ''
        if len(s) == 1:
            return self.NUMBER[int(s)] if s.isdigit() else ''
        if s[0] == '0':
            return self.NUMBER[int(s[1])] if s[1].isdigit() else ''
        if s[0] == '1':
            return self.NUMBER_TEEN[int(s[1])]
        result = self.NUMBER_TEN[int(s[0]) - 1]
        if s[1] != '0':
            result += ' ' + self.NUMBER[int(s[1])]
        return result

    def trans_three(self, s):
        """
        Converts a three-digit number into words format
        :param s: str, the three-digit number
        :return: str, the number in words format
        >>> formatter = NumberWordFormatter()
        >>> formatter.trans_three("123")
        "ONE HUNDRED AND TWENTY THREE"
        """
        s = str(s)
        if len(s) < 3:
            s = s.rjust(3, '0')
        if s[0] == '0':
            return self.trans_two(s[1:])
        result = self.NUMBER[int(s[0])] + ' HUNDRED'
        rest = self.trans_two(s[1:])
        if rest:
            result += ' AND ' + rest
        return result

    def _words(self, digits):
        """Convert a string of digits into words (without the trailing ONLY)."""
        digits = str(digits)
        if digits.startswith('-'):
            sign = 'MINUS '
            digits = digits[1:]
        else:
            sign = ''
        if digits == '' or not digits.isdigit():
            return ''
        digits = digits.lstrip('0')
        if digits == '':
            return 'ZERO'
        groups = []
        while digits:
            if len(digits) <= 3:
                groups.insert(0, digits)
                break
            groups.insert(0, digits[-3:])
            digits = digits[:-3]
        parts = []
        for index, group in enumerate(reversed(groups)):
            words = self.trans_three(group)
            if not words:
                continue
            suffix = self.parse_more(index)
            if suffix:
                words = words + ' ' + suffix
            parts.append(words)
        parts.reverse()
        return (sign + ' '.join(parts)) if parts else 'ZERO'

    def format_string(self, x):
        """
        Converts a string representation of a number into words format
        :param x: str, the string representation of a number
        :return: str, the number in words format
        >>> formatter = NumberWordFormatter()
        >>> formatter.format_string("123456")
        "ONE HUNDRED AND TWENTY THREE THOUSAND FOUR HUNDRED AND FIFTY SIX ONLY"
        """
        if x is None:
            return ''
        if isinstance(x, float):
            return self.format(x)
        words = self._words(str(x).strip())
        if words == '':
            return ''
        return words + ' ONLY'

    def format(self, x):
        """
        Converts a number into words format
        :param x: int or float, the number to be converted into words format
        :return: str, the number in words format
        >>> formatter = NumberWordFormatter()
        >>> formatter.format(123456)
        "ONE HUNDRED AND TWENTY THREE THOUSAND FOUR HUNDRED AND FIFTY SIX ONLY"
        """
        if x is None:
            return ''
        if isinstance(x, str):
            text = x.strip()
            if '.' in text:
                try:
                    x = float(text)
                except ValueError:
                    return self.format_string(text)
            else:
                return self.format_string(text)

        if isinstance(x, float):
            negative = x < 0
            x = abs(x)
            integer_part = int(x)
            fraction = int(round((x - integer_part) * 100))
            words = self._words(str(integer_part))
            if negative:
                words = 'MINUS ' + words
            if fraction > 0:
                return words + ' AND ' + self._words(str(fraction)) + ' ONLY'
            return words + ' ONLY'

        return self.format_string(x)
