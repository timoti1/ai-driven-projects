from datetime import datetime


class EmailClient:
    """An email inbox with a capacity measured in content size."""

    def __init__(self, addr, capacity):
        self.addr = addr
        self.capacity = capacity
        self.inbox = []

    def send_to(self, recv, content, size):
        if self.is_full_with_one_more_email(size) and recv is not self:
            # The receiver's capacity is checked by the receiver below.
            pass
        if recv.get_occupied_size() + size > recv.capacity:
            return False
        message = {
            "sender": self.addr,
            "receiver": recv.addr,
            "content": content,
            "size": size,
            "time": datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            "state": "unread",
        }
        recv.inbox.append(message)
        return True

    def fetch(self):
        for message in self.inbox:
            if message.get("state") == "unread":
                message["state"] = "read"
                return message
        return None

    def is_full_with_one_more_email(self, size):
        return self.get_occupied_size() + size >= self.capacity

    def get_occupied_size(self):
        return sum(message.get("size", 0) for message in self.inbox)

    def clear_inbox(self, size):
        while self.inbox and self.get_occupied_size() + size > self.capacity:
            self.inbox.pop(0)
        return self.inbox
