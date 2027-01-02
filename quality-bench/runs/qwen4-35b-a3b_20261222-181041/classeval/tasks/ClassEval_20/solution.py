from datetime import datetime


class Chat:
    """
    This is a chat class with the functions of adding users, removing users, sending messages, and obtaining messages.
    """

    def __init__(self):
        """
        Initialize the Chat with an attribute users, which is an empty dictionary.
        """
        self.users = {}

    def add_user(self, username):
        """
        Add a new user to the Chat. Returns False if the user already exists.
        """
        if username in self.users:
            return False
        self.users[username] = []
        return True

    def remove_user(self, username):
        """
        Remove a user from the Chat. Returns False if the user does not exist.
        """
        if username not in self.users:
            return False
        del self.users[username]
        return True

    def send_message(self, sender, receiver, message):
        """
        Send a message from a user to another user.
        Returns False if the sender or receiver is not in the Chat.
        """
        if sender not in self.users or receiver not in self.users:
            return False
        msg = {
            'sender': sender,
            'receiver': receiver,
            'message': message,
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        }
        self.users[sender].append(msg)
        return True

    def get_messages(self, username):
        """
        Get all the messages of a user from the Chat.
        """
        return self.users.get(username, [])