#include "allergies.h"

#include <utility>
#include <vector>

namespace allergies {

namespace {

const std::vector<std::pair<std::string, unsigned int>>& allergens() {
    static const std::vector<std::pair<std::string, unsigned int>> items = {
        {"eggs", 1},
        {"peanuts", 2},
        {"shellfish", 4},
        {"strawberries", 8},
        {"tomatoes", 16},
        {"chocolate", 32},
        {"pollen", 64},
        {"cats", 128},
    };
    return items;
}

}  // namespace

allergy_list::allergy_list(unsigned int score) : score_(score) {}

bool allergy_list::allergies(const std::string& item) const {
    for (const auto& entry : allergens()) {
        if (entry.first == item) {
            return (score_ & entry.second) != 0;
        }
    }
    return false;
}

bool allergy_list::is_allergic_to(const std::string& item) const {
    return allergies(item);
}

std::unordered_set<std::string> allergy_list::list() const {
    std::unordered_set<std::string> result;
    for (const auto& entry : allergens()) {
        if ((score_ & entry.second) != 0) {
            result.emplace(entry.first);
        }
    }
    return result;
}

}  // namespace allergies
