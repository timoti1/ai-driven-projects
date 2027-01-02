
class IPAddress:
    def __init__(self, ip_address): self.ip_address=ip_address
    def is_valid(self):
        parts=self.ip_address.split('.')
        return len(parts)==4 and all(p.isdigit() and 0<=int(p)<=255 for p in parts)
    def get_octets(self): return [int(p) for p in self.ip_address.split('.')]
    def get_binary(self): return '.'.join(format(int(p),'08b') for p in self.ip_address.split('.'))
