#if !defined(CIRCULAR_BUFFER_H)
#define CIRCULAR_BUFFER_H

#include <cstddef>
#include <stdexcept>
#include <vector>

namespace circular_buffer {

template <typename T>
class circular_buffer {
   public:
    explicit circular_buffer(std::size_t capacity);

    T read();
    void write(const T& value);
    void overwrite(const T& value);
    void clear();

   private:
    std::vector<T> items_;
    std::size_t capacity_;
    std::size_t head_;
    std::size_t size_;
};

template <typename T>
circular_buffer<T>::circular_buffer(std::size_t capacity)
    : items_(capacity), capacity_(capacity), head_(0), size_(0) {}

template <typename T>
T circular_buffer<T>::read() {
    if (size_ == 0) {
        throw std::domain_error("buffer is empty");
    }
    T value = items_[head_];
    head_ = (head_ + 1) % capacity_;
    size_ -= 1;
    return value;
}

template <typename T>
void circular_buffer<T>::write(const T& value) {
    if (size_ == capacity_) {
        throw std::domain_error("buffer is full");
    }
    items_[(head_ + size_) % capacity_] = value;
    size_ += 1;
}

template <typename T>
void circular_buffer<T>::overwrite(const T& value) {
    if (capacity_ == 0) {
        throw std::domain_error("buffer has no capacity");
    }
    if (size_ < capacity_) {
        write(value);
        return;
    }
    items_[head_] = value;
    head_ = (head_ + 1) % capacity_;
}

template <typename T>
void circular_buffer<T>::clear() {
    head_ = 0;
    size_ = 0;
}

}  // namespace circular_buffer

#endif  // CIRCULAR_BUFFER_H
