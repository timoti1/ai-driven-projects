#pragma once
#include <vector>
#include <stdexcept>
namespace all_your_base {
std::vector<unsigned int> convert(const std::vector<unsigned int>& digits, unsigned int from_base, unsigned int to_base) {
  if(from_base<2||from_base>36||to_base<2||to_base>36) throw std::invalid_argument("invalid base");
  for(auto d: digits) if(d>=from_base) throw std::invalid_argument("digit out of range");
  unsigned long long val=0; for(auto d: digits) val=val*from_base+d;
  if(val==0) return {0};
  std::vector<unsigned int> out; while(val){ out.push_back(val%to_base); val/=to_base; }
  return std::vector(out.rbegin(), out.rend());
}
}
