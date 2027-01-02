#include "binary_search_tree.h"
namespace binary_search_tree {
Node::Node(int value) : data(value) {}
BinarySearchTree::~BinarySearchTree() { destroy(root_); }
void BinarySearchTree::destroy(Node* node) {
  if (!node) return;
  destroy(node->left); destroy(node->right); delete node;
}
void BinarySearchTree::insert(int data) {
  if (!root_) { root_ = new Node(data); return; }
  Node* current = root_;
  while (true) {
    if (data <= current->data) {
      if (!current->left) { current->left = new Node(data); return; }
      current = current->left;
    } else {
      if (!current->right) { current->right = new Node(data); return; }
      current = current->right;
    }
  }
}
bool BinarySearchTree::has(int data) const {
  Node* current = root_;
  while (current) {
    if (data == current->data) return true;
    current = data < current->data ? current->left : current->right;
  }
  return false;
}
Node* BinarySearchTree::root() const { return root_; }
}
