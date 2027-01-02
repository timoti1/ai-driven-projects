#include "bank_account.h"

#include <stdexcept>

namespace Bankaccount {

Bankaccount::Bankaccount() = default;

void Bankaccount::open(int balance) {
  std::lock_guard<std::mutex> lock(mutex_);
  if (is_open_) throw std::runtime_error("Account is already open");
  if (balance < 0) throw std::invalid_argument("Balance cannot be negative");
  balance_ = balance;
  is_open_ = true;
}

int Bankaccount::get_balance() const {
  std::lock_guard<std::mutex> lock(mutex_);
  return balance_;
}

void Bankaccount::withdraw(int amount) {
  std::lock_guard<std::mutex> lock(mutex_);
  if (!is_open_) throw std::runtime_error("Account is closed");
  if (amount < 0 || amount > balance_) throw std::runtime_error("Insufficient funds");
  balance_ -= amount;
}

void Bankaccount::deposit(int amount) {
  std::lock_guard<std::mutex> lock(mutex_);
  if (!is_open_) throw std::runtime_error("Account is closed");
  if (amount < 0) throw std::invalid_argument("Deposit cannot be negative");
  balance_ += amount;
}

void Bankaccount::close() {
  std::lock_guard<std::mutex> lock(mutex_);
  is_open_ = false;
  balance_ = 0;
}

}  // namespace Bankaccount
