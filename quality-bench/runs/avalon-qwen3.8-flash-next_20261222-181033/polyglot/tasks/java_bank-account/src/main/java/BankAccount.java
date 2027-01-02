class BankAccount {

    private boolean opened = false;
    private int balance = 0;

    void open() throws BankAccountActionInvalidException {
        if (opened) {
            throw new BankAccountActionInvalidException("Account already open");
        }
        opened = true;
        balance = 0;
    }

    void close() throws BankAccountActionInvalidException {
        if (!opened) {
            throw new BankAccountActionInvalidException("Account is not open");
        }
        opened = false;
    }

    synchronized int getBalance() throws BankAccountActionInvalidException {
        if (!opened) {
            throw new BankAccountActionInvalidException("Account is not open");
        }
        return balance;
    }

    synchronized void deposit(int amount) throws BankAccountActionInvalidException {
        if (!opened) {
            throw new BankAccountActionInvalidException("Account is not open");
        }
        if (amount < 0) {
            throw new BankAccountActionInvalidException("Cannot deposit negative amount");
        }
        balance += amount;
    }

    synchronized void withdraw(int amount) throws BankAccountActionInvalidException {
        if (!opened) {
            throw new BankAccountActionInvalidException("Account is not open");
        }
        if (amount < 0) {
            throw new BankAccountActionInvalidException("Cannot withdraw negative amount");
        }
        if (amount > balance) {
            throw new BankAccountActionInvalidException(
                "Cannot withdraw more than available balance");
        }
        balance -= amount;
    }
}
