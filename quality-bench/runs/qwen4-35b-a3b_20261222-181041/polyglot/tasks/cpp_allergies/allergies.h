#if !defined(ALLERGIES_H)
#define ALLERGIES_H

#include <string>
#include <unordered_set>

namespace allergies {

class AllergyScore {
public:
  explicit AllergyScore(unsigned int score);

  bool allergic_to(const std::string& allergen) const;
  std::unordered_set<std::string> allergens() const;

  unsigned int score() const { return _score; }

private:
  unsigned int _score;
};

}  // namespace allergies

#endif // ALLERGIES_H