#pragma once
#include <string>
#include <stdexcept>
namespace phone_number {
class PhoneNumber {
 public: explicit PhoneNumber(const std::string&); std::string number() const;
 private: std::string digits_;
};
}