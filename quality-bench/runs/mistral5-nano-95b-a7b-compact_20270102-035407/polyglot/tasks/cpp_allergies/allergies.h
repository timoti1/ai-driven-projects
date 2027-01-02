#if !defined(ALLERGIES_H)
#define ALLERGIES_H
#include <string>
#include <vector>
namespace allergies {
class Allergies {
 public:
  explicit Allergies(unsigned int score);
  bool allergic_to(const std::string& allergen) const;
  std::vector<std::string> allergies() const;
 private:
  unsigned int score_;
};
}
#endif
