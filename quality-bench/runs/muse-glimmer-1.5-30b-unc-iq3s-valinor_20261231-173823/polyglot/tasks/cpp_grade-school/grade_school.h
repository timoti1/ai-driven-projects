#pragma once
#include <string>
#include <vector>
#include <map>
namespace grade_school {
class School {
 public: void add(const std::string&, int); std::vector<std::string> roster() const; std::vector<std::string> grade(int) const;
 private: std::map<int, std::vector<std::string>> students_;
};
}