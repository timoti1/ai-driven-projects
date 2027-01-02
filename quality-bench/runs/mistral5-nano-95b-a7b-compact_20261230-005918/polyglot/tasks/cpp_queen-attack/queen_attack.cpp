#include "queen_attack.h"

#include <cstdlib>
#include <stdexcept>

namespace queen_attack {
namespace {

void validate(int row, int column) {
  if (row < 0 || row > 7 || column < 0 || column > 7) {
    throw std::invalid_argument("Queen position is outside the board");
  }
}

}  // namespace

QueenAttack::QueenAttack(int white_row, int white_column, int black_row, int black_column)
    : white_row_(white_row), white_column_(white_column), black_row_(black_row), black_column_(black_column) {
  validate(white_row_, white_column_);
  validate(black_row_, black_column_);
}

QueenAttack::QueenAttack(std::pair<int, int> white, std::pair<int, int> black)
    : QueenAttack(white.first, white.second, black.first, black.second) {}

bool QueenAttack::can_attack() const {
  return white_row_ == black_row_ || white_column_ == black_column_ ||
         std::abs(white_row_ - black_row_) == std::abs(white_column_ - black_column_);
}

bool can_attack(int white_row, int white_column, int black_row, int black_column) {
  return QueenAttack(white_row, white_column, black_row, black_column).can_attack();
}

bool can_attack(std::pair<int, int> white, std::pair<int, int> black) {
  return QueenAttack(white, black).can_attack();
}

bool can_attack(const QueenAttack& queens) { return queens.can_attack(); }

}  // namespace queen_attack
