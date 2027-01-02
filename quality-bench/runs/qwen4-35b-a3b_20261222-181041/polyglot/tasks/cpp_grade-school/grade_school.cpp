#include "grade_school.h"

#include <algorithm>
#include <stdexcept>

namespace grade_school {

void School::add(const std::string& student, int grade) {
  if (_school.count(grade) && _school[grade].count(student)) {
    throw std::invalid_argument("student already in grade " + std::to_string(grade));
  }
  _school[grade].insert(student);
}

std::vector<std::string> School::roster(int grade) const {
  auto it = _school.find(grade);
  if (it == _school.end()) return {};
  return std::vector<std::string>(it->second.begin(), it->second.end());
}

std::map<int, std::vector<std::string>> School::roster() const {
  std::map<int, std::vector<std::string>> result;
  for (const auto& [grade, students] : _school) {
    result[grade] = std::vector<std::string>(students.begin(), students.end());
  }
  return result;
}

}  // namespace grade_school