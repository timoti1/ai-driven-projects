#include "phone_number.h"
#include <cctype>
#include <stdexcept>
namespace phone_number {
static std::string clean(const std::string& input) {
  for (unsigned char c : input) if (std::isalpha(c)) throw std::invalid_argument("letters not permitted");
  std::string digits;
  for (char c : input) {
    if (std::isdigit(static_cast<unsigned char>(c))) digits += c;
    else if (c != ' ' && c != '-' && c != '.' && c != '(' && c != ')' && c != '+') throw std::invalid_argument("punctuations not permitted");
  }
  if (digits.size() < 10) throw std::invalid_argument("must not be fewer than 10 digits");
  if (digits.size() > 11) throw std::invalid_argument("must not be greater than 11 digits");
  if (digits.size() == 11) {
    if (digits[0] != '1') throw std::invalid_argument("11 digits must start with 1");
    digits.erase(0, 1);
  }
  if (digits[0] == '0') throw std::invalid_argument("area code cannot start with zero");
  if (digits[0] == '1') throw std::invalid_argument("area code cannot start with one");
  if (digits[3] == '0') throw std::invalid_argument("exchange code cannot start with zero");
  if (digits[3] == '1') throw std::invalid_argument("exchange code cannot start with one");
  return digits;
}
PhoneNumber::PhoneNumber(const std::string& number) : number_(clean(number)) {}
std::string PhoneNumber::number() const { return number_; }
std::string clean_number(const std::string& number) { return clean(number); }
}
