#pragma once

#include <string>
#include <vector>

namespace kindergarten_garden {

class garden {
   public:
    explicit garden(const std::string& diagram);
    explicit garden(const std::string& diagram, const std::vector<std::string>& students);

    std::vector<std::string> plants(const std::string& student) const;
    std::vector<std::string> student_plants(const std::string& student) const;

   private:
    std::string row_one_;
    std::string row_two_;
};

std::vector<std::string> plants(const std::string& diagram, const std::string& student);

}  // namespace kindergarten_garden
