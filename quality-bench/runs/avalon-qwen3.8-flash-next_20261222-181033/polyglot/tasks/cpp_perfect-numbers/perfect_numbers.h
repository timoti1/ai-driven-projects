#if !defined(PERFECT_NUMBERS_H)
#define PERFECT_NUMBERS_H

#include <string>

namespace perfect_numbers {

enum classification { deficient, perfect, abundant };

namespace category {
constexpr classification deficient = perfect_numbers::deficient;
constexpr classification perfect = perfect_numbers::perfect;
constexpr classification abundant = perfect_numbers::abundant;
}  // namespace category

namespace classification_of {
constexpr classification deficient = perfect_numbers::deficient;
constexpr classification perfect = perfect_numbers::perfect;
constexpr classification abundant = perfect_numbers::abundant;
}  // namespace classification_of

classification classify(int number);

}  // namespace perfect_numbers

#endif  // PERFECT_NUMBERS_H
