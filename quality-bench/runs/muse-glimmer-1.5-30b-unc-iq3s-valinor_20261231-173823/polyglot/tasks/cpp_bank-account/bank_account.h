#pragma once
#include <mutex>
#include <stdexcept>
namespace Bankaccount {
class Bankaccount {
 public: void open(); void close(); int get_balance() const; void deposit(int); void withdraw(int);
 private: mutable std::mutex m_; bool open_=false; int balance_=0;
};
}