class Server:
    """Whitelist filtering and sent/received message structures."""

    def __init__(self):
        self.white_list = []
        self.send_struct = {}
        self.receive_struct = {}

    def add_white_list(self, addr):
        if addr in self.white_list:
            return False
        self.white_list.append(addr)
        return self.white_list

    def del_white_list(self, addr):
        if addr not in self.white_list:
            return False
        self.white_list.remove(addr)
        return self.white_list

    def recv(self, info):
        if info.get("addr") not in self.white_list:
            return False
        self.receive_struct = dict(info)
        return info.get("content")

    def send(self, info):
        self.send_struct = dict(info)
        return None

    def show(self, type):
        if type == "send":
            return self.send_struct
        if type == "receive":
            return self.receive_struct
        return False
