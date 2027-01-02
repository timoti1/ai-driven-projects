import re
import string


class NumericEntityUnescaper:
    """Replace decimal and hexadecimal numeric HTML entities."""

    def __init__(self):
        pass

    def replace(self, string):
        def decimal(match):
            try:
                return chr(int(match.group(1)))
            except (ValueError, OverflowError):
                return match.group(0)

        def hexadecimal(match):
            try:
                return chr(int(match.group(1), 16))
            except (ValueError, OverflowError):
                return match.group(0)

        string = re.sub(r"&#(\d+);", decimal, string)
        return re.sub(r"&#[xX]([0-9a-fA-F]+);", hexadecimal, string)

    @staticmethod
    def is_hex_char(char):
        return len(char) == 1 and char in string.hexdigits
