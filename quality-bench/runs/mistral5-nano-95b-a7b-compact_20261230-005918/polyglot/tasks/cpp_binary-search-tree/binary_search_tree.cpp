#include "binary_search_tree.h"

namespace binary_search_tree {

binary_search_tree::binary_search_tree(int value) : data_(value) {}

binary_search_tree::~binary_search_tree() {
  delete left_;
  delete right_;
}

void binary_search_tree::insert(int value) {
  if (value == data_) return;
  if (value < data_) {
    if (left_ == nullptr) left_ = new binary_search_tree(value);
    else left_->insert(value);
  } else {
    if (right_ == nullptr) right_ = new binary_search_tree(value);
    else right_->insert(value);
  }
}

bool binary_search_tree::has(int value) const {
  if (value == data_) return true;
  if (value < data_) return left_ != nullptr && left_->has(value);
  return right_ != nullptr && right_->has(value);
}

binary_search_tree* binary_search_tree::left() const { return left_; }
binary_search_tree* binary_search_tree::right() const { return right_; }
int binary_search_tree::data() const { return data_; }

}  // namespace binary_search_tree
