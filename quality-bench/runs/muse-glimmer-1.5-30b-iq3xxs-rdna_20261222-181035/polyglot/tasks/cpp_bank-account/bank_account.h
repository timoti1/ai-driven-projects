#pragma once
#include <mutex>
namespace Bankaccount {
class Bankaccount {
  double balance_=0; std::mutex m;
public:
  double get_balance() const { return balance_; }
  void deposit(double amt){ std::lock_guard<std::mutex> l(m); balance_+=amt; }
  void withdraw(double amt){ std::lock_guard<std::mutex> l(m); if(amt>balance_) throw std::runtime_error("overdraw"); balance_-=amt; }
};
}
