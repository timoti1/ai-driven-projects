#pragma once
#include <string>
#include <vector>
namespace kindergarten_garden {
class Garden {
 public: Garden(const std::string&, const std::vector<std::string>&); std::vector<std::string> plants(const std::string&) const;
 private: std::vector<std::string> rows_;
};
}