from datetime import datetime


class EmailClient:
    """
    This is a class that serves as an email client, implementing functions such as checking emails, determining whether there is sufficient space, and cleaning up space
    """

    def __init__(self, addr, capacity) -> None:
        """
        Initializes the EmailClient class with the email address and the capacity of the email box.
        """
        self.addr = addr
        self.capacity = capacity
        self.inbox = []

    def send_to(self, recv, content, size):
        """
        Sends an email to the given email address (receiver).
        """
        if isinstance(recv, EmailClient):
            if recv.is_full_with_one_more_email(size):
                return False
            recv.inbox.append({
                'sender': self.addr,
                'receiver': recv.addr,
                'content': content,
                'size': size,
                'time': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
                'state': 'unread',
            })
            return True
        return False

    def fetch(self):
        """
        Retrieves the first unread email in the email box and marks it as read.
        """
        for email in self.inbox:
            if email.get('state') == 'unread':
                email['state'] = 'read'
                return email
        return None

    def is_full_with_one_more_email(self, size):
        """
        Determines whether the email box is full after adding an email of the given size.
        """
        return self.get_occupied_size() + size > self.capacity

    def get_occupied_size(self):
        """
        Gets the total size of the emails in the email box.
        """
        return sum(email.get('size', 0) for email in self.inbox)

    def clear_inbox(self, size):
        """
        Clears the email box by deleting the oldest emails until the email
        box has enough space to accommodate the given size.
        """
        while self.inbox and self.get_occupied_size() + size > self.capacity:
            self.inbox.pop(0)