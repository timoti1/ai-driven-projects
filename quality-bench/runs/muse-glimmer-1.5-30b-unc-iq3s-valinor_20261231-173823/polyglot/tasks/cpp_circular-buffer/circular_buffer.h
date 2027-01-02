#pragma once
#include <vector>
#include <stdexcept>
namespace circular_buffer {
template<typename T> class CircularBuffer {
 public: explicit CircularBuffer(std::size_t size); void push_back(T); T front() const; T back() const; void clear(); bool is_full() const; bool is_empty() const; void overwrite(T);
 private: std::vector<T> buf_; std::size_t head_=0, count_=0;
};
template<typename T> CircularBuffer<T>::CircularBuffer(std::size_t size):buf_(size){}
template<typename T> void CircularBuffer<T>::push_back(T v){ if(is_full()) throw std::runtime_error("full"); buf_[(head_+count_)%buf_.size()]=v; count_++; }
template<typename T> T CircularBuffer<T>::front() const { if(is_empty()) throw std::runtime_error("empty"); return buf_[head_]; }
template<typename T> T CircularBuffer<T>::back() const { if(is_empty()) throw std::runtime_error("empty"); return buf_[(head_+count_-1)%buf_.size()]; }
template<typename T> void CircularBuffer<T>::clear(){ count_=0; head_=0; }
template<typename T> bool CircularBuffer<T>::is_full() const { return count_==buf_.size(); }
template<typename T> bool CircularBuffer<T>::is_empty() const { return count_==0; }
template<typename T> void CircularBuffer<T>::overwrite(T v){ if(is_full()){ buf_[head_]=v; head_=(head_+1)%buf_.size(); } else push_back(v); }
}