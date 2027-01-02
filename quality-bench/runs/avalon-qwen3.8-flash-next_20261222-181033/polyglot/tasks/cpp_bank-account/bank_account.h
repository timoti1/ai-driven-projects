#if !defined(BANK_ACCOUNT_H)
#define BANK_ACCOUNT_H

#include <mutex>

namespace Bankaccount {

class Bankaccount {
   public:
    Bankaccount();

    void open();
    void close();
    double balance() const;
    void deposit(double amount);
    void withdraw(double amount);

   private:
    mutable std::mutex mutex_;
    double balance_;
    bool open_;
};

}  // namespace Bankaccount

#endif  // BANK_ACCOUNT_H
