#include "yacht.h"
#include <algorithm>
#include <map>
#include <stdexcept>
namespace yacht {
int score(const std::vector<int>& dice, Category category) {
  if (dice.size() != 5) throw std::invalid_argument("five dice required");
  int sum = 0;
  std::map<int, int> counts;
  for (int die : dice) { if (die < 1 || die > 6) throw std::invalid_argument("invalid die"); sum += die; ++counts[die]; }
  int face = static_cast<int>(category) + 1;
  if (static_cast<int>(category) <= static_cast<int>(Category::SIXES)) {
    return counts.count(face) ? face * counts[face] : 0;
  }
  switch (category) {
    case Category::FULL_HOUSE:
      if (counts.size() == 2) { int a = counts.begin()->second, b = counts.rbegin()->second; if ((a == 3 && b == 2) || (a == 2 && b == 3)) return sum; }
      return 0;
    case Category::FOUR_OF_A_KIND:
      for (const auto& entry : counts) if (entry.second >= 4) return sum;
      return 0;
    case Category::LITTLE_STRAIGHT:
      return counts.size() == 5 && counts.count(1) && counts.count(2) && counts.count(3) && counts.count(4) && counts.count(5) ? 30 : 0;
    case Category::BIG_STRAIGHT:
      return counts.size() == 5 && counts.count(2) && counts.count(3) && counts.count(4) && counts.count(5) && counts.count(6) ? 30 : 0;
    case Category::CHOICE: return sum;
    case Category::YACHT: return counts.size() == 1 ? 50 : 0;
    default: return 0;
  }
}
int score(const std::vector<int>& dice, const std::string& category) {
  static const std::map<std::string, Category> categories = {
    {"ones",Category::ONES},{"twos",Category::TWOS},{"threes",Category::THREES},{"fours",Category::FOURS},{"fives",Category::FIVES},{"sixes",Category::SIXES},
    {"full house",Category::FULL_HOUSE},{"four of a kind",Category::FOUR_OF_A_KIND},{"little straight",Category::LITTLE_STRAIGHT},{"big straight",Category::BIG_STRAIGHT},{"choice",Category::CHOICE},{"yacht",Category::YACHT}};
  auto it = categories.find(category);
  if (it == categories.end()) throw std::invalid_argument("invalid category");
  return score(dice, it->second);
}
}
