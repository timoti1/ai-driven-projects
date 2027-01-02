from datetime import datetime


class EmailClient:
    def __init__(self, addr, capacity) -> None:
        self.addr = addr
        self.capacity = capacity
        self.inbox = []

    def send_to(self, recv, content, size):
        if hasattr(recv, 'inbox'):
            receiver = recv
        else:
            return False
        if receiver.is_full_with_one_more_email(size):
            return False
        receiver.inbox.append({
            'sender': self.addr,
            'receiver': receiver.addr,
            'content': content,
            'size': size,
            'time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'state': 'unread',
        })
        return True

    def fetch(self):
        for email in self.inbox:
            if email.get('state') == 'unread':
                email['state'] = 'read'
                return email
        return None

    def is_full_with_one_more_email(self, size):
        return self.get_occupied_size() + size > self.capacity

    def get_occupied_size(self):
        return sum(email.get('size', 0) for email in self.inbox)

    def clear_inbox(self, size):
        while self.inbox and self.get_occupied_size() + size > self.capacity:
            del self.inbox[0]
