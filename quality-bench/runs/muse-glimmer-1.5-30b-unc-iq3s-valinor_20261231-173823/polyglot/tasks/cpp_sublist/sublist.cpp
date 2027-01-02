#include "sublist.h"
namespace sublist {
static bool contains(const std::vector<int>& big, const std::vector<int>& small){ if(small.size()>big.size()) return false; for(std::size_t i=0;i+small.size()<=big.size();i++) if(std::equal(small.begin(),small.end(),big.begin()+i)) return true; return false; }
Sublist sublist(const std::vector<int>& a, const std::vector<int>& b){ if(a==b) return Sublist::Equal; if(contains(a,b)) return Sublist::Superlist; if(contains(b,a)) return Sublist::Sublist; return Sublist::Unequal; }
}