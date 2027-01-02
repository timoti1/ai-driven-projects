class BankAccount:
    def __init__(self, balance=0): self.balance=balance
    def deposit(self, amount):
        if amount>0: self.balance+=amount; return True
        return False
    def withdraw(self, amount):
        if amount>0 and amount<=self.balance: self.balance-=amount; return True
        return False
    def view_balance(self): return self.balance
    def transfer(self, other_account, amount):
        if amount>0 and self.balance>=amount:
            self.balance-=amount; other_account.balance+=amount; return True
        return False
