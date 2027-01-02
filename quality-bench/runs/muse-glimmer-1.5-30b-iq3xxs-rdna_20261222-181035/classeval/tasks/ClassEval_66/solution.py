
import re
class NumericEntityUnescaper:
    def __init__(self): pass
    def replace(self, string):
        def repl(m):
            body=m.group(1)
            if body.startswith('#x') or body.startswith('#X'): return chr(int(body[2:],16))
            if body.startswith('#'): return chr(int(body[1:]))
            return m.group(0)
        return re.sub(r'&(#x?[0-9a-fA-F]+);', repl, string)
    @staticmethod
    def is_hex_char(char): return char in '0123456789abcdefABCDEF'
