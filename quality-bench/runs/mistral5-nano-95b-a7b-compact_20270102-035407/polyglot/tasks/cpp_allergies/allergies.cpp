#include "allergies.h"
namespace allergies {
Allergies::Allergies(unsigned int score) : score_(score) {}
bool Allergies::allergic_to(const std::string& allergen) const {
  const std::vector<std::pair<std::string, unsigned int>> items = {
    {"eggs",1},{"peanuts",2},{"shellfish",4},{"strawberries",8},
    {"tomatoes",16},{"chocolate",32},{"pollen",64},{"cats",128}};
  for (const auto& item : items) if (item.first == allergen) return (score_ & item.second) != 0;
  return false;
}
std::vector<std::string> Allergies::allergies() const {
  const std::vector<std::pair<std::string, unsigned int>> items = {
    {"eggs",1},{"peanuts",2},{"shellfish",4},{"strawberries",8},
    {"tomatoes",16},{"chocolate",32},{"pollen",64},{"cats",128}};
  std::vector<std::string> result;
  for (const auto& item : items) if (score_ & item.second) result.push_back(item.first);
  return result;
}
}
