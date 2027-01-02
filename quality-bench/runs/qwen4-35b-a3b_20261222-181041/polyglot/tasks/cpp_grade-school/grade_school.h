#pragma once

#include <map>
#include <set>
#include <string>
#include <vector>

namespace grade_school {

class School {
public:
  void add(const std::string& student, int grade);

  std::vector<std::string> roster(int grade) const;
  std::map<int, std::vector<std::string>> roster() const;

private:
  std::map<int, std::set<std::string>> _school;
};

}  // namespace grade_school