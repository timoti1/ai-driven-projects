#pragma once
#include <string>
#include <map>
namespace parallel_letter_frequency {
std::map<char,int> count_letters(const std::vector<std::string>& texts) {
  std::map<char,int> out;
  for(auto& t: texts) for(char c: t) if(isalpha((unsigned char)c)) out[tolower(c)]++;
  return out;
}
}
