#include "grade_school.h"
#include <algorithm>
namespace grade_school {
void School::add(const std::string& name, int grade){ students_[grade].push_back(name); }
std::vector<std::string> School::roster() const { std::vector<std::string> out; for(auto& kv:students_){ auto v=kv.second; std::sort(v.begin(),v.end()); out.insert(out.end(),v.begin(),v.end()); } return out; }
std::vector<std::string> School::grade(int g) const { auto it=students_.find(g); if(it==students_.end()) return {}; auto v=it->second; std::sort(v.begin(),v.end()); return v; }
}