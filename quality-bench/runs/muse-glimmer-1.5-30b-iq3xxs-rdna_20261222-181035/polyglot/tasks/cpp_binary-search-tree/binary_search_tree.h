#pragma once
#include <vector>
namespace binary_search_tree {
class BinarySearchTree {
  int v; BinarySearchTree* l=nullptr; BinarySearchTree* r=nullptr;
public:
  explicit BinarySearchTree(int value): v(value) {}
  int value() const { return v; }
  BinarySearchTree* left() const { return l; }
  BinarySearchTree* right() const { return r; }
  void insert(int value){
    if(value<v){ if(!l) l=new BinarySearchTree(value); else l->insert(value); }
    else if(value>v){ if(!r) r=new BinarySearchTree(value); else r->insert(value); }
  }
  std::vector<int> get_left_branch() const { std::vector<int> out; auto cur=this; while(cur){ out.push_back(cur->v); cur=cur->l; } return out; }
  std::vector<int> get_right_branch() const { std::vector<int> out; auto cur=this; while(cur){ out.push_back(cur->v); cur=cur->r; } return out; }
  std::vector<int> get_leaves() const { std::vector<int> out; if(!l&&!r) out.push_back(v); else { if(l) auto a=l->get_leaves(); if(r) auto b=r->get_leaves(); for(auto x:a) out.push_back(x); for(auto x:b) out.push_back(x);} return out; }
  std::vector<int> get_leaves_in_order() const { return get_leaves(); }
  std::vector<int> get_leaves_in_order_traversal() const { return get_leaves(); }
  std::vector<int> inorder() const { std::vector<int> out; if(l) auto a=l->inorder(); for(auto x:a) out.push_back(x); out.push_back(v); if(r) auto b=r->inorder(); for(auto x:b) out.push_back(x); return out; }
};
}
