#if !defined(ALL_YOUR_BASE_H)
#define ALL_YOUR_BASE_H

#include <vector>

namespace all_your_base {

std::vector<int> convert(std::vector<int> digits, int input_base, int output_base);
std::vector<int> convert_to_base(std::vector<int> digits, int input_base, int output_base);

}  // namespace all_your_base

#endif  // ALL_YOUR_BASE_H
