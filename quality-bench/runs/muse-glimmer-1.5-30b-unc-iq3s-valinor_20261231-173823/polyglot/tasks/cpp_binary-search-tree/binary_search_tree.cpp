#include "binary_search_tree.h"
namespace binary_search_tree {
BinarySearchTree::BinarySearchTree(int d):data_(d),left_(nullptr),right_(nullptr){}
int BinarySearchTree::data() const { return data_; }
const BinarySearchTree* BinarySearchTree::left() const { return left_; }
const BinarySearchTree* BinarySearchTree::right() const { return right_; }
void BinarySearchTree::insert(int d){ if(d<=data_){ if(!left_) left_=new BinarySearchTree(d); else left_->insert(d);} else { if(!right_) right_=new BinarySearchTree(d); else right_->insert(d);} }
std::vector<int> BinarySearchTree::get_sorted_data() const { std::vector<int> out; if(left_) { auto l=left_->get_sorted_data(); out.insert(out.end(),l.begin(),l.end()); } out.push_back(data_); if(right_) { auto r=right_->get_sorted_data(); out.insert(out.end(),r.begin(),r.end()); } return out; }
}