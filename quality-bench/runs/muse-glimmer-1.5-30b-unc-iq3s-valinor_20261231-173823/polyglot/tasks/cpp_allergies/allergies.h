#pragma once
#include <vector>
namespace allergies {
enum class Allergen { Eggs, Nuts, Fish, Shellfish, Milk, Strawberries, Tomatoes, Chocolate, Pollen, Cats, Dogs, Hay };
class Allergies {
 public: explicit Allergies(int score); bool is_allergic_to(Allergen) const; std::vector<Allergen> allergens() const;
 private: int score_;
};
}