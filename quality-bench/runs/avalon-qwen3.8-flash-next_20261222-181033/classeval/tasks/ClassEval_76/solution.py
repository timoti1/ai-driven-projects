class SignInSystem:
    """A tiny sign in system keeping track of which users are signed in."""

    def __init__(self):
        self.users = {}

    def add_user(self, username):
        """Register a new user. Returns False when the user already exists."""
        if username in self.users:
            return False
        self.users[username] = False
        return True

    def sign_in(self, username):
        """Sign the given user in. Returns False when the user is unknown."""
        if username not in self.users:
            return False
        self.users[username] = True
        return True

    def check_sign_in(self, username):
        """Return True when the given user is currently signed in."""
        return bool(self.users.get(username, False))

    def all_signed_in(self):
        """Return the list of all users that are signed in."""
        return [name for name, signed_in in self.users.items() if signed_in]

    def all_not_signed_in(self):
        """Return the list of all users that are not signed in."""
        return [name for name, signed_in in self.users.items() if not signed_in]
