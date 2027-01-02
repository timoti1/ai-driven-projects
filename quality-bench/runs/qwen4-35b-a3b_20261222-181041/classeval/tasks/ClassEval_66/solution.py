import re


class NumericEntityUnescaper:
    """
    This is a class that provides functionality to replace numeric entities with their corresponding characters in a given string.
    """

    def __init__(self):
        pass

    def replace(self, string):
        """
        Replaces numeric character references (HTML entities) with their
        corresponding Unicode characters.
        """
        string = re.sub(r'&#(\d+);', lambda m: chr(int(m.group(1))), string)
        string = re.sub(r'&#x([0-9a-fA-F]+);', lambda m: chr(int(m.group(1), 16)), string)
        return string

    @staticmethod
    def is_hex_char(char):
        """
        Determines whether a given character is a hexadecimal digit.
        """
        return char in '0123456789abcdefABCDEF'