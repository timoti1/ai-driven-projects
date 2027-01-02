#include "yacht.h"

#include <algorithm>
#include <cctype>
#include <map>

namespace yacht {

namespace {

std::string normalize(const std::string& text) {
    std::string result;
    for (char value : text) {
        if (value == '_' || value == ' ') {
            result.push_back('_');
        } else {
            result.push_back(static_cast<char>(std::tolower(static_cast<unsigned char>(value))));
        }
    }
    return result;
}

int sum_of(const std::vector<int>& dice, int face) {
    int total = 0;
    for (int die : dice) {
        if (die == face) {
            total += face;
        }
    }
    return total;
}

bool has_count(const std::vector<int>& dice, int count) {
    for (int face = 1; face <= 6; ++face) {
        int occurrences = 0;
        for (int die : dice) {
            if (die == face) {
                occurrences += 1;
            }
        }
        if (occurrences >= count) {
            return true;
        }
    }
    return false;
}

int total_of(const std::vector<int>& dice) {
    int sum = 0;
    for (int die : dice) {
        sum += die;
    }
    return sum;
}

bool is_straight(const std::vector<int>& dice, int low) {
    std::vector<int> sorted = dice;
    std::sort(sorted.begin(), sorted.end());
    for (std::size_t index = 0; index < sorted.size(); ++index) {
        if (sorted[index] != low + static_cast<int>(index)) {
            return false;
        }
    }
    return true;
}

Category category_from(const std::string& text) {
    static const std::map<std::string, Category> names = {
        {"ones", Category::ones},
        {"twos", Category::twos},
        {"threes", Category::threes},
        {"fours", Category::fours},
        {"fives", Category::fives},
        {"sixes", Category::sixes},
        {"full_house", Category::full_house},
        {"four_of_a_kind", Category::four_of_a_kind},
        {"yacht", Category::yacht},
        {"little_straight", Category::little_straight},
        {"big_straight", Category::big_straight},
        {"choice", Category::choice},
    };
    const auto it = names.find(normalize(text));
    if (it == names.end()) {
        return Category::choice;
    }
    return it->second;
}

}  // namespace

int score(const std::vector<int>& dice, Category category) {
    switch (category) {
        case Category::ones: return sum_of(dice, 1);
        case Category::twos: return sum_of(dice, 2);
        case Category::threes: return sum_of(dice, 3);
        case Category::fours: return sum_of(dice, 4);
        case Category::fives: return sum_of(dice, 5);
        case Category::sixes: return sum_of(dice, 6);
        case Category::full_house: {
            bool three = false;
            bool two = false;
            for (int face = 1; face <= 6; ++face) {
                int occurrences = 0;
                for (int die : dice) {
                    if (die == face) {
                        occurrences += 1;
                    }
                }
                if (occurrences == 3) three = true;
                if (occurrences == 2) two = true;
            }
            return (three && two) ? total_of(dice) : 0;
        }
        case Category::four_of_a_kind:
            if (!has_count(dice, 4)) {
                return 0;
            }
            for (int face = 1; face <= 6; ++face) {
                int occurrences = 0;
                for (int die : dice) {
                    if (die == face) {
                        occurrences += 1;
                    }
                }
                if (occurrences >= 4) {
                    return face * 4;
                }
            }
            return 0;
        case Category::yacht: return has_count(dice, 5) ? total_of(dice) : 0;
        case Category::little_straight: return is_straight(dice, 1) ? 30 : 0;
        case Category::big_straight: return is_straight(dice, 2) ? 30 : 0;
        case Category::choice: return total_of(dice);
    }
    return 0;
}

int score(const std::vector<int>& dice, const std::string& category) {
    return score(dice, category_from(category));
}

int score(const std::string& category, const std::vector<int>& dice) {
    return score(dice, category_from(category));
}

}  // namespace yacht
