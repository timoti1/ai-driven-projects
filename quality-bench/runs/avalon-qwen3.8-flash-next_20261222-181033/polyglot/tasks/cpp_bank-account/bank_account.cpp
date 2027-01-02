#include "bank_account.h"

#include <stdexcept>

namespace Bankaccount {

Bankaccount::Bankaccount() : balance_(0.0), open_(false) {}

void Bankaccount::open() {
    std::lock_guard<std::mutex> guard(mutex_);
    if (open_) {
        throw std::domain_error("account is already open");
    }
    balance_ = 0.0;
    open_ = true;
}

void Bankaccount::close() {
    std::lock_guard<std::mutex> guard(mutex_);
    if (!open_) {
        throw std::domain_error("account is not open");
    }
    open_ = false;
}

double Bankaccount::balance() const {
    std::lock_guard<std::mutex> guard(mutex_);
    if (!open_) {
        throw std::domain_error("account is not open");
    }
    return balance_;
}

void Bankaccount::deposit(double amount) {
    std::lock_guard<std::mutex> guard(mutex_);
    if (!open_) {
        throw std::domain_error("account is not open");
    }
    if (amount < 0) {
        throw std::domain_error("cannot deposit a negative amount");
    }
    balance_ += amount;
}

void Bankaccount::withdraw(double amount) {
    std::lock_guard<std::mutex> guard(mutex_);
    if (!open_) {
        throw std::domain_error("account is not open");
    }
    if (amount < 0) {
        throw std::domain_error("cannot withdraw a negative amount");
    }
    if (amount > balance_) {
        throw std::domain_error("cannot withdraw more than available balance");
    }
    balance_ -= amount;
}

}  // namespace Bankaccount
