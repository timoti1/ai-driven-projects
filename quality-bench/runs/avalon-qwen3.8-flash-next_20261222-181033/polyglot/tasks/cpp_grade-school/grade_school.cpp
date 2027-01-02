#include "grade_school.h"

#include <algorithm>

namespace grade_school {

std::map<int, std::vector<std::string>> school::roster() const {
    std::map<int, std::vector<std::string>> result;
    for (const auto& entry : roster_) {
        std::vector<std::string> students = entry.second;
        std::sort(students.begin(), students.end());
        result[entry.first] = students;
    }
    return result;
}

std::vector<std::string> school::roster_of_grade(int grade) const {
    auto it = roster_.find(grade);
    if (it == roster_.end()) {
        return {};
    }
    std::vector<std::string> students = it->second;
    std::sort(students.begin(), students.end());
    return students;
}

std::vector<std::string> school::students_in_grade(int grade) const {
    return roster_of_grade(grade);
}

std::vector<std::string> school::grade(int grade_number) const {
    return roster_of_grade(grade_number);
}

void school::add(const std::string& name, int grade) {
    if (std::find(enrolled_.begin(), enrolled_.end(), name) != enrolled_.end()) {
        return;
    }
    enrolled_.push_back(name);
    std::vector<std::string>& students = roster_[grade];
    students.push_back(name);
    std::sort(students.begin(), students.end());
}

}  // namespace grade_school
