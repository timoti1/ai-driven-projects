#include "spiral_matrix.h"

#include <stdexcept>

namespace spiral_matrix {

std::vector<std::vector<int>> spiral_matrix(int size) {
  if (size < 0) throw std::invalid_argument("Size cannot be negative");
  std::vector<std::vector<int>> matrix(size, std::vector<int>(size, 0));
  int top = 0;
  int bottom = size - 1;
  int left = 0;
  int right = size - 1;
  int value = 1;
  while (top <= bottom && left <= right) {
    for (int column = left; column <= right; ++column) matrix[top][column] = value++;
    ++top;
    for (int row = top; row <= bottom; ++row) matrix[row][right] = value++;
    --right;
    if (top <= bottom) {
      for (int column = right; column >= left; --column) matrix[bottom][column] = value++;
      --bottom;
    }
    if (left <= right) {
      for (int row = bottom; row >= top; --row) matrix[row][left] = value++;
      ++left;
    }
  }
  return matrix;
}

SpiralMatrix::SpiralMatrix(int size) : size_(size) {}
std::vector<std::vector<int>> SpiralMatrix::matrix() const { return spiral_matrix(size_); }
std::vector<std::vector<int>> SpiralMatrix::get_matrix() const { return matrix(); }

}  // namespace spiral_matrix
