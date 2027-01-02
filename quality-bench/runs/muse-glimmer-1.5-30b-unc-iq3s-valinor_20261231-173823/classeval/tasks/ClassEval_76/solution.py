class SignInSystem:
    def __init__(self): self.users={}
    def add_user(self, username): self.users[username]=False
    def sign_in(self, username):
        if username in self.users: self.users[username]=True; return True
        return False
    def check_sign_in(self, username): return self.users.get(username, False)
    def all_signed_in(self): return all(self.users.values()) and bool(self.users)
    def all_not_signed_in(self): return not any(self.users.values())
