#include "phone_number.h"

#include <stdexcept>

namespace phone_number {

phone_number::phone_number(const std::string& input) {
    std::string digits;
    for (char value : input) {
        if (value >= '0' && value <= '9') {
            digits.push_back(value);
        } else if (value == ' ' || value == '.' || value == '-' || value == '(' ||
                   value == ')' || value == '+') {
            continue;
        } else if ((value >= 'a' && value <= 'z') || (value >= 'A' && value <= 'Z')) {
            throw std::domain_error("letters not permitted");
        } else {
            throw std::domain_error("punctuations not permitted");
        }
    }

    if (digits.size() > 11) {
        throw std::domain_error("more than 11 digits");
    }
    if (digits.size() < 10) {
        throw std::domain_error("incorrect number of digits");
    }
    if (digits.size() == 11) {
        if (digits[0] != '1') {
            throw std::domain_error("11 digits must start with 1");
        }
        digits = digits.substr(1);
    }
    if (digits[0] == '0') {
        throw std::domain_error("area code cannot start with zero");
    }
    if (digits[0] == '1') {
        throw std::domain_error("area code cannot start with one");
    }
    if (digits[3] == '0') {
        throw std::domain_error("exchange code cannot start with zero");
    }
    if (digits[3] == '1') {
        throw std::domain_error("exchange code cannot start with one");
    }
    number_ = digits;
}

std::string phone_number::number() const { return number_; }

std::string phone_number::area_code() const { return number_.substr(0, 3); }

}  // namespace phone_number
