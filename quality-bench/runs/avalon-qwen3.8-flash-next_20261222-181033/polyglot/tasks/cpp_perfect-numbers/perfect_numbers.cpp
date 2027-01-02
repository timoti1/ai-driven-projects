#include "perfect_numbers.h"

#include <cmath>
#include <stdexcept>

namespace perfect_numbers {

classification classify(int number) {
    if (number <= 0) {
        throw std::domain_error("the number must be positive");
    }
    if (number == 1) {
        return deficient;
    }
    long long sum = 1;
    const long long limit = static_cast<long long>(std::sqrt(number));
    for (long long divisor = 2; divisor <= limit; ++divisor) {
        if (number % divisor == 0) {
            sum += divisor;
            const long long other = number / divisor;
            if (other != divisor) {
                sum += other;
            }
        }
    }
    if (sum == number) {
        return perfect;
    }
    return sum > number ? abundant : deficient;
}

}  // namespace perfect_numbers
