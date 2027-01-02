class BinaryDataProcessor:

    def __init__(self, binary_string):
        self.binary_string = binary_string
        self.clean_non_binary_chars()

    def clean_non_binary_chars(self):
        self.binary_string = ''.join(c for c in self.binary_string if c in '01')

    def calculate_binary_info(self):
        return {
            'length': len(self.binary_string),
            'ones': self.binary_string.count('1'),
            'zeros': self.binary_string.count('0'),
        }

    def convert_to_ascii(self):
        result = []
        for i in range(0, len(self.binary_string), 8):
            chunk = self.binary_string[i:i + 8]
            if len(chunk) == 8:
                result.append(chr(int(chunk, 2)))
        return ''.join(result)

    def convert_to_utf8(self):
        byte_list = []
        for i in range(0, len(self.binary_string), 8):
            chunk = self.binary_string[i:i + 8]
            if len(chunk) == 8:
                byte_list.append(int(chunk, 2))
        return bytes(byte_list).decode('utf-8')
