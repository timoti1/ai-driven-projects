#pragma once

#include <string>
#include <vector>

namespace kindergarten_garden {

struct Child {
  std::string name;
  std::vector<char> plants;
};

class Garden {
 public:
  explicit Garden(std::vector<std::string> diagram);
  std::vector<char> get_plants(const std::string& child) const;
  std::vector<char> plants(const std::string& child) const;

 private:
  std::vector<std::string> diagram_;
};

std::vector<char> get_plants(const std::string& child, const std::vector<std::string>& diagram);
std::vector<char> plants(const std::string& child, const std::vector<std::string>& diagram);
std::vector<Child> children(const std::vector<std::string>& diagram);

}  // namespace kindergarten_garden
