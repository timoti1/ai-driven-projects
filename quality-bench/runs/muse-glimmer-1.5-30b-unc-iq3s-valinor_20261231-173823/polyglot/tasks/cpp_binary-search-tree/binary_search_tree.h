#pragma once
#include <vector>
namespace binary_search_tree {
class BinarySearchTree {
 public: explicit BinarySearchTree(int); int data() const; const BinarySearchTree* left() const; const BinarySearchTree* right() const; void insert(int); std::vector<int> get_sorted_data() const;
 private: int data_; BinarySearchTree* left_; BinarySearchTree* right_;
};
}