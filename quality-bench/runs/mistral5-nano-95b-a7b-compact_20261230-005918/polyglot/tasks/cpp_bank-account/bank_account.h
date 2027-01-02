#if !defined(BANK_ACCOUNT_H)
#define BANK_ACCOUNT_H

#include <mutex>

namespace Bankaccount {

class Bankaccount {
 public:
  Bankaccount();
  void open(int balance);
  int get_balance() const;
  void withdraw(int amount);
  void deposit(int amount);
  void close();

 private:
  mutable std::mutex mutex_;
  int balance_ = 0;
  bool is_open_ = false;
};

}  // namespace Bankaccount

#endif  // BANK_ACCOUNT_H
