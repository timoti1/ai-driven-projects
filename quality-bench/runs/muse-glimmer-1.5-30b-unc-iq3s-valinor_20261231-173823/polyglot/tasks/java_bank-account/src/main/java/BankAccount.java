class BankAccount {
    private boolean open; private int balance;
    void open() throws BankAccountActionInvalidException { if(open) throw new BankAccountActionInvalidException("already open"); open=true; balance=0; }
    void close() throws BankAccountActionInvalidException { if(!open) throw new BankAccountActionInvalidException("not open"); open=false; }
    synchronized int getBalance() throws BankAccountActionInvalidException { if(!open) throw new BankAccountActionInvalidException("not open"); return balance; }
    synchronized void deposit(int amount) throws BankAccountActionInvalidException { if(!open) throw new BankAccountActionInvalidException("not open"); if(amount<0) throw new BankAccountActionInvalidException("negative"); balance+=amount; }
    synchronized void withdraw(int amount) throws BankAccountActionInvalidException { if(!open) throw new BankAccountActionInvalidException("not open"); if(amount<0||amount>balance) throw new BankAccountActionInvalidException("invalid"); balance-=amount; }
}