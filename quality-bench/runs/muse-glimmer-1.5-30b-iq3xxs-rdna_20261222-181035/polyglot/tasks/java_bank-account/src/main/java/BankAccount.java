
class BankAccount {
    private boolean open=false; private int balance=0;
    void open() { open=true; }
    void close() throws BankAccountActionInvalidException { if(!open) throw new BankAccountActionInvalidException("Account already closed"); open=false; }
    synchronized int getBalance() throws BankAccountActionInvalidException { if(!open) throw new BankAccountActionInvalidException("Account is closed"); return balance; }
    synchronized void deposit(int amount) throws BankAccountActionInvalidException { if(!open) throw new BankAccountActionInvalidException("Account is closed"); if(amount<0) throw new BankAccountActionInvalidException("Negative deposit"); balance+=amount; }
    synchronized void withdraw(int amount) throws BankAccountActionInvalidException { if(!open) throw new BankAccountActionInvalidException("Account is closed"); if(amount<0) throw new BankAccountActionInvalidException("Negative withdrawal"); if(amount>balance) throw new BankAccountActionInvalidException("Insufficient funds"); balance-=amount; }
}
