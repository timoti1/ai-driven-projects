#pragma once

#include <memory>
#include <stdexcept>

namespace linked_list {

template <typename T>
struct Node {
  T value;
  std::shared_ptr<Node<T>> next;
  explicit Node(const T& v) : value(v), next(nullptr) {}
};

template <typename T>
class List {
public:
  List() : _head(nullptr), _tail(nullptr), _size(0) {}

  // Adds an element to the end of the list.
  void push(const T& value) {
    auto node = std::make_shared<Node<T>>(value);
    if (!_tail) {
      _head = _tail = node;
    } else {
      _tail->next = node;
      _tail = node;
    }
    _size++;
  }

  // Removes and returns the last element of the list.
  T pop() {
    if (!_head) throw std::runtime_error("pop from empty list");
    if (_head == _tail) {
      T value = _head->value;
      _head = _tail = nullptr;
      _size--;
      return value;
    }
    Node<T>* prev = _head.get();
    while (prev->next != _tail) prev = prev->next.get();
    prev->next = nullptr;
    T value = _tail->value;
    _tail = std::shared_ptr<Node<T>>(prev);
    _size--;
    return value;
  }

  // Removes and returns the first element of the list.
  T shift() {
    if (!_head) throw std::runtime_error("shift from empty list");
    T value = _head->value;
    _head = _head->next;
    if (!_head) _tail = nullptr;
    _size--;
    return value;
  }

  // Adds an element to the start of the list.
  void unshift(const T& value) {
    auto node = std::make_shared<Node<T>>(value);
    node->next = _head;
    _head = node;
    if (!_tail) _tail = node;
    _size++;
  }

  // Returns the total number of elements in the list.
  std::size_t count() const { return _size; }

  // Removes the first occurrence of value; returns true if deleted.
  bool erase(const T& value) {
    std::shared_ptr<Node<T>> node = _head;
    std::shared_ptr<Node<T>> prev;
    while (node) {
      if (node->value == value) {
        if (prev) {
          prev->next = node->next;
        } else {
          _head = node->next;
        }
        if (node == _tail) _tail = prev;
        _size--;
        return true;
      }
      prev = node;
      node = node->next;
    }
    return false;
  };

private:
  std::shared_ptr<Node<T>> _head;
  std::shared_ptr<Node<T>> _tail;
  std::size_t _size;
};

}  // namespace linked_list