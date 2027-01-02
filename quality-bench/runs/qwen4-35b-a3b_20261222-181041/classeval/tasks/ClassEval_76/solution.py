class SignInSystem:

    def __init__(self):
        self.users = {}

    def add_user(self, username):
        """
        Add a user to the system (not signed in yet).
        """
        self.users[username] = False

    def sign_in(self, username):
        """
        Sign a user in. Returns True if the sign-in happened.
        """
        if username in self.users and not self.users[username]:
            self.users[username] = True
            return True
        return False

    def check_sign_in(self, username):
        """
        Check whether the user is signed in.
        """
        return self.users.get(username, False)

    def all_signed_in(self):
        """
        Return True if every user is signed in.
        """
        return all(self.users.values())

    def all_not_signed_in(self):
        """
        Return True if no user is signed in.
        """
        return not any(self.users.values())