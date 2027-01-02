#if !defined(ALLERGIES_H)
#define ALLERGIES_H

#include <string>
#include <unordered_set>

namespace allergies {

class allergy_list {
   public:
    explicit allergy_list(unsigned int score);

    bool allergies(const std::string& item) const;
    bool is_allergic_to(const std::string& item) const;
    std::unordered_set<std::string> list() const;

   private:
    unsigned int score_;
};

}  // namespace allergies

#endif  // ALLERGIES_H
