class BankAccount:

    def __init__(self, balance=0):
        self.balance = balance

    def deposit(self, amount):
        """Deposit money into the account."""
        if amount <= 0:
            return False
        self.balance += amount
        return True

    def withdraw(self, amount):
        """Withdraw money if the balance is sufficient."""
        if amount <= 0 or amount > self.balance:
            return False
        self.balance -= amount
        return True

    def view_balance(self):
        """Return the current balance."""
        return self.balance

    def transfer(self, other_account, amount):
        """Transfer money to another account."""
        if self.withdraw(amount):
            other_account.deposit(amount)
            return True
        return False