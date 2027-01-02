#include "all_your_base.h"
namespace all_your_base {
std::vector<int> convert(int base_from, int base_to, const std::vector<int>& digits){
 if(base_from<2||base_to<2) throw std::domain_error("base");
 if(digits.empty()) throw std::domain_error("empty");
 for(int d:digits) if(d<0||d>=base_from) throw std::domain_error("digit");
 if(digits.size()==1&&digits[0]==0) return {0};
 long long val=0; for(int d:digits) val=val*base_from+d;
 std::vector<int> out; while(val>0){ out.push_back(int(val%base_to)); val/=base_to; }
 return std::vector<int>(out.rbegin(),out.rend());
}
}