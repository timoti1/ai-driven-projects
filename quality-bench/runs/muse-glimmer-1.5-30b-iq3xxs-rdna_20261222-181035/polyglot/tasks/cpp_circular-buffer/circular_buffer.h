#pragma once
#include <vector>
#include <stdexcept>
namespace circular_buffer {
template<typename T>
class CircularBuffer {
  std::vector<T> buf; int head=0; int sz=0;
public:
  explicit CircularBuffer(int capacity): buf(capacity) {}
  void write(const T& v){ if(sz==(int)buf.size()) throw std::runtime_error("full"); buf[(head+sz)%buf.size()]=v; sz++; }
  T read(){ if(sz==0) throw std::runtime_error("empty"); T v=buf[head]; head=(head+1)%buf.size(); sz--; return v; }
  bool is_full() const { return sz==(int)buf.size(); }
  bool is_empty() const { return sz==0; }
  void clear(){ head=0; sz=0; }
};
}
