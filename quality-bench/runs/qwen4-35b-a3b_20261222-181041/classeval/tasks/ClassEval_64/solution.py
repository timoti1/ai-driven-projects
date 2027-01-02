class NumberConverter:

    @staticmethod
    def decimal_to_binary(decimal_num):
        """Convert a decimal integer to its binary string."""
        return format(decimal_num, 'b')

    @staticmethod
    def binary_to_decimal(binary_num):
        """Convert a binary string to its decimal integer."""
        return int(binary_num, 2)

    @staticmethod
    def decimal_to_octal(decimal_num):
        """Convert a decimal integer to its octal string."""
        return format(decimal_num, 'o')

    @staticmethod
    def octal_to_decimal(octal_num):
        """Convert an octal string to its decimal integer."""
        return int(octal_num, 8)

    @staticmethod
    def decimal_to_hex(decimal_num):
        """Convert a decimal integer to its hexadecimal string."""
        return format(decimal_num, 'x')

    @staticmethod
    def hex_to_decimal(hex_num):
        """Convert a hexadecimal string to its decimal integer."""
        return int(hex_num, 16)