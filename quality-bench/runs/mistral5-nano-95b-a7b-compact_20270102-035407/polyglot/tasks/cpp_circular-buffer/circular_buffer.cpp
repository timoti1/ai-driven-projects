#include "circular_buffer.h"
#include <stdexcept>
namespace circular_buffer {
CircularBuffer::CircularBuffer(std::size_t size) : buffer_(size) {
  if (size == 0) throw std::invalid_argument("buffer size must be positive");
}
void CircularBuffer::write(char value) {
  if (full()) throw std::runtime_error("buffer is full");
  buffer_[tail_] = value;
  tail_ = (tail_ + 1) % buffer_.size();
  ++count_;
}
void CircularBuffer::overwrite(char value) {
  if (full()) { head_ = (head_ + 1) % buffer_.size(); --count_; }
  write(value);
}
char CircularBuffer::read() {
  if (empty()) throw std::runtime_error("buffer is empty");
  char value = buffer_[head_];
  head_ = (head_ + 1) % buffer_.size();
  --count_;
  return value;
}
bool CircularBuffer::empty() const { return count_ == 0; }
bool CircularBuffer::full() const { return count_ == buffer_.size(); }
void CircularBuffer::clear() { head_ = tail_ = count_ = 0; }
}
