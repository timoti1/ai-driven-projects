#include "yacht.h"

#include <algorithm>
#include <numeric>
#include <stdexcept>

namespace yacht {
namespace {

int calculate(const std::vector<int>& dice, Category category) {
  if (dice.size() != 5 || std::any_of(dice.begin(), dice.end(), [](int die) { return die < 1 || die > 6; })) {
    throw std::invalid_argument("Yacht needs five dice valued from one through six");
  }
  int counts[7] = {};
  for (int die : dice) ++counts[die];
  const int total = std::accumulate(dice.begin(), dice.end(), 0);
  switch (category) {
    case Category::ONES: return counts[1];
    case Category::TWOS: return 2 * counts[2];
    case Category::THREES: return 3 * counts[3];
    case Category::FOURS: return 4 * counts[4];
    case Category::FIVES: return 5 * counts[5];
    case Category::SIXES: return 6 * counts[6];
    case Category::FULL_HOUSE: {
      int three = 0;
      int two = 0;
      for (int face = 1; face <= 6; ++face) {
        if (counts[face] == 3) ++three;
        if (counts[face] == 2) ++two;
      }
      return three == 1 && two == 1 ? total : 0;
    }
    case Category::FOUR_OF_A_KIND: {
      for (int face = 1; face <= 6; ++face) {
        if (counts[face] >= 4) return 4 * face;
      }
      return 0;
    }
    case Category::LITTLE_STRAIGHT: {
      bool straight = true;
      for (int face = 1; face <= 5; ++face) straight = straight && counts[face] == 1;
      return straight ? 30 : 0;
    }
    case Category::BIG_STRAIGHT: {
      bool straight = true;
      for (int face = 2; face <= 6; ++face) straight = straight && counts[face] == 1;
      return straight ? 30 : 0;
    }
    case Category::CHOICE: return total;
    case Category::YACHT: {
      for (int face = 1; face <= 6; ++face) if (counts[face] == 5) return 50;
      return 0;
    }
  }
  return 0;
}

}  // namespace

int score(const std::vector<int>& dice, Category category) { return calculate(dice, category); }
int score(const std::array<int, 5>& dice, Category category) {
  return calculate(std::vector<int>(dice.begin(), dice.end()), category);
}

}  // namespace yacht
