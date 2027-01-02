#pragma once
#include <vector>
#include <stdexcept>
namespace all_your_base {
std::vector<int> convert(int base_from, int base_to, const std::vector<int>& digits);
}