#pragma once
#include <vector>
namespace yacht {
enum class Category { Ones, Twos, Threes, Fours, Fives, Sixes, FullHouse, FourOfAKind, LittleStraight, BigStraight, Choice, Yacht };
int yacht(const std::vector<int>&, Category);
}