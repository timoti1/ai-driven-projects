#pragma once
#include <string>
#include <map>
#include <vector>
namespace kindergarten_garden {
std::vector<std::string> plants(const std::string& garden, const std::string& student) {
  // garden rows separated by \n, each char is plant initial
  std::vector<std::string> result;
  int idx = student[0]-'A';
  int pos = idx*2;
  std::string rows[2]; int ri=0;
  for(char c: garden){ if(c=='\n'){ ri++; } else rows[ri]+=c; }
  // map initials to names
  std::map<char,std::string> mp{{'V',"violets"},{'C',"clover"},{'R',"radishes"},{'S',"sugar"}, {'G',"grass"}};
  // Actually order: V=violets, C=clover, R=radishes, S=sugar, G=grass, etc. Use standard mapping below
  std::map<char,std::string> names{{'V',"violets"},{'C',"clover"},{'R',"radishes"},{'S',"sugar"}, {'G',"grass"}};
  result.push_back(names[rows[0][pos]]); result.push_back(names[rows[0][pos+1]]);
  result.push_back(names[rows[1][pos]]); result.push_back(names[rows[1][pos+1]]);
  return result;
}
}
