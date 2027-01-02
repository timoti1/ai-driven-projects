#if !defined(BANK_ACCOUNT_H)
#define BANK_ACCOUNT_H

#include <mutex>

namespace Bankaccount {

class Bankaccount {
public:
  Bankaccount();
  explicit Bankaccount(double initial_balance);

  void open();
  bool is_open() const;
  void close();

  double balance() const;
  void deposit(double amount);
  bool withdraw(double amount);

private:
  double _balance;
  bool _is_open;
  mutable std::mutex _mutex;
};

}  // namespace Bankaccount

#endif  // BANK_ACCOUNT_H