#if !defined(CIRCULAR_BUFFER_H)
#define CIRCULAR_BUFFER_H

#include <cstddef>
#include <vector>

namespace circular_buffer {

template <typename T>
class CircularBuffer {
public:
  explicit CircularBuffer(std::size_t capacity)
      : _buffer(capacity), _capacity(capacity), _head(0), _size(0) {}

  bool write(const T& value) {
    if (_size == _capacity) return false;
    std::size_t tail = (_head + _size) % _capacity;
    _buffer[tail] = value;
    _size++;
    return true;
  }

  bool read(T& value) {
    if (_size == 0) return false;
    value = _buffer[_head];
    _head = (_head + 1) % _capacity;
    _size--;
    return true;
  }

  bool overwrite(const T& value) {
    if (_size == _capacity) {
      _buffer[_head] = value;
      _head = (_head + 1) % _capacity;
      return true;
    }
    return write(value);
  }

  bool clear() {
    _head = 0;
    _size = 0;
    return true;
  }

  std::size_t size() const { return _size; }
  bool is_empty() const { return _size == 0; }
  bool is_full() const { return _size == _capacity; }

private:
  std::vector<T> _buffer;
  std::size_t _capacity;
  std::size_t _head;
  std::size_t _size;
};

}  // namespace circular_buffer

#endif // CIRCULAR_BUFFER_H