import re
import string


class NumericEntityUnescaper:
    def __init__(self):
        pass

    def replace(self, string):
        def decimal(match):
            return chr(int(match.group(1), 10))

        def hexadecimal(match):
            return chr(int(match.group(1), 16))

        string = re.sub(r'&#(\d+);', decimal, string)
        return re.sub(r'&#[xX]([0-9a-fA-F]+);', hexadecimal, string)

    @staticmethod
    def is_hex_char(char):
        return char in string.hexdigits
