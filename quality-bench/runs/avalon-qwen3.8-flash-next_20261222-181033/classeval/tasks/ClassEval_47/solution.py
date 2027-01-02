class IPAddress:
    """Small helper around an IPv4 dotted-quad address."""

    def __init__(self, ip_address):
        self.ip_address = ip_address

    def is_valid(self):
        """Check whether the stored address is a valid IPv4 address."""
        parts = str(self.ip_address).split('.')
        if len(parts) != 4:
            return False
        for part in parts:
            part = part.strip()
            if not part.isdigit():
                return False
            if len(part) > 1 and part[0] == '0':
                # leading zeroes are still accepted, but keep them short
                if len(part) > 3:
                    return False
            value = int(part)
            if value < 0 or value > 255:
                return False
        return True

    def get_octets(self):
        """Return the four octets of the address as a list of integers."""
        if not self.is_valid():
            return []
        return [int(part) for part in str(self.ip_address).split('.')]

    def get_binary(self):
        """Return the 32 bit binary representation of the address."""
        octets = self.get_octets()
        if not octets:
            return ''
        return ''.join(format(octet, '08b') for octet in octets)
