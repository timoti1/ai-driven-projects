#if !defined(PERFECT_NUMBERS_H)
#define PERFECT_NUMBERS_H

#include <stdexcept>

namespace perfect_numbers {

enum class Classification { Perfect = 0, Abundant = 1, Deficient = 2 };

Classification classify(int number);

}  // namespace perfect_numbers

#endif  // PERFECT_NUMBERS_H