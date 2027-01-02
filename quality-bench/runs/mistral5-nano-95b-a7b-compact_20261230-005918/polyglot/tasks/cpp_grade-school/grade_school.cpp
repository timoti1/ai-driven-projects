#include "grade_school.h"

#include <stdexcept>

namespace grade_school {

void School::add(const std::string& name, int grade) {
  if (grade <= 0) throw std::invalid_argument("Grade must be positive");
  if (!students_.insert(name).second) throw std::invalid_argument("Student already enrolled");
  grades_[grade].insert(name);
}

std::vector<std::string> School::roster() const {
  std::vector<std::string> result;
  for (const auto& entry : grades_) {
    result.insert(result.end(), entry.second.begin(), entry.second.end());
  }
  return result;
}

std::vector<std::string> School::grade(int gradeNumber) const {
  const auto found = grades_.find(gradeNumber);
  if (found == grades_.end()) return {};
  return std::vector<std::string>(found->second.begin(), found->second.end());
}

}  // namespace grade_school
