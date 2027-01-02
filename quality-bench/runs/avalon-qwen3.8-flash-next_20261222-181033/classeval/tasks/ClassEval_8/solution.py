class BankAccount:
    """A simple bank account supporting deposits, withdrawals, balance view and transfers."""

    def __init__(self, balance=0):
        self.balance = balance

    def deposit(self, amount):
        """Add amount to the balance and return the new balance."""
        if amount is None:
            return self.balance
        if amount < 0:
            return False
        self.balance += amount
        return self.balance

    def withdraw(self, amount):
        """Remove amount from the balance if enough funds are available."""
        if amount is None:
            return self.balance
        if amount < 0:
            return False
        if amount > self.balance:
            return False
        self.balance -= amount
        return self.balance

    def view_balance(self):
        """Return the current balance."""
        return self.balance

    def transfer(self, other_account, amount):
        """Transfer amount from this account to other_account."""
        if other_account is None:
            return False
        if amount is None or amount < 0:
            return False
        if amount > self.balance:
            return False
        self.balance -= amount
        if hasattr(other_account, 'deposit'):
            other_account.deposit(amount)
        else:
            other_account.balance = getattr(other_account, 'balance', 0) + amount
        return True
