#include "circular_buffer.h"

#include <stdexcept>

namespace circular_buffer {

CircularBuffer::CircularBuffer(int capacity) : buffer_(capacity) {
  if (capacity <= 0) throw std::invalid_argument("Capacity must be positive");
}

void CircularBuffer::write(char item) {
  if (count_ == static_cast<int>(buffer_.size())) throw std::runtime_error("Buffer is full");
  buffer_[write_position_] = item;
  write_position_ = (write_position_ + 1) % buffer_.size();
  ++count_;
}

void CircularBuffer::overwrite(char item) {
  if (count_ == static_cast<int>(buffer_.size())) {
    read_position_ = (read_position_ + 1) % buffer_.size();
    write_position_ = (write_position_ + 1) % buffer_.size();
  } else {
    write_position_ = (write_position_ + 1) % buffer_.size();
    ++count_;
  }
  buffer_[(write_position_ + buffer_.size() - 1) % buffer_.size()] = item;
}

char CircularBuffer::read() {
  if (count_ == 0) throw std::runtime_error("Buffer is empty");
  char item = buffer_[read_position_];
  read_position_ = (read_position_ + 1) % buffer_.size();
  --count_;
  return item;
}

}  // namespace circular_buffer
