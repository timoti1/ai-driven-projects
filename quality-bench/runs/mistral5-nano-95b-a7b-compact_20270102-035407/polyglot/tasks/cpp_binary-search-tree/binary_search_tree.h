#if !defined(BINARY_SEARCH_TREE_H)
#define BINARY_SEARCH_TREE_H
namespace binary_search_tree {
class Node {
 public:
  explicit Node(int value);
  int data;
  Node* left = nullptr;
  Node* right = nullptr;
};
class BinarySearchTree {
 public:
  BinarySearchTree() = default;
  ~BinarySearchTree();
  void insert(int data);
  bool has(int data) const;
  Node* root() const;
 private:
  Node* root_ = nullptr;
  void destroy(Node* node);
};
}
#endif
