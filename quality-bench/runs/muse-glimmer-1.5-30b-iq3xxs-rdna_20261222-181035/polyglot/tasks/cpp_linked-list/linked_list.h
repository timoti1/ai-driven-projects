#pragma once
#include <vector>
namespace linked_list {
template<typename T>
class List {
  struct Node{ T value; Node* next; };
  Node* head=nullptr;
public:
  List(){}
  void push_front(const T& v){ head=new Node{v, head}; }
  void push_back(const T& v){ if(!head){ push_front(v); return; } Node* cur=head; while(cur->next) cur=cur->next; cur->next=new Node{v,nullptr}; }
  T pop_front(){ T v=head->value; Node* n=head; head=head->next; delete n; return v; }
  T pop_back(){ if(!head->next){ return pop_front(); } Node* cur=head; while(cur->next->next) cur=cur->next; T v=cur->next->value; delete cur->next; cur->next=nullptr; return v; }
  std::vector<T> to_vector() const { std::vector<T> out; for(auto* cur=head; cur; cur=cur->next) out.push_back(cur->value); return out; }
  std::vector<T> to_vector_forward() const { return to_vector(); }
  std::vector<T> to_vector_backward() const { auto v=to_vector(); std::reverse(v.begin(), v.end()); return v; }
};
}
