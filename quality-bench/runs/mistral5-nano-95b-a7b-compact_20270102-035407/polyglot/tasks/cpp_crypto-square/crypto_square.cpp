#include "crypto_square.h"
#include <cctype>
#include <cmath>
namespace crypto_square {
std::string encode(const std::string& text) {
  std::string normalized;
  for (unsigned char c : text) if (std::isalnum(c)) normalized += static_cast<char>(std::tolower(c));
  if (normalized.empty()) return "";
  int columns = static_cast<int>(std::ceil(std::sqrt(normalized.size())));
  int rows = static_cast<int>(std::ceil(static_cast<double>(normalized.size()) / columns));
  std::string grid(rows * columns, ' ');
  for (std::size_t i = 0; i < normalized.size(); ++i) grid[(i / columns) * columns + i % columns] = normalized[i];
  std::string result;
  for (int column = 0; column < columns; ++column) {
    if (column) result += ' ';
    for (int row = 0; row < rows; ++row) result += grid[row * columns + column];
  }
  return result;
}
}
