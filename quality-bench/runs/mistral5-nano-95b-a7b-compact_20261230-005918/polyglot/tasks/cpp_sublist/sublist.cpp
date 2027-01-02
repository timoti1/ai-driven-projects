#include "sublist.h"

#include <algorithm>

namespace sublist {
namespace {

bool contains(const std::vector<int>& outer, const std::vector<int>& inner) {
  if (inner.empty()) return true;
  if (inner.size() > outer.size()) return false;
  return std::search(outer.begin(), outer.end(), inner.begin(), inner.end()) != outer.end();
}

}  // namespace

Relation sublist(const std::vector<int>& list_a, const std::vector<int>& list_b) {
  if (list_a == list_b) return Relation::EQUAL;
  if (list_a.empty()) return Relation::SUBLIST;
  if (list_b.empty()) return Relation::SUPERLIST;
  const bool a_in_b = contains(list_b, list_a);
  const bool b_in_a = contains(list_a, list_b);
  if (a_in_b && b_in_a) return Relation::EQUAL;
  if (a_in_b) return Relation::SUBLIST;
  if (b_in_a) return Relation::SUPERLIST;
  return Relation::UNEQUAL;
}

Relation check_lists(const std::vector<int>& list_a, const std::vector<int>& list_b) {
  return sublist(list_a, list_b);
}

Relation relationship(const std::vector<int>& list_a, const std::vector<int>& list_b) {
  return sublist(list_a, list_b);
}

}  // namespace sublist
