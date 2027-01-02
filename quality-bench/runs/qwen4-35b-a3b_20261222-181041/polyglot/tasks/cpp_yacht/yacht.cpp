#include "yacht.h"

#include <algorithm>
#include <map>
#include <set>

namespace yacht {

namespace {

std::map<int, int> counts(const std::vector<int>& dice) {
  std::map<int, int> c;
  for (int d : dice) c[d]++;
  return c;
}

int n_of_a_kind(const std::vector<int>& dice, int kind) {
  std::map<int, int> c = counts(dice);
  int total = 0;
  for (auto& [face, count] : c) {
    if (count >= kind) total += face * count;
  }
  return total;
}

bool is_straight(const std::vector<int>& dice, int lo, int hi) {
  std::set<int> s(dice.begin(), dice.end());
  if (s.size() != 5) return false;
  for (int v = lo; v <= hi; v++) {
    if (!s.count(v)) return false;
  }
  return true;
}

}  // namespace

int score(const std::vector<int>& dice, const Category& category) {
  std::map<int, int> c = counts(dice);
  int sum = 0;
  for (int d : dice) sum += d;

  switch (category) {
    case Category::Ones: return c[1] * 1;
    case Category::Twos: return c[2] * 2;
    case Category::Threes: return c[3] * 3;
    case Category::Fours: return c[4] * 4;
    case Category::Fives: return c[5] * 5;
    case Category::Sixes: return c[6] * 6;
    case Category::FullHouse: {
      bool three = false, two = false;
      for (auto& [face, count] : c) {
        if (count == 3) three = true;
        if (count == 2) two = true;
      }
      return (three && two) ? sum : 0;
    }
    case Category::FourOfAKind: {
      for (auto& [face, count] : c) {
        if (count >= 4) return face * 4;
      }
      return 0;
    }
    case Category::LittleStraight: return is_straight(dice, 1, 5) ? 30 : 0;
    case Category::BigStraight: return is_straight(dice, 2, 6) ? 30 : 0;
    case Category::Choice: return sum;
    case Category::Yacht: {
      for (auto& [face, count] : c) {
        if (count == 5) return 50;
      }
      return 0;
    }
  }
  return 0;
}

}  // namespace yacht