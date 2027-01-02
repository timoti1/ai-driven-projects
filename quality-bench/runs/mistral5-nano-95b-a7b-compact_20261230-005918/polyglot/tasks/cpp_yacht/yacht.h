#pragma once

#include <array>
#include <vector>

namespace yacht {

enum class Category {
  ONES,
  TWOS,
  THREES,
  FOURS,
  FIVES,
  SIXES,
  FULL_HOUSE,
  FOUR_OF_A_KIND,
  LITTLE_STRAIGHT,
  BIG_STRAIGHT,
  CHOICE,
  YACHT,
};
using YachtCategory = Category;

int score(const std::vector<int>& dice, Category category);
int score(const std::array<int, 5>& dice, Category category);

}  // namespace yacht
