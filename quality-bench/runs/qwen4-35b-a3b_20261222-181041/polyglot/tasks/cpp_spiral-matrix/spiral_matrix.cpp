#include "spiral_matrix.h"

namespace spiral_matrix {

std::vector<std::vector<int>> spiral_matrix(std::size_t size) {
  std::vector<std::vector<int>> matrix(size, std::vector<int>(size, 0));
  if (size == 0) return matrix;

  std::size_t top = 0, bottom = size - 1, left = 0, right = size - 1;
  int value = 1;
  while (top <= bottom && left <= right) {
    for (std::size_t c = left; c <= right; c++) matrix[top][c] = value++;
    top++;
    for (std::size_t r = top; r <= bottom; r++) matrix[r][right] = value++;
    right--;
    if (top <= bottom) {
      for (std::size_t c = right; c >= left; c--) matrix[bottom][c] = value++;
      bottom--;
    }
    if (left <= right) {
      for (std::size_t r = bottom; r >= top; r--) matrix[r][left] = value++;
      left++;
    }
  }
  return matrix;
}

}  // namespace spiral_matrix