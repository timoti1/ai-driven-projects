#if !defined(SPIRAL_MATRIX_H)
#define SPIRAL_MATRIX_H

#include <vector>

namespace spiral_matrix {

std::vector<std::vector<int>> spiral_matrix(int size);

class SpiralMatrix {
 public:
  explicit SpiralMatrix(int size);
  std::vector<std::vector<int>> matrix() const;
  std::vector<std::vector<int>> get_matrix() const;

 private:
  int size_;
};

}  // namespace spiral_matrix

#endif  // SPIRAL_MATRIX_H
