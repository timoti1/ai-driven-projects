#include "sublist.h"

namespace sublist {

namespace {

bool is_sublist(const std::vector<int>& small, const std::vector<int>& large) {
  if (small.empty()) return true;
  if (small.size() > large.size()) return false;
  for (std::size_t i = 0; i + small.size() <= large.size(); i++) {
    bool match = true;
    for (std::size_t j = 0; j < small.size(); j++) {
      if (small[j] != large[i + j]) {
        match = false;
        break;
      }
    }
    if (match) return true;
  }
  return false;
}

}  // namespace

ListComparison list(const std::vector<int>& a, const std::vector<int>& b) {
  if (a == b) return ListComparison::Equal;
  if (is_sublist(a, b)) return ListComparison::Sublist;
  if (is_sublist(b, a)) return ListComparison::Superlist;
  return ListComparison::Unequal;
}

std::string to_string(ListComparison comparison) {
  switch (comparison) {
    case ListComparison::Equal: return "equal";
    case ListComparison::Sublist: return "sublist";
    case ListComparison::Superlist: return "superlist";
    case ListComparison::Unequal: return "unequal";
  }
  return "unequal";
}

}  // namespace sublist