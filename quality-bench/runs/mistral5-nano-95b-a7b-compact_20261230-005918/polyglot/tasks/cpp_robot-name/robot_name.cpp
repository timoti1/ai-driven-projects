#include "robot_name.h"

#include <random>
#include <unordered_set>

namespace robot_name {
namespace {

std::unordered_set<std::string> used_names;

std::string generate_name() {
  static std::mt19937 generator{std::random_device{}()};
  std::uniform_int_distribution<int> letters(0, 25);
  std::uniform_int_distribution<int> digits(0, 9);
  std::string name;
  do {
    name.clear();
    name += static_cast<char>('A' + letters(generator));
    name += static_cast<char>('A' + letters(generator));
    for (int index = 0; index < 3; ++index) name += static_cast<char>('0' + digits(generator));
  } while (used_names.count(name) != 0);
  used_names.insert(name);
  return name;
}

}  // namespace

std::string Robot::name() {
  if (name_.empty()) name_ = generate_name();
  return name_;
}

void Robot::reset() { name_.clear(); }

}  // namespace robot_name
