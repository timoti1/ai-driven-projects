#include "phone_number.h"

#include <cctype>

namespace phone_number {

PhoneNumber clean(const std::string& raw) {
  std::string digits;
  bool has_plus = false;
  bool seen_digit = false;
  for (char c : raw) {
    if (std::isdigit(static_cast<unsigned char>(c))) {
      digits += c;
      seen_digit = true;
    } else if (c == '+' || c == '-' || c == ' ' || c == '(' || c == ')' || c == '.') {
      if (c == '+') has_plus = true;
    } else {
      throw std::invalid_argument(std::string("invalid character: ") + c);
    }
  }
  if (!seen_digit) throw std::invalid_argument("no digits");
  if (has_plus && digits.size() == 11) {
    if (digits[0] != '1') throw std::invalid_argument("unknown country code");
    digits = digits.substr(1);
  }
  if (digits.size() != 10) throw std::invalid_argument("wrong number of digits");
  if (digits[0] == '0' || digits[0] == '1') throw std::invalid_argument("bad area code");
  if (digits[3] == '0' || digits[3] == '1') throw std::invalid_argument("bad exchange code");
  return PhoneNumber(digits);
}

PhoneNumber::PhoneNumber(const std::string& raw) : _number(raw) {
  for (char c : raw) {
    if (!std::isdigit(static_cast<unsigned char>(c))) {
      throw std::invalid_argument("non-digit in number");
    }
  }
  if (raw.size() != 10) throw std::invalid_argument("wrong length");
}

std::string PhoneNumber::pretty() const {
  return "(" + _number.substr(0, 3) + ") " + _number.substr(3, 3) + "-" + _number.substr(6);
}

}  // namespace phone_number