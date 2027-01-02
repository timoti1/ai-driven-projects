class BankAccount:
    def __init__(self, balance=0):
        self.balance = balance

    def deposit(self, amount):
        self.balance += amount
        return self.balance

    def withdraw(self, amount):
        if amount > self.balance:
            return False
        self.balance -= amount
        return True

    def view_balance(self):
        return self.balance

    def transfer(self, other_account, amount):
        if amount > self.balance:
            return False
        self.balance -= amount
        other_account.balance += amount
        return True
