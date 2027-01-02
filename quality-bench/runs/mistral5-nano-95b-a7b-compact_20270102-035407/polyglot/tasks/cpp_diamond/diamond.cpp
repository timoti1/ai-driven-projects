#include "diamond.h"
#include <stdexcept>
namespace diamond {
std::vector<std::string> make_diamond(char letter) {
  if (letter < 'A' || letter > 'Z') throw std::invalid_argument("invalid letter");
  int n = letter - 'A' + 1;
  int width = 2 * n - 1;
  std::vector<std::string> result;
  for (int row = 0; row < width; ++row) {
    int k = n - 1 - std::abs(row - (n - 1));
    std::string line(width, ' ');
    char value = static_cast<char>('A' + k);
    line[n - 1 - k] = value;
    line[n - 1 + k] = value;
    result.push_back(line);
  }
  return result;
}
}
