class BankAccount {

    private boolean isOpen = false;
    private int balance = 0;

    synchronized void open() throws BankAccountActionInvalidException {
        if (isOpen) {
            throw new BankAccountActionInvalidException("Account is already open.");
        }
        isOpen = true;
    }

    synchronized void close() throws BankAccountActionInvalidException {
        if (!isOpen) {
            throw new BankAccountActionInvalidException("Account is already closed.");
        }
        isOpen = false;
    }

    synchronized int getBalance() throws BankAccountActionInvalidException {
        if (!isOpen) {
            throw new BankAccountActionInvalidException("Account is closed.");
        }
        return balance;
    }

    synchronized void deposit(int amount) throws BankAccountActionInvalidException {
        if (!isOpen) {
            throw new BankAccountActionInvalidException("Account is closed.");
        }
        if (amount < 0) {
            throw new BankAccountActionInvalidException("Amount cannot be negative.");
        }
        balance += amount;
    }

    synchronized void withdraw(int amount) throws BankAccountActionInvalidException {
        if (!isOpen) {
            throw new BankAccountActionInvalidException("Account is closed.");
        }
        if (amount < 0) {
            throw new BankAccountActionInvalidException("Amount cannot be negative.");
        }
        if (amount > balance) {
            throw new BankAccountActionInvalidException("Insufficient funds.");
        }
        balance -= amount;
    }

}