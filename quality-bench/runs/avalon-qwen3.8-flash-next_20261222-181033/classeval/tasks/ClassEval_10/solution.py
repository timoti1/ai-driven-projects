class BinaryDataProcessor:
    """Process a binary string: cleaning, basic info and text conversions."""

    def __init__(self, binary_string):
        self.binary_string = binary_string
        self.clean_non_binary_chars()

    def clean_non_binary_chars(self):
        """Remove every character that is not '0' or '1' from self.binary_string."""
        if self.binary_string is None:
            self.binary_string = ''
            return self.binary_string
        cleaned = ''.join(ch for ch in str(self.binary_string) if ch in '01')
        self.binary_string = cleaned
        return cleaned

    def calculate_binary_info(self):
        """Return a dict with the useful information of the binary string."""
        binary_string = self.binary_string or ''
        count_ones = binary_string.count('1')
        count_zeros = binary_string.count('0')
        try:
            decimal = int(binary_string, 2) if binary_string else 0
        except ValueError:
            decimal = 0
        return {
            'binary_string': binary_string,
            'decimal': decimal,
            'ones': count_ones,
            'zeros': count_zeros,
            'length': len(binary_string),
            'parity': count_ones % 2,
        }

    def _byte_values(self):
        binary_string = self.binary_string or ''
        padded = binary_string
        if len(padded) % 8 != 0:
            padded = padded.zfill(((len(padded) + 7) // 8) * 8)
        return [int(padded[i:i + 8], 2) for i in range(0, len(padded), 8)]

    def convert_to_ascii(self):
        """Convert the binary string to an ASCII string using 8 bit chunks."""
        return ''.join(chr(value) for value in self._byte_values())

    def convert_to_utf8(self):
        """Convert the binary string to an UTF-8 decoded string using 8 bit chunks."""
        return bytes(self._byte_values()).decode('utf-8', 'ignore')
