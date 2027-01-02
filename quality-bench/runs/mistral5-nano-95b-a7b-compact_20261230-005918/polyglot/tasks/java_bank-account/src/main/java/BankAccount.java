class BankAccount {
    private boolean open;
    private int balance;

    synchronized void open() throws BankAccountActionInvalidException {
        if (open) throw new BankAccountActionInvalidException("Account is already open");
        open = true;
        balance = 0;
    }

    synchronized void close() throws BankAccountActionInvalidException {
        if (!open) throw new BankAccountActionInvalidException("Account is not open");
        open = false;
    }

    synchronized int getBalance() throws BankAccountActionInvalidException {
        if (!open) throw new BankAccountActionInvalidException("Account is not open");
        return balance;
    }

    synchronized void deposit(int amount) throws BankAccountActionInvalidException {
        if (!open) throw new BankAccountActionInvalidException("Account is not open");
        if (amount < 0) throw new BankAccountActionInvalidException("Deposit amount cannot be negative");
        balance += amount;
    }

    synchronized void withdraw(int amount) throws BankAccountActionInvalidException {
        if (!open) throw new BankAccountActionInvalidException("Account is not open");
        if (amount < 0) throw new BankAccountActionInvalidException("Withdrawal amount cannot be negative");
        if (amount > balance) throw new BankAccountActionInvalidException("Insufficient funds");
        balance -= amount;
    }
}
