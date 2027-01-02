#include "grade_school.h"
#include <stdexcept>
namespace grade_school {
void School::add(const std::string& name, int grade) {
  if (!students_.insert(name).second) throw std::invalid_argument("student already enrolled");
  grades_[grade].insert(name);
}
std::vector<std::string> School::roster() const {
  std::vector<std::string> result;
  for (const auto& entry : grades_) for (const auto& name : entry.second) result.push_back(name);
  return result;
}
std::vector<std::string> School::grade(int grade_number) const {
  auto found = grades_.find(grade_number);
  if (found == grades_.end()) return {};
  return {found->second.begin(), found->second.end()};
}
}
