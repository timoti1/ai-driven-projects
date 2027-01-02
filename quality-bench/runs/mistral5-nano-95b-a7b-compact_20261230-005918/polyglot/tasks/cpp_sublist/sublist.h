#pragma once

#include <vector>

namespace sublist {

enum class Relation { EQUAL, SUBLIST, SUPERLIST, UNEQUAL };
using Category = Relation;

Relation sublist(const std::vector<int>& list_a, const std::vector<int>& list_b);
Relation check_lists(const std::vector<int>& list_a, const std::vector<int>& list_b);
Relation relationship(const std::vector<int>& list_a, const std::vector<int>& list_b);

}  // namespace sublist
