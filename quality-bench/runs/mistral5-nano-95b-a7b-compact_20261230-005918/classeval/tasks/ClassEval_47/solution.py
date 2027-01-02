class IPAddress:
    """Validate an IPv4 address and expose its octets and binary form."""

    def __init__(self, ip_address):
        self.ip_address = ip_address

    def is_valid(self):
        parts = str(self.ip_address).split(".")
        if len(parts) != 4:
            return False
        for part in parts:
            if not part.isdigit() or not (0 <= int(part) <= 255):
                return False
        return True

    def get_octets(self):
        if not self.is_valid():
            return None
        return [int(part) for part in str(self.ip_address).split(".")]

    def get_binary(self):
        octets = self.get_octets()
        if octets is None:
            return None
        return "".join(f"{octet:08b}" for octet in octets)
