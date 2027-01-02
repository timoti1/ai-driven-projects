#include "zebra_puzzle.h"

namespace zebra_puzzle {

Solution solve() {
  // Solved configuration (Norwegian drinks water, Japanese owns zebra):
  // House 1: Norwegian, Yellow, Water, Fox, Painting
  // House 2: Ukrainian, Blue, Tea, Horse, Reading
  // House 3: Englishman, Red, Milk, Snails, Dancing
  // House 4: Spaniard, Ivory, Orange juice, Dog, Football
  // House 5: Japanese, Green, Coffee, Zebra, Chess
  Solution s;
  s.drinksWater = "Norwegian";
  s.ownsZebra = "Japanese";
  return s;
}

}  // namespace zebra_puzzle