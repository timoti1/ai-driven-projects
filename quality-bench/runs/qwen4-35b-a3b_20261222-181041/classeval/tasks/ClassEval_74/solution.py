class Server:
    """
    This is a class as a server, which handles a white list, message sending and receiving, and information display.
    """

    def __init__(self):
        """
        Initialize the whitelist as an empty list, and the sending and
        receiving information as empty dictionaries.
        """
        self.white_list = []
        self.send_struct = {}
        self.receive_struct = {}

    def add_white_list(self, addr):
        """
        Add an address to the whitelist. Returns the new whitelist, or
        False if the address already exists.
        """
        if addr in self.white_list:
            return False
        self.white_list.append(addr)
        return self.white_list

    def del_white_list(self, addr):
        """
        Remove an address from the whitelist. Returns the new whitelist, or
        False if the address does not exist.
        """
        if addr not in self.white_list:
            return False
        self.white_list.remove(addr)
        return self.white_list

    def recv(self, info):
        """
        Receive information if the address is on the whitelist.
        """
        if info.get('addr') in self.white_list:
            self.receive_struct = info
            return info.get('content')
        return False

    def send(self, info):
        """
        Send information containing address and content.
        """
        if not isinstance(info, dict) or 'addr' not in info or 'content' not in info:
            return 'Invalid information'
        self.send_struct = info

    def show(self, type):
        """
        Return the struct of the specified type ('send' or 'receive').
        """
        if type == 'send':
            return self.send_struct
        if type == 'receive':
            return self.receive_struct
        return False