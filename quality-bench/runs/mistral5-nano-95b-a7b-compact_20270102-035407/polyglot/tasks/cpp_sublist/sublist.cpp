#include "sublist.h"
namespace sublist {
static bool contains(const std::vector<int>& big, const std::vector<int>& small) {
  if (small.empty()) return true;
  if (small.size() > big.size()) return false;
  for (std::size_t start = 0; start + small.size() <= big.size(); ++start) {
    bool match = true;
    for (std::size_t i = 0; i < small.size(); ++i) if (big[start + i] != small[i]) { match = false; break; }
    if (match) return true;
  }
  return false;
}
ListRelation compare(const std::vector<int>& first, const std::vector<int>& second) {
  if (first == second) return ListRelation::EQUAL;
  if (contains(first, second)) return ListRelation::SUPERLIST;
  if (contains(second, first)) return ListRelation::SUBLIST;
  return ListRelation::UNEQUAL;
}
ListRelation classify(const std::vector<int>& first, const std::vector<int>& second) { return compare(first, second); }
}
