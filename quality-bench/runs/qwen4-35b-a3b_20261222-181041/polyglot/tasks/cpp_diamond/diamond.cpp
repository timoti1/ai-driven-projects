#include "diamond.h"

#include <vector>

namespace diamond {

std::vector<std::string> rows_vector(char letter) {
  std::vector<std::string> result;
  if (letter < 'A' || letter > 'Z') return result;
  int n = letter - 'A' + 1;
  for (int i = 0; i < n; i++) {
    int spaces = n - 1 - i;
    std::string row(spaces * 2, ' ');
    row += static_cast<char>('A' + i);
    if (i > 0) {
      row += std::string((i - 1) * 2 + 1, ' ');
      row += static_cast<char>('A' + i);
    }
    result.push_back(row);
  }
  for (int i = n - 2; i >= 0; i--) {
    int spaces = n - 1 - i;
    std::string row(spaces * 2, ' ');
    row += static_cast<char>('A' + i);
    if (i > 0) {
      row += std::string((i - 1) * 2 + 1, ' ');
      row += static_cast<char>('A' + i);
    }
    result.push_back(row);
  }
  return result;
}

std::string rows(char letter) {
  std::vector<std::string> v = rows_vector(letter);
  std::string result;
  for (size_t i = 0; i < v.size(); i++) {
    if (i) result += "\n";
    result += v[i];
  }
  return result;
}

}  // namespace diamond