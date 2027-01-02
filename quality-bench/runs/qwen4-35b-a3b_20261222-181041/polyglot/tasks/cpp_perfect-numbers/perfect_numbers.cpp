#include "perfect_numbers.h"

namespace perfect_numbers {

Classification classify(int number) {
  if (number <= 0) throw std::domain_error("classification is not possible for negative/zero inputs");
  long long sum = 0;
  for (int i = 1; i < number; i++) {
    if (number % i == 0) sum += i;
  }
  if (sum == number) return Classification::Perfect;
  if (sum > number) return Classification::Abundant;
  return Classification::Deficient;
}

}  // namespace perfect_numbers