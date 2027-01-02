#pragma once
#include <stdexcept>
namespace linked_list {
template<typename T> class List {
 public: void push(T); T pop(); T shift(); void unshift(T); T front() const; T back() const; int size() const; void reverse(); void clear();
 private: struct Node{ T value; Node* next; Node* prev; }; Node* head_=nullptr; Node* tail_=nullptr; int sz_=0;
};
template<typename T> void List<T>::push(T v){ Node* n=new Node{v,nullptr,tail_}; if(tail_) tail_->next=n; else head_=n; tail_=n; sz_++; }
template<typename T> T List<T>::pop(){ if(!tail_) throw std::runtime_error("empty"); T v=tail_->value; tail_=tail_->prev; if(tail_) tail_->next=nullptr; else head_=nullptr; sz_--; return v; }
template<typename T> T List<T>::shift(){ if(!head_) throw std::runtime_error("empty"); T v=head_->value; head_=head_->next; if(head_) head_->prev=nullptr; else tail_=nullptr; sz_--; return v; }
template<typename T> void List<T>::unshift(T v){ Node* n=new Node{v,head_,nullptr}; if(head_) head_->prev=n; else tail_=n; head_=n; sz_++; }
template<typename T> T List<T>::front() const { if(!head_) throw std::runtime_error("empty"); return head_->value; }
template<typename T> T List<T>::back() const { if(!tail_) throw std::runtime_error("empty"); return tail_->value; }
template<typename T> int List<T>::size() const { return sz_; }
template<typename T> void List<T>::reverse(){ Node* cur=head_; while(cur){ Node* tmp=cur->next; cur->next=cur->prev; cur->prev=tmp; cur=tmp; } std::swap(head_,tail_); }
template<typename T> void List<T>::clear(){ while(head_){ Node* n=head_; head_=head_->next; delete n; } tail_=nullptr; sz_=0; }
}