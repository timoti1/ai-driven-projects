#pragma once
#include <cstddef>
#include <stdexcept>
namespace linked_list {
template<typename T>
class List {
 public:
  List() = default;
  ~List() { while (head_) { T value = head_->value; pop_front(); (void)value; } }
  void push(const T& value) {
    Node* node = new Node{value, nullptr, tail_};
    if (tail_) tail_->next = node; else head_ = node;
    tail_ = node; ++count_;
  }
  T pop() {
    if (!tail_) throw std::runtime_error("empty list");
    T value = tail_->value;
    Node* old = tail_; tail_ = tail_->prev;
    if (tail_) tail_->next = nullptr; else head_ = nullptr;
    delete old; --count_; return value;
  }
  T shift() {
    if (!head_) throw std::runtime_error("empty list");
    T value = head_->value;
    Node* old = head_; head_ = head_->next;
    if (head_) head_->prev = nullptr; else tail_ = nullptr;
    delete old; --count_; return value;
  }
  void unshift(const T& value) {
    Node* node = new Node{value, head_, nullptr};
    if (head_) head_->prev = node; else tail_ = node;
    head_ = node; ++count_;
  }
  std::size_t count() const { return count_; }
  bool erase(const T& value) {
    for (Node* current = head_; current; current = current->next) {
      if (current->value == value) {
        if (current->prev) current->prev->next = current->next; else head_ = current->next;
        if (current->next) current->next->prev = current->prev; else tail_ = current->prev;
        delete current; --count_; return true;
      }
    }
    return false;
  }
 private:
  struct Node { T value; Node* next; Node* prev; };
  Node* head_ = nullptr;
  Node* tail_ = nullptr;
  std::size_t count_ = 0;
  void pop_front() { shift(); }
};
template<typename T> using LinkedList = List<T>;
}
