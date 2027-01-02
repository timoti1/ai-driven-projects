class NumberConverter:
    """Conversions between decimal, binary, octal, and hexadecimal integers."""

    @staticmethod
    def decimal_to_binary(decimal_num):
        return format(int(decimal_num), "b")

    @staticmethod
    def binary_to_decimal(binary_num):
        return int(str(binary_num), 2)

    @staticmethod
    def decimal_to_octal(decimal_num):
        return format(int(decimal_num), "o")

    @staticmethod
    def octal_to_decimal(octal_num):
        return int(str(octal_num), 8)

    @staticmethod
    def decimal_to_hex(decimal_num):
        return format(int(decimal_num), "x")

    @staticmethod
    def hex_to_decimal(hex_num):
        value = str(hex_num)
        if value.lower().startswith("0x"):
            value = value[2:]
        return int(value, 16)
