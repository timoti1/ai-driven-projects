#pragma once
#include <vector>
#include <string>
namespace allergies {
enum class Allergy { eggs=1, peanuts=2, shellfish=4, strawberries=8, tomatoes=16, chocolate=32, pollen=64, cats=128, dogs=256, latex=512 };
class Allergies {
  unsigned int score;
public:
  explicit Allergies(unsigned int s): score(s) {}
  bool allergic_to(Allergy a) const { return (score & static_cast<unsigned int>(a))!=0; }
  std::vector<Allergy> list() const { std::vector<Allergy> out; for(int i=0;i<10;i++){ auto a=static_cast<Allergy>(1<<i); if(allergic_to(a)) out.push_back(a);} return out; }
  unsigned int get_score() const { return score; }
};
bool has_allergy(unsigned int score, Allergy a){ return (score & static_cast<unsigned int>(a))!=0; }
std::vector<Allergy> list_allergies(unsigned int score){ std::vector<Allergy> out; for(int i=0;i<10;i++){ auto a=static_cast<Allergy>(1<<i); if((score&(1<<i))) out.push_back(a);} return out; }
}
