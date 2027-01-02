#include "all_your_base.h"
#include <stdexcept>
namespace all_your_base {
std::vector<int> convert_base(int from_base, std::vector<int> digits, int to_base) {
  if (from_base < 2 || to_base < 2 || digits.empty()) throw std::invalid_argument("invalid base or digits");
  long long value = 0;
  for (int digit : digits) {
    if (digit < 0 || digit >= from_base) throw std::invalid_argument("digit outside base");
    value = value * from_base + digit;
  }
  if (value == 0) return {0};
  std::vector<int> result;
  while (value > 0) { result.insert(result.begin(), static_cast<int>(value % to_base)); value /= to_base; }
  return result;
}
}
