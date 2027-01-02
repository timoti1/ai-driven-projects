#pragma once

#include <string>
#include <vector>

namespace sublist {

enum class ListComparison { Equal, Sublist, Superlist, Unequal };

ListComparison list(const std::vector<int>& a, const std::vector<int>& b);

std::string to_string(ListComparison comparison);

}  // namespace sublist