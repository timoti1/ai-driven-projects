#include "all_your_base.h"

#include <stdexcept>

namespace all_your_base {

std::vector<int> convert(int input_base, const std::vector<int>& input_digits,
                         int output_base) {
    if (input_base < 2 || output_base < 2) {
        throw std::domain_error("input base must be >= 2");
    }
    for (int digit : input_digits) {
        if (digit < 0 || digit >= input_base) {
            throw std::domain_error("all digits must satisfy 0 <= d < input base");
        }
    }

    long long value = 0;
    for (int digit : input_digits) {
        value = value * input_base + digit;
    }

    std::vector<int> result;
    if (value == 0) {
        return result;
    }
    while (value > 0) {
        result.push_back(static_cast<int>(value % output_base));
        value /= output_base;
    }
    std::vector<int> reversed;
    reversed.reserve(result.size());
    for (auto it = result.rbegin(); it != result.rend(); ++it) {
        reversed.push_back(*it);
    }
    return reversed;
}

std::vector<int> convert_to_digits(int input_base,
                                   const std::vector<int>& input_digits,
                                   int output_base) {
    return convert(input_base, input_digits, output_base);
}

}  // namespace all_your_base
