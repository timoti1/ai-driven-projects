#pragma once

#include <cstddef>
#include <stdexcept>

namespace linked_list {

template <typename T>
class List {
 public:
  List() = default;
  ~List();
  List(const List&) = delete;
  List& operator=(const List&) = delete;

  void push(const T& value);
  T pop();
  T shift();
  void unshift(const T& value);
  int count() const;
  bool erase(const T& value);

 private:
  struct Node {
    T value;
    Node* previous;
    Node* next;
  };
  Node* head_ = nullptr;
  Node* tail_ = nullptr;
  int count_ = 0;
};

template <typename T>
List<T>::~List() {
  while (head_ != nullptr) {
    Node* next = head_->next;
    delete head_;
    head_ = next;
  }
}

template <typename T>
void List<T>::push(const T& value) {
  Node* node = new Node{value, tail_, nullptr};
  if (tail_ != nullptr) tail_->next = node;
  else head_ = node;
  tail_ = node;
  ++count_;
}

template <typename T>
T List<T>::pop() {
  if (tail_ == nullptr) throw std::runtime_error("List is empty");
  Node* node = tail_;
  T value = node->value;
  tail_ = node->previous;
  if (tail_ != nullptr) tail_->next = nullptr;
  else head_ = nullptr;
  delete node;
  --count_;
  return value;
}

template <typename T>
T List<T>::shift() {
  if (head_ == nullptr) throw std::runtime_error("List is empty");
  Node* node = head_;
  T value = node->value;
  head_ = node->next;
  if (head_ != nullptr) head_->previous = nullptr;
  else tail_ = nullptr;
  delete node;
  --count_;
  return value;
}

template <typename T>
void List<T>::unshift(const T& value) {
  Node* node = new Node{value, nullptr, head_};
  if (head_ != nullptr) head_->previous = node;
  else tail_ = node;
  head_ = node;
  ++count_;
}

template <typename T>
int List<T>::count() const { return count_; }

template <typename T>
bool List<T>::erase(const T& value) {
  for (Node* node = head_; node != nullptr; node = node->next) {
    if (node->value == value) {
      if (node->previous != nullptr) node->previous->next = node->next;
      else head_ = node->next;
      if (node->next != nullptr) node->next->previous = node->previous;
      else tail_ = node->previous;
      delete node;
      --count_;
      return true;
    }
  }
  return false;
}

}  // namespace linked_list
