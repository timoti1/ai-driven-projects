#if !defined(BINARY_SEARCH_TREE_H)
#define BINARY_SEARCH_TREE_H

#include <memory>
#include <vector>

namespace binary_search_tree {

template <typename T>
class Node {
public:
  T data;
  std::shared_ptr<Node<T>> left;
  std::shared_ptr<Node<T>> right;

  explicit Node(T data) : data(data), left(nullptr), right(nullptr) {}
};

template <typename T>
class BinarySearchTree {
public:
  BinarySearchTree() : _root(nullptr) {}

  void insert(const T& value) { insert_into(_root, value); }

  bool contains(const T& value) const { return contains_in(_root, value); }

  std::vector<T> each() const {
    std::vector<T> out;
    traverse(_root, out);
    return out;
  }

  const std::shared_ptr<Node<T>>& root() const { return _root; }

private:
  std::shared_ptr<Node<T>> _root;

  static void insert_into(std::shared_ptr<Node<T>>& node, const T& value) {
    if (node == nullptr) {
      node = std::make_shared<Node<T>>(value);
      return;
    }
    if (value <= node->data) {
      insert_into(node->left, value);
    } else {
      insert_into(node->right, value);
    }
  }

  static bool contains_in(const std::shared_ptr<Node<T>>& node,
                          const T& value) {
    if (node == nullptr) return false;
    if (value == node->data) return true;
    if (value < node->data) return contains_in(node->left, value);
    return contains_in(node->right, value);
  }

  static void traverse(const std::shared_ptr<Node<T>>& node,
                       std::vector<T>& out) {
    if (node == nullptr) return;
    traverse(node->left, out);
    out.push_back(node->data);
    traverse(node->right, out);
  }
};

}  // namespace binary_search_tree

#endif // BINARY_SEARCH_TREE_H