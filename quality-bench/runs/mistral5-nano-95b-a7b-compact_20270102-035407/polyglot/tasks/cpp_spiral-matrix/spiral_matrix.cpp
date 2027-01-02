#include "spiral_matrix.h"
#include <stdexcept>
namespace spiral_matrix {
std::vector<std::vector<int>> spiral_matrix(int size) {
  if (size < 0) throw std::invalid_argument("negative size");
  std::vector<std::vector<int>> matrix(size, std::vector<int>(size, 0));
  int top = 0, bottom = size - 1, left = 0, right = size - 1, value = 1;
  while (top <= bottom && left <= right) {
    for (int c = left; c <= right; ++c) matrix[top][c] = value++;
    ++top;
    for (int r = top; r <= bottom; ++r) matrix[r][right] = value++;
    --right;
    if (top <= bottom) { for (int c = right; c >= left; --c) matrix[bottom][c] = value++; --bottom; }
    if (left <= right) { for (int r = bottom; r >= top; --r) matrix[r][left] = value++; ++left; }
  }
  return matrix;
}
}
