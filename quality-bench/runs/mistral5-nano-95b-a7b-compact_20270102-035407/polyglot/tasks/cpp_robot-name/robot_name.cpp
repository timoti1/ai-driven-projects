#include "robot_name.h"
#include <cstdlib>
#include <set>
namespace robot_name {
static std::set<std::string> used_names;
Robot::Robot() = default;
std::string Robot::name() {
  if (name_.empty()) {
    do {
      name_.clear();
      for (int i = 0; i < 2; ++i) name_ += static_cast<char>('A' + std::rand() % 26);
      for (int i = 0; i < 3; ++i) name_ += static_cast<char>('0' + std::rand() % 10);
    } while (used_names.count(name_));
    used_names.insert(name_);
  }
  return name_;
}
void Robot::reset() { name_.clear(); }
}
