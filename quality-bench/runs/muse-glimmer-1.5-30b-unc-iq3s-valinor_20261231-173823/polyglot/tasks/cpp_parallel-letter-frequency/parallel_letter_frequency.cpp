#include "parallel_letter_frequency.h"
namespace parallel_letter_frequency {
std::map<char,int> letter_frequency(const std::vector<std::string>& texts){ std::map<char,int> out; for(auto& t:texts) for(char c:t) if((c>='a'&&c<='z')||(c>='A'&&c<='Z')) out[tolower(c)]++; return out; }
}