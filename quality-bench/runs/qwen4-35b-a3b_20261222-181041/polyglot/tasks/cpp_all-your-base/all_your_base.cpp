#include "all_your_base.h"

#include <stdexcept>

namespace all_your_base {

std::vector<int> convert(int fromBase, const std::vector<int>& digits, int toBase) {
  if (fromBase < 2) throw std::invalid_argument("invalid input base");
  if (toBase < 2) throw std::invalid_argument("invalid output base");
  for (int d : digits) {
    if (d < 0 || d >= fromBase) throw std::invalid_argument("invalid digit");
  }

  long long value = 0;
  for (int d : digits) {
    value = value * fromBase + d;
  }

  std::vector<int> result;
  if (value == 0) {
    result.push_back(0);
    return result;
  }
  while (value > 0) {
    result.insert(result.begin(), static_cast<int>(value % toBase));
    value /= toBase;
  }
  return result;
}

}  // namespace all_your_base