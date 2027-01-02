#pragma once

#include <string>
#include <vector>

namespace yacht {

enum class Category {
    ones,
    twos,
    threes,
    fours,
    fives,
    sixes,
    full_house,
    four_of_a_kind,
    yacht,
    little_straight,
    big_straight,
    choice,
};

inline constexpr Category ones = Category::ones;
inline constexpr Category twos = Category::twos;
inline constexpr Category threes = Category::threes;
inline constexpr Category fours = Category::fours;
inline constexpr Category fives = Category::fives;
inline constexpr Category sixes = Category::sixes;
inline constexpr Category full_house = Category::full_house;
inline constexpr Category four_of_a_kind = Category::four_of_a_kind;
inline constexpr Category yacht = Category::yacht;
inline constexpr Category little_straight = Category::little_straight;
inline constexpr Category big_straight = Category::big_straight;
inline constexpr Category choice = Category::choice;

int score(const std::vector<int>& dice, const std::string& category);
int score(const std::vector<int>& dice, Category category);
int score(const std::string& category, const std::vector<int>& dice);

}  // namespace yacht
