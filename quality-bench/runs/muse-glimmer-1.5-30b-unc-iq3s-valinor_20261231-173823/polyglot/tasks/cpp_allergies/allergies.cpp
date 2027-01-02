#include "allergies.h"
namespace allergies {
Allergies::Allergies(int score):score_(score){}
bool Allergies::is_allergic_to(Allergen a) const { return (score_>>static_cast<int>(a))&1; }
std::vector<Allergen> Allergies::allergens() const { std::vector<Allergen> out; for(int i=0;i<8;i++) if((score_>>i)&1) out.push_back(static_cast<Allergen>(i)); return out; }
}