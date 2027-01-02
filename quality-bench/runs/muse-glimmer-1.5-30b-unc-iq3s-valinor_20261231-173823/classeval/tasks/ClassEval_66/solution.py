import re
class NumericEntityUnescaper:
    def __init__(self): pass
    def replace(self, string):
        def rep(m):
            if m.group(1): return chr(int(m.group(1),16))
            return chr(int(m.group(2)))
        return re.sub(r'&#x([0-9a-fA-F]+);|&#(\d+);', rep, string)
    @staticmethod
    def is_hex_char(char): return len(char)==1 and char in '0123456789abcdefABCDEF'
