class IPAddress:

    def __init__(self, ip_address):
        self.ip_address = ip_address

    def _parts(self):
        return self.ip_address.split('.')

    def is_valid(self):
        """
        Check whether the IP address is a valid IPv4 address.
        """
        parts = self._parts()
        if len(parts) != 4:
            return False
        for part in parts:
            if not part.isdigit():
                return False
            if len(part) > 1 and part[0] == '0':
                return False
            if int(part) > 255:
                return False
        return True

    def get_octets(self):
        """
        Return the list of integer octets of the IP address.
        """
        if not self.is_valid():
            return None
        return [int(part) for part in self._parts()]

    def get_binary(self):
        """
        Return the binary representation of each octet, joined by dots.
        """
        octets = self.get_octets()
        if octets is None:
            return None
        return '.'.join(format(o, '08b') for o in octets)