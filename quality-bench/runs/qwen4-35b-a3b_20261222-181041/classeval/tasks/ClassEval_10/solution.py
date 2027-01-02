class BinaryDataProcessor:

    def __init__(self, binary_string):
        self.binary_string = binary_string
        self.clean_non_binary_chars()

    def clean_non_binary_chars(self):
        """Remove every character that is not '0' or '1' from the binary string."""
        self.binary_string = ''.join(char for char in self.binary_string if char in '01')

    def calculate_binary_info(self):
        """Return a dict with the length of the binary string and the number of ones and zeros."""
        return {
            'length': len(self.binary_string),
            'ones': self.binary_string.count('1'),
            'zeros': self.binary_string.count('0'),
        }

    def convert_to_ascii(self):
        """Convert the binary string (single byte) into an ASCII character."""
        return chr(int(self.binary_string, 2))

    def convert_to_utf8(self):
        """Convert the binary string into its UTF-8 (string) representation, 8 bits per character."""
        padded = self.binary_string
        length = (len(padded) + 7) // 8
        byte = int(padded, 2).to_bytes(max(length, 1), 'big')
        return byte.decode('utf-8')