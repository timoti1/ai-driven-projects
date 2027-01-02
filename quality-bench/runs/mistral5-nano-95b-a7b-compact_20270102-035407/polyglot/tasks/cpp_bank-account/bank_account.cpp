#include "bank_account.h"
#include <stdexcept>
namespace Bankaccount {
Bankaccount::Bankaccount() = default;
int Bankaccount::deposit(int amount) {
  if (amount < 0) throw std::invalid_argument("deposit must be positive");
  std::lock_guard<std::mutex> lock(mutex_);
  if (!open_) throw std::runtime_error("account is closed");
  balance_ += amount;
  return balance_;
}
int Bankaccount::withdraw(int amount) {
  if (amount < 0) throw std::invalid_argument("withdrawal must be positive");
  std::lock_guard<std::mutex> lock(mutex_);
  if (!open_) throw std::runtime_error("account is closed");
  if (amount > balance_) throw std::runtime_error("insufficient funds");
  balance_ -= amount;
  return balance_;
}
int Bankaccount::balance() const {
  std::lock_guard<std::mutex> lock(mutex_);
  if (!open_) throw std::runtime_error("account is closed");
  return balance_;
}
void Bankaccount::close() {
  std::lock_guard<std::mutex> lock(mutex_);
  open_ = false;
}
}
