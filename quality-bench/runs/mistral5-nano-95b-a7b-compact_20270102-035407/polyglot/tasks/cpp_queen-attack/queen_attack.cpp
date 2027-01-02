#include "queen_attack.h"
#include <cstdlib>
#include <stdexcept>
namespace queen_attack {
Queen::Queen(int row, int column) : row(row), column(column) {
  if (row < 0 || row > 7 || column < 0 || column > 7) throw std::invalid_argument("invalid position");
}
bool Queen::can_attack(const Queen& other) const {
  return row == other.row || column == other.column || std::abs(row - other.row) == std::abs(column - other.column);
}
bool can_attack(const Queen& first, const Queen& second) { return first.can_attack(second); }
}
