#include "crypto_square.h"

#include <cctype>

namespace crypto_square {

std::string encode(const std::string& plaintext) {
  std::string text;
  for (unsigned char character : plaintext) {
    if (std::isalnum(character)) text += static_cast<char>(std::tolower(character));
  }
  if (text.empty()) return {};

  int columns = 1;
  int rows = static_cast<int>(text.size());
  for (int candidate = 1; candidate <= static_cast<int>(text.size()); ++candidate) {
    const int candidate_rows = (static_cast<int>(text.size()) + candidate - 1) / candidate;
    if (candidate >= candidate_rows && candidate - candidate_rows <= 1) {
      columns = candidate;
      rows = candidate_rows;
      break;
    }
  }

  std::string result;
  for (int column = 0; column < columns; ++column) {
    if (column != 0) result += ' ';
    for (int row = 0; row < rows; ++row) {
      const int index = row * columns + column;
      result += index < static_cast<int>(text.size()) ? text[index] : ' ';
    }
  }
  return result;
}

}  // namespace crypto_square
