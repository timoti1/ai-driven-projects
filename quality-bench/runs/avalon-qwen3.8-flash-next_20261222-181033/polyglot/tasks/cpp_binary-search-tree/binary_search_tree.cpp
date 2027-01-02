#include "binary_search_tree.h"

namespace binary_search_tree {

binary_tree::binary_tree(int data) : data_(data), left_(nullptr), right_(nullptr) {}

int binary_tree::data() const { return data_; }

const binary_tree* binary_tree::left() const { return left_; }

const binary_tree* binary_tree::right() const { return right_; }

void binary_tree::insert(int value) {
    if (value <= data_) {
        if (left_ == nullptr) {
            left_ = new binary_tree(value);
        } else {
            left_->insert(value);
        }
    } else {
        if (right_ == nullptr) {
            right_ = new binary_tree(value);
        } else {
            right_->insert(value);
        }
    }
}

void binary_tree::collect(std::vector<int>& values) const {
    if (left_ != nullptr) {
        left_->collect(values);
    }
    values.push_back(data_);
    if (right_ != nullptr) {
        right_->collect(values);
    }
}

std::vector<int> binary_tree::to_vector() const {
    std::vector<int> values;
    collect(values);
    return values;
}

}  // namespace binary_search_tree
