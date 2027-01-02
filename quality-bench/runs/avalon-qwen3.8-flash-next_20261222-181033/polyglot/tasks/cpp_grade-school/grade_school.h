#if !defined(GRADE_SCHOOL_H)
#define GRADE_SCHOOL_H

#include <map>
#include <string>
#include <vector>

namespace grade_school {

class school {
   public:
    std::map<int, std::vector<std::string>> roster() const;
    std::vector<std::string> roster_of_grade(int grade) const;
    std::vector<std::string> students_in_grade(int grade) const;
    std::vector<std::string> grade(int grade_number) const;
    void add(const std::string& name, int grade);

   private:
    std::map<int, std::vector<std::string>> roster_;
    std::vector<std::string> enrolled_;
};

}  // namespace grade_school

#endif  // GRADE_SCHOOL_H
