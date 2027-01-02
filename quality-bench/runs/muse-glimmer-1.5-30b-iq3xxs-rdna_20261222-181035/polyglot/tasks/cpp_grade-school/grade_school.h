#pragma once
#include <map>
#include <vector>
#include <string>
namespace grade_school {
class School {
  std::map<int, std::vector<std::string>> data;
public:
  void add_student(const std::string& name, int grade){ data[grade].push_back(name); }
  std::vector<std::string> roster() const { std::vector<std::string> out; for(auto& [g, v]: data) for(auto s: v) out.push_back(s); return out; }
  std::vector<std::string> grade(int g) const { auto it=data.find(g); if(it==data.end()) return {}; return it->second; }
  std::vector<std::string> students_in_grade(int g) const { return grade(g); }
};
}
