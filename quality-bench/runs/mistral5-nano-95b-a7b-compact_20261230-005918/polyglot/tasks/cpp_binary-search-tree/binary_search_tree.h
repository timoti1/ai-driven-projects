#if !defined(BINARY_SEARCH_TREE_H)
#define BINARY_SEARCH_TREE_H

namespace binary_search_tree {

class binary_search_tree {
 public:
  explicit binary_search_tree(int value);
  ~binary_search_tree();
  void insert(int value);
  bool has(int value) const;
  binary_search_tree* left() const;
  binary_search_tree* right() const;
  int data() const;

 private:
  int data_;
  binary_search_tree* left_ = nullptr;
  binary_search_tree* right_ = nullptr;
};

using Tree = binary_search_tree;
using BinarySearchTree = binary_search_tree;

}  // namespace binary_search_tree

#endif  // BINARY_SEARCH_TREE_H
