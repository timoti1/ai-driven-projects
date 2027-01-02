#pragma once
#include <vector>
#include <string>
namespace sublist {
enum class Relationship { equal, sublist, superlist, unequal };
Relationship classify(const std::vector<int>& a, const std::vector<int>& b){
  if(a==b) return Relationship::equal;
  auto contains=[](const std::vector<int>& big, const std::vector<int>& small){
    if(small.size()>big.size()) return false;
    for(size_t i=0;i+small.size()<=big.size();i++) if(std::vector<int>(big.begin()+i, big.begin()+i+small.size())==small) return true;
    return false;
  };
  if(contains(a,b)) return Relationship::superlist;
  if(contains(b,a)) return Relationship::sublist;
  return Relationship::unequal;
}
}
