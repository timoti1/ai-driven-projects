#if !defined(CIRCULAR_BUFFER_H)
#define CIRCULAR_BUFFER_H

#include <vector>

namespace circular_buffer {

class CircularBuffer {
 public:
  explicit CircularBuffer(int capacity);
  void write(char item);
  void overwrite(char item);
  char read();

 private:
  std::vector<char> buffer_;
  int read_position_ = 0;
  int write_position_ = 0;
  int count_ = 0;
};

using circular_buffer = CircularBuffer;

}  // namespace circular_buffer

#endif  // CIRCULAR_BUFFER_H
