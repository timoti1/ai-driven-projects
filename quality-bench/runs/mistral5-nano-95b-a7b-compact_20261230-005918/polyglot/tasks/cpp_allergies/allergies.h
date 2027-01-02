#if !defined(ALLERGIES_H)
#define ALLERGIES_H

#include <vector>

namespace allergies {

enum class Allergen {
  EGGS = 1,
  PEANUTS = 2,
  SHELLFISH = 4,
  STRAWBERRIES = 8,
  TOMATOES = 16,
  CHOCOLATE = 32,
  POLLEN = 64,
  CATS = 128,
};

class Allergies {
 public:
  explicit Allergies(unsigned int score);
  bool is_allergic_to(Allergen allergen) const;
  std::vector<Allergen> get_allergies() const;

 private:
  unsigned int score_;
};

}  // namespace allergies

#endif  // ALLERGIES_H
