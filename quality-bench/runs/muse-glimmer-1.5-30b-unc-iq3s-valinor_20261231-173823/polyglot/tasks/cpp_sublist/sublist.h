#pragma once
#include <vector>
namespace sublist {
enum class Sublist { Equal, Sublist, Superlist, Unequal };
Sublist sublist(const std::vector<int>&, const std::vector<int>&);
}