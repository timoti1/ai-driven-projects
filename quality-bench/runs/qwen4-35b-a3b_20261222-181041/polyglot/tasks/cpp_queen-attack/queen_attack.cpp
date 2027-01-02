#include "queen_attack.h"

#include <cstdlib>
#include <stdexcept>

namespace queen_attack {

ChessBoard::ChessBoard(std::pair<int, int> white, std::pair<int, int> black)
    : _white(white), _black(black) {
  for (auto& p : {white, black}) {
    if (p.first < 0 || p.first > 7 || p.second < 0 || p.second > 7) {
      throw std::invalid_argument("position out of bounds");
    }
  }
  if (white == black) throw std::invalid_argument("queens cannot overlap");
}

bool ChessBoard::can_attack() const {
  int wx = _white.first, wy = _white.second;
  int bx = _black.first, by = _black.second;
  return wx == bx || wy == by || std::abs(wx - bx) == std::abs(wy - by);
}

std::string ChessBoard::to_string() const {
  std::string result;
  for (int row = 0; row < 8; row++) {
    for (int col = 0; col < 8; col++) {
      if (col) result += ' ';
      if (row == _white.first && col == _white.second) result += 'W';
      else if (row == _black.first && col == _black.second) result += 'B';
      else result += '_';
    }
    result += '\n';
  }
  return result;
}

}  // namespace queen_attack