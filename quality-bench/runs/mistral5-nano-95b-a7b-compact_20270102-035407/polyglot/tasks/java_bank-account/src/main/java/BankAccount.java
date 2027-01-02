class BankAccountActionInvalidException extends Exception {
    BankAccountActionInvalidException(String message) { super(message); }
}

class BankAccount {
    private boolean open;
    private int balance;

    synchronized void open() throws BankAccountActionInvalidException {
        if (open) throw new BankAccountActionInvalidException("account is already open");
        open = true; balance = 0;
    }
    synchronized void close() throws BankAccountActionInvalidException {
        if (!open) throw new BankAccountActionInvalidException("account is closed");
        open = false;
    }
    synchronized int getBalance() throws BankAccountActionInvalidException {
        if (!open) throw new BankAccountActionInvalidException("account is closed");
        return balance;
    }
    synchronized void deposit(int amount) throws BankAccountActionInvalidException {
        if (!open) throw new BankAccountActionInvalidException("account is closed");
        if (amount < 0) throw new BankAccountActionInvalidException("deposit must not be negative");
        balance += amount;
    }
    synchronized void withdraw(int amount) throws BankAccountActionInvalidException {
        if (!open) throw new BankAccountActionInvalidException("account is closed");
        if (amount < 0) throw new BankAccountActionInvalidException("withdrawal must not be negative");
        if (amount > balance) throw new BankAccountActionInvalidException("insufficient funds");
        balance -= amount;
    }
}
