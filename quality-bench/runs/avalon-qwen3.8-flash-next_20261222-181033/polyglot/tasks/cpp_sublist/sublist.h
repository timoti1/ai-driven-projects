#pragma once

#include <string>
#include <vector>

namespace sublist {

enum class List_comparison { equal, unequal, sublist, superlist };

List_comparison list_comparison(const std::vector<int>& left,
                                const std::vector<int>& right);

List_comparison comparison(const std::vector<int>& left, const std::vector<int>& right);

}  // namespace sublist
