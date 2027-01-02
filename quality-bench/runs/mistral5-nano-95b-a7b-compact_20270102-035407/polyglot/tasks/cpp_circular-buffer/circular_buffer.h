#if !defined(CIRCULAR_BUFFER_H)
#define CIRCULAR_BUFFER_H
#include <cstddef>
#include <vector>
namespace circular_buffer {
class CircularBuffer {
 public:
  explicit CircularBuffer(std::size_t size);
  void write(char value);
  void overwrite(char value);
  char read();
  bool empty() const;
  bool full() const;
  void clear();
 private:
  std::vector<char> buffer_;
  std::size_t head_ = 0;
  std::size_t tail_ = 0;
  std::size_t count_ = 0;
};
}
#endif
