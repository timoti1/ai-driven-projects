#pragma once

#include <memory>
#include <stdexcept>

namespace linked_list {

template <typename T>
class List {
   public:
    List() = default;

    void push(const T& value);
    T pop();
    T shift();
    void unshift(const T& value);
    unsigned int count() const;
    bool erase(const T& value);

   private:
    struct Node {
        T value;
        std::shared_ptr<Node> next;
    };

    std::shared_ptr<Node> head_;
    unsigned int count_ = 0;
};

template <typename T>
void List<T>::push(const T& value) {
    auto node = std::make_shared<Node>();
    node->value = value;
    node->next = nullptr;
    if (!head_) {
        head_ = node;
    } else {
        std::shared_ptr<Node> current = head_;
        while (current->next) {
            current = current->next;
        }
        current->next = node;
    }
    count_ += 1;
}

template <typename T>
T List<T>::pop() {
    if (!head_) {
        throw std::domain_error("pop from an empty list");
    }
    if (!head_->next) {
        const T value = head_->value;
        head_.reset();
        count_ -= 1;
        return value;
    }
    std::shared_ptr<Node> current = head_;
    while (current->next->next) {
        current = current->next;
    }
    const T value = current->next->value;
    current->next = nullptr;
    count_ -= 1;
    return value;
}

template <typename T>
T List<T>::shift() {
    if (!head_) {
        throw std::domain_error("shift from an empty list");
    }
    const T value = head_->value;
    head_ = head_->next;
    count_ -= 1;
    return value;
}

template <typename T>
void List<T>::unshift(const T& value) {
    auto node = std::make_shared<Node>();
    node->value = value;
    node->next = head_;
    head_ = node;
    count_ += 1;
}

template <typename T>
unsigned int List<T>::count() const {
    return count_;
}

template <typename T>
bool List<T>::erase(const T& value) {
    if (!head_) {
        return false;
    }
    if (head_->value == value) {
        head_ = head_->next;
        count_ -= 1;
        return true;
    }
    std::shared_ptr<Node> current = head_;
    while (current->next && current->next->value != value) {
        current = current->next;
    }
    if (!current->next) {
        return false;
    }
    current->next = current->next->next;
    count_ -= 1;
    return true;
}

}  // namespace linked_list
