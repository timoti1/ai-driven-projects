#if !defined(BANK_ACCOUNT_H)
#define BANK_ACCOUNT_H
#include <mutex>
namespace Bankaccount {
class Bankaccount {
 public:
  Bankaccount();
  int deposit(int amount);
  int withdraw(int amount);
  int balance() const;
  void close();
 private:
  mutable std::mutex mutex_;
  int balance_ = 0;
  bool open_ = true;
};
}
#endif
