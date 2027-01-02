class NumberWordFormatter:
    def __init__(self):
        self.NUMBER = ["", "ONE", "TWO", "THREE", "FOUR", "FIVE", "SIX", "SEVEN", "EIGHT", "NINE"]
        self.NUMBER_TEEN = ["TEN", "ELEVEN", "TWELVE", "THIRTEEN", "FOURTEEN", "FIFTEEN", "SIXTEEN", "SEVENTEEN", "EIGHTEEN", "NINETEEN"]
        self.NUMBER_TEN = ["TEN", "TWENTY", "THIRTY", "FORTY", "FIFTY", "SIXTY", "SEVENTY", "EIGHTY", "NINETY"]
        self.NUMBER_MORE = ["", "THOUSAND", "MILLION", "BILLION"]
        self.NUMBER_SUFFIX = ["k", "w", "", "m", "", "", "b", "", "", "t", "", "", "p", "", "", "e"]

    def format(self, x):
        return self.format_string(str(x))

    def format_string(self, x):
        x = str(x).strip()
        negative = x.startswith('-')
        if negative:
            x = x[1:]
        if '.' in x:
            integer, decimal = x.split('.', 1)
        else:
            integer, decimal = x, ''
        integer = integer.lstrip('0') or '0'
        if integer == '0':
            words = 'ZERO'
        else:
            groups = []
            while integer:
                groups.append(integer[-3:].zfill(3))
                integer = integer[:-3]
            parts = []
            for index in range(len(groups) - 1, -1, -1):
                group = groups[index]
                if group == '000':
                    continue
                part = self.trans_three(group)
                if index:
                    part += ' ' + self.parse_more(index)
                parts.append(part)
            words = ' '.join(parts)
        if decimal:
            decimal_words = ' '.join(self.NUMBER[int(digit)] for digit in decimal)
            words += ' POINT ' + decimal_words
        if negative:
            words = 'MINUS ' + words
        return words + ' ONLY'

    def trans_two(self, s):
        s = s.zfill(2)
        tens, ones = int(s[0]), int(s[1])
        if tens == 0:
            return self.NUMBER[ones]
        if tens == 1:
            return self.NUMBER_TEEN[ones]
        return self.NUMBER_TEN[tens - 1] + (' ' + self.NUMBER[ones] if ones else '')

    def trans_three(self, s):
        s = s.zfill(3)
        hundreds, rest = int(s[0]), s[1:]
        if hundreds == 0:
            return self.trans_two(rest)
        result = self.NUMBER[hundreds] + ' HUNDRED'
        if int(rest):
            result += ' AND ' + self.trans_two(rest)
        return result

    def parse_more(self, i):
        return self.NUMBER_MORE[i]
