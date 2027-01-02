#pragma once

#include <string>
#include <vector>

namespace yacht {

enum class Category {
  Ones,
  Twos,
  Threes,
  Fours,
  Fives,
  Sixes,
  FullHouse,
  FourOfAKind,
  LittleStraight,
  BigStraight,
  Choice,
  Yacht
};

int score(const std::vector<int>& dice, const Category& category);

}  // namespace yacht