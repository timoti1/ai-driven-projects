#include "diamond.h"

#include <stdexcept>

namespace diamond {

std::string make_diamond(char letter) {
  if (letter < 'A' || letter > 'Z') throw std::invalid_argument("Letter must be A through Z");
  const int size = letter - 'A' + 1;
  const int width = 2 * size - 1;
  std::string result;
  for (int row = 0; row < width; ++row) {
    const int distance = row < size ? row : width - 1 - row;
    const char current = static_cast<char>('A' + distance);
    const int spaces = size - 1 - distance;
    const bool outer_row = row == 0 || row == width - 1;
    if (!result.empty()) result += '\n';
    result.append(spaces, ' ');
    result += current;
    if (!outer_row) {
      result.append(2 * distance - 1, ' ');
      result += current;
    }
    result.append(spaces, ' ');
  }
  return result;
}

}  // namespace diamond
