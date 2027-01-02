#include "allergies.h"

#include <algorithm>

namespace allergies {

namespace {
struct AllergenInfo {
  const char* name;
  unsigned int value;
};

const AllergenInfo ALLERGENS[] = {
    {"eggs", 1},        {"peanuts", 2},      {"shellfish", 4},
    {"strawberries", 8}, {"tomatoes", 16},   {"chocolate", 32},
    {"pollen", 64},     {"cats", 128},
};

std::unordered_set<std::string> known_allergens() {
  std::unordered_set<std::string> set;
  for (const auto& a : ALLERGENS) set.emplace(a.name);
  return set;
}
}  // namespace

AllergyScore::AllergyScore(unsigned int score) : _score(score) {}

bool AllergyScore::allergic_to(const std::string& allergen) const {
  auto known = known_allergens();
  if (known.find(allergen) == known.end()) return false;
  for (const auto& a : ALLERGENS) {
    if (std::string(a.name) == allergen) {
      return (_score & a.value) != 0;
    }
  }
  return false;
}

std::unordered_set<std::string> AllergyScore::allergens() const {
  std::unordered_set<std::string> result;
  for (const auto& a : ALLERGENS) {
    if ((_score & a.value) != 0) result.emplace(a.name);
  }
  return result;
}

}  // namespace allergies