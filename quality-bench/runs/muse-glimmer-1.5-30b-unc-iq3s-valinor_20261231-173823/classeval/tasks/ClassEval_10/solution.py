class BinaryDataProcessor:
    def __init__(self, binary_string):
        self.binary_string=binary_string; self.clean_non_binary_chars()
    def clean_non_binary_chars(self):
        self.binary_string=''.join(c for c in self.binary_string if c in '01')
    def calculate_binary_info(self):
        return {'length': len(self.binary_string), 'ones': self.binary_string.count('1'), 'zeros': self.binary_string.count('0')}
    def convert_to_ascii(self):
        # groups of 8
        res=''
        for i in range(0, len(self.binary_string)//8*8, 8):
            res+=chr(int(self.binary_string[i:i+8],2))
        return res
    def convert_to_utf8(self):
        try:
            b=bytes(int(self.binary_string[i:i+8],2) for i in range(0, len(self.binary_string)//8*8, 8))
            return b.decode('utf-8')
        except Exception: return ''
