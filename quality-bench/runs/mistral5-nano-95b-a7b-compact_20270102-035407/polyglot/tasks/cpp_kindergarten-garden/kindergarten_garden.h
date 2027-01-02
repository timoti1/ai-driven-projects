#pragma once
#include <string>
#include <vector>
namespace kindergarten_garden {
class KindergartenGarden {
 public:
  explicit KindergartenGarden(const std::string& diagram);
  std::vector<std::string> plants(const std::string& child) const;
 private:
  std::string diagram_;
};
std::vector<std::string> plants(const std::string& diagram, const std::string& child);
}
