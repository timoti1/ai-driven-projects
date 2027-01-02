from datetime import datetime


class Chat:
    def __init__(self):
        self.users = {}

    def add_user(self, username):
        if username in self.users:
            return False
        self.users[username] = []
        return True

    def remove_user(self, username):
        if username not in self.users:
            return False
        del self.users[username]
        return True

    def send_message(self, sender, receiver, message):
        if sender not in self.users or receiver not in self.users:
            return False
        entry = {
            'sender': sender,
            'receiver': receiver,
            'message': message,
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
        }
        self.users[sender].append(entry.copy())
        if receiver != sender:
            self.users[receiver].append(entry.copy())
        return True

    def get_messages(self, username):
        return self.users.get(username, [])
