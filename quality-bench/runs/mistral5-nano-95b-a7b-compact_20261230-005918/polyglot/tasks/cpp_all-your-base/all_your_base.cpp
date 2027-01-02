#include "all_your_base.h"

#include <stdexcept>
#include <utility>

namespace all_your_base {

std::vector<int> convert(std::vector<int> digits, int input_base, int output_base) {
  if (input_base < 2 || output_base < 2) {
    throw std::invalid_argument("Bases must be at least 2");
  }
  for (int digit : digits) {
    if (digit < 0 || digit >= input_base) {
      throw std::invalid_argument("Digit is outside the input base");
    }
  }
  long long value = 0;
  for (int digit : digits) value = value * input_base + digit;
  if (value == 0) return {0};
  std::vector<int> result;
  while (value > 0) {
    result.insert(result.begin(), static_cast<int>(value % output_base));
    value /= output_base;
  }
  return result;
}

std::vector<int> convert_to_base(std::vector<int> digits, int input_base, int output_base) {
  return convert(std::move(digits), input_base, output_base);
}

}  // namespace all_your_base
