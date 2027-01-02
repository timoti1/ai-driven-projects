class IPAddress:
    def __init__(self, ip_address): self.ip_address=ip_address
    def is_valid(self):
        parts=str(self.ip_address).split('.')
        return len(parts)==4 and all(p.isdigit() and 0<=int(p)<=255 for p in parts)
    def get_octets(self): return [int(p) for p in str(self.ip_address).split('.')] if self.is_valid() else []
    def get_binary(self):
        if not self.is_valid(): return ''
        return '.'.join(format(o,'08b') for o in self.get_octets())
