#include "allergies.h"

namespace allergies {

Allergies::Allergies(unsigned int score) : score_(score) {}

bool Allergies::is_allergic_to(Allergen allergen) const {
  return (score_ & static_cast<unsigned int>(allergen)) != 0;
}

std::vector<Allergen> Allergies::get_allergies() const {
  const Allergen all[] = {
      Allergen::EGGS, Allergen::PEANUTS, Allergen::SHELLFISH, Allergen::STRAWBERRIES,
      Allergen::TOMATOES, Allergen::CHOCOLATE, Allergen::POLLEN, Allergen::CATS};
  std::vector<Allergen> result;
  for (Allergen allergen : all) {
    if (is_allergic_to(allergen)) result.push_back(allergen);
  }
  return result;
}

}  // namespace allergies
