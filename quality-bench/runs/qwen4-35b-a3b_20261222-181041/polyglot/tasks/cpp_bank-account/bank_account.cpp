#include "bank_account.h"

#include <stdexcept>

namespace Bankaccount {

Bankaccount::Bankaccount() : _balance(0.0), _is_open(false) {}

Bankaccount::Bankaccount(double initial_balance)
    : _balance(initial_balance), _is_open(true) {}

void Bankaccount::open() {
  std::lock_guard<std::mutex> lock(_mutex);
  _is_open = true;
}

bool Bankaccount::is_open() const {
  std::lock_guard<std::mutex> lock(_mutex);
  return _is_open;
}

void Bankaccount::close() {
  std::lock_guard<std::mutex> lock(_mutex);
  _is_open = false;
}

double Bankaccount::balance() const {
  std::lock_guard<std::mutex> lock(_mutex);
  if (!_is_open) throw std::runtime_error("account is closed");
  return _balance;
}

void Bankaccount::deposit(double amount) {
  std::lock_guard<std::mutex> lock(_mutex);
  if (!_is_open) throw std::runtime_error("account is closed");
  if (amount < 0) throw std::invalid_argument("negative deposit");
  _balance += amount;
}

bool Bankaccount::withdraw(double amount) {
  std::lock_guard<std::mutex> lock(_mutex);
  if (!_is_open) throw std::runtime_error("account is closed");
  if (amount < 0) throw std::invalid_argument("negative withdrawal");
  if (amount > _balance) return false;
  _balance -= amount;
  return true;
}

}  // namespace Bankaccount