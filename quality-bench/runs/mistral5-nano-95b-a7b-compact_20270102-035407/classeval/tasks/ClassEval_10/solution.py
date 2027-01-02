class BinaryDataProcessor:
    def __init__(self, binary_string):
        self.binary_string = binary_string
        self.clean_non_binary_chars()

    def clean_non_binary_chars(self):
        self.binary_string = ''.join(c for c in self.binary_string if c in '01')
        return self.binary_string

    def calculate_binary_info(self):
        return {
            'length': len(self.binary_string),
            'zeros': self.binary_string.count('0'),
            'ones': self.binary_string.count('1'),
        }

    def convert_to_ascii(self):
        chars = []
        for i in range(0, len(self.binary_string), 8):
            byte = self.binary_string[i:i + 8]
            if len(byte) == 8:
                chars.append(chr(int(byte, 2)))
        return ''.join(chars)

    def convert_to_utf8(self):
        return self.convert_to_ascii().encode('utf-8')
