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

    def format(self, x):
        """
        Converts a number into words format.
        """
        s = str(x)
        if '.' in s:
            int_part, dec_part = s.split('.', 1)
        else:
            int_part, dec_part = s, ''
        words = self._format_integer(int_part)
        if dec_part:
            dec_words = ' '.join(
                self.NUMBER[int(d)] for d in dec_part if d.isdigit()
            )
            if dec_words:
                words = (words + ' POINT ' + dec_words).strip()
        return (words + ' ONLY').strip()

    def format_string(self, x):
        """
        Converts a string representation of a number into words format.
        """
        return self.format(x)

    def _format_integer(self, s):
        s = s.lstrip('0')
        if s == '':
            return ''
        while len(s) % 3 != 0:
            s = '0' + s
        groups = [s[i:i + 3] for i in range(0, len(s), 3)]
        parts = []
        for idx, group in enumerate(groups):
            magnitude = len(groups) - 1 - idx
            group_stripped = group.lstrip('0')
            if group_stripped == '':
                continue
            if len(group_stripped) == 3:
                words = self.trans_three(group_stripped)
            elif len(group_stripped) == 2:
                words = self.trans_two(group_stripped)
            else:
                words = self.NUMBER[int(group_stripped)]
            if magnitude > 0 and magnitude <= len(self.NUMBER_MORE) - 1:
                words += ' ' + self.parse_more(magnitude)
            parts.append(words)
        return ' '.join(parts)

    def trans_two(self, s):
        """
        Converts a two-digit number into words format.
        """
        s = s.zfill(2)
        tens = int(s[0])
        ones = int(s[1])
        if tens == 1:
            return self.NUMBER_TEEN[ones]
        if ones == 0:
            return self.NUMBER_TEN[tens - 1]
        return self.NUMBER_TEN[tens - 1] + ' ' + self.NUMBER[ones]

    def trans_three(self, s):
        """
        Converts a three-digit number into words format.
        """
        s = s.zfill(3)
        hundreds = int(s[0])
        rest = s[1:]
        if hundreds == 0:
            return self.trans_two(rest)
        words = self.NUMBER[hundreds] + ' HUNDRED'
        rest_stripped = rest.lstrip('0')
        if rest_stripped:
            if len(rest_stripped) == 2:
                words += ' AND ' + self.trans_two(rest_stripped)
            elif len(rest_stripped) == 1:
                words += ' AND ' + self.NUMBER[int(rest_stripped)]
            else:
                words += ' AND ' + self.trans_two(rest_stripped)
        return words

    def parse_more(self, i):
        """
        Parses the thousand/million/billion suffix based on the index.
        """
        if 0 <= i < len(self.NUMBER_MORE):
            return self.NUMBER_MORE[i]
        return ''