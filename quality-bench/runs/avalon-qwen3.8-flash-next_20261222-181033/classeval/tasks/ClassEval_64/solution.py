class HexString(str):
    """A hex string that compares equal regardless of the letter case."""

    def __eq__(self, other):
        if isinstance(other, str):
            return self.strip().lower() == other.strip().lower()
        return NotImplemented

    def __ne__(self, other):
        result = self.__eq__(other)
        if result is NotImplemented:
            return result
        return not result

    __hash__ = str.__hash__


class NumberConverter:
    """Conversions between decimal, binary, octal and hexadecimal representations."""

    @staticmethod
    def _to_int(number):
        if isinstance(number, str):
            text = number.strip()
            negative = text.startswith('-')
            if negative:
                text = text[1:]
            value = int(text)
            return -value if negative else value
        return int(number)

    @staticmethod
    def decimal_to_binary(decimal_num):
        """Convert a decimal number to its binary representation (string)."""
        value = NumberConverter._to_int(decimal_num)
        if value < 0:
            return '-' + format(-value, 'b')
        return format(value, 'b')

    @staticmethod
    def binary_to_decimal(binary_num):
        """Convert a binary number (str or int) to its decimal value."""
        text = str(binary_num).strip()
        negative = text.startswith('-')
        if negative:
            text = text[1:]
        value = int(text, 2)
        return -value if negative else value

    @staticmethod
    def decimal_to_octal(decimal_num):
        """Convert a decimal number to its octal representation (string)."""
        value = NumberConverter._to_int(decimal_num)
        if value < 0:
            return '-' + format(-value, 'o')
        return format(value, 'o')

    @staticmethod
    def octal_to_decimal(octal_num):
        """Convert an octal number (str or int) to its decimal value."""
        text = str(octal_num).strip()
        negative = text.startswith('-')
        if negative:
            text = text[1:]
        value = int(text, 8)
        return -value if negative else value

    @staticmethod
    def decimal_to_hex(decimal_num):
        """Convert a decimal number to its hexadecimal representation (string)."""
        value = NumberConverter._to_int(decimal_num)
        if value < 0:
            return HexString('-' + format(-value, 'X'))
        return HexString(format(value, 'X'))

    @staticmethod
    def hex_to_decimal(hex_num):
        """Convert a hexadecimal string to its decimal value."""
        text = str(hex_num).strip()
        if text.lower().startswith('0x'):
            text = text[2:]
        negative = text.startswith('-')
        if negative:
            text = text[1:]
        value = int(text, 16)
        return -value if negative else value
