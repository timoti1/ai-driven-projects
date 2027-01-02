#include "bank_account.h"
namespace Bankaccount {
void Bankaccount::open(){ std::lock_guard<std::mutex> l(m_); if(open_) throw std::runtime_error("open"); open_=true; balance_=0; }
void Bankaccount::close(){ std::lock_guard<std::mutex> l(m_); if(!open_) throw std::runtime_error("not open"); open_=false; }
int Bankaccount::get_balance() const { std::lock_guard<std::mutex> l(m_); if(!open_) throw std::runtime_error("not open"); return balance_; }
void Bankaccount::deposit(int amount){ std::lock_guard<std::mutex> l(m_); if(!open_||amount<0) throw std::runtime_error("invalid"); balance_+=amount; }
void Bankaccount::withdraw(int amount){ std::lock_guard<std::mutex> l(m_); if(!open_||amount<0||amount>balance_) throw std::runtime_error("invalid"); balance_-=amount; }
}