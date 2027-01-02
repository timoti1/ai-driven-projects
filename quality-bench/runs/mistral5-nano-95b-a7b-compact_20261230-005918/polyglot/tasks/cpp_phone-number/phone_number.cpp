#include "phone_number.h"

#include <cctype>
#include <stdexcept>

namespace phone_number {

std::string clean(const std::string& phone_number) {
  std::string digits;
  for (unsigned char character : phone_number) {
    if (std::isalpha(character)) throw std::invalid_argument("Letters are not permitted");
    if (std::isdigit(character)) digits += static_cast<char>(character);
    else if (std::string(" ()-.+").find(character) == std::string::npos) {
      throw std::invalid_argument("Invalid punctuation");
    }
  }
  if (digits.size() < 10) throw std::invalid_argument("Too few digits");
  if (digits.size() > 11) throw std::invalid_argument("Too many digits");
  if (digits.size() == 11) {
    if (digits.front() != '1') throw std::invalid_argument("Country code must be 1");
    digits.erase(digits.begin());
  }
  if (digits[0] == '0' || digits[0] == '1') throw std::invalid_argument("Invalid area code");
  if (digits[3] == '0' || digits[3] == '1') throw std::invalid_argument("Invalid exchange code");
  return digits;
}

std::string clean_phone_number(const std::string& phone_number) { return clean(phone_number); }

}  // namespace phone_number
